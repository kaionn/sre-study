"""問題データ（data/days/*.json）を読む・検査する・quizzes.js へ組み立てる共通部品。

正本は data/days/day-NNN.json。quizzes.js はそこから作る写しで、手で編集しない。
"""
from __future__ import annotations

import datetime
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DAYS_DIR = ROOT / "data" / "days"
QUIZZES_JS = ROOT / "quizzes.js"
CURRICULUM = ROOT / "CURRICULUM.md"

JST = datetime.timezone(datetime.timedelta(hours=9))
SCENARIO_PREFIX = "週次シナリオ："
QUESTIONS_PER_DAY = 5
CHOICES_PER_QUESTION = 4
# Day 1〜7 は答えがほぼ全問 2 番目に偏っている。中身を変えない方針なので、偏りの検査は Day 8 以降だけに掛ける。
LAST_LEGACY_DAY = 7

DAY_FILE_RE = re.compile(r"^day-(\d{3,})\.json$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

MAX_LEN = {"theme": 60, "intro": 400, "q": 300, "choice": 200, "why": 400}
MAX_DIAGRAM_LEN = 20000

# 図も必須。既存の日には全部あり、画面のテストも図がある前提で読む。
DAY_KEYS_REQUIRED = {"day", "date", "theme", "intro", "diagram", "questions"}
DAY_KEYS_OPTIONAL: set[str] = set()
QUESTION_KEYS = {"q", "choices", "answer", "why"}

SVG_NS = "http://www.w3.org/2000/svg"
SVG_ELEMENTS = {
    "svg", "defs", "marker", "g", "path", "rect", "line", "circle", "ellipse",
    "polygon", "polyline", "text", "tspan",
}
# title と desc は入れない。HTML ではこの 2 つの中身が HTML として読まれるため。
SVG_TEXT_ELEMENTS = {"text", "tspan"}
SVG_COLOR_ATTRS = {"fill", "stroke"}
SVG_MARKER_REF_ATTRS = {"marker-start", "marker-mid", "marker-end"}
SVG_ATTRS = SVG_COLOR_ATTRS | SVG_MARKER_REF_ATTRS | {
    "viewBox", "role", "aria-label", "id", "x", "y", "x1", "y1", "x2", "y2",
    "cx", "cy", "r", "rx", "ry", "dx", "dy", "width", "height", "d", "points",
    "transform", "opacity", "fill-opacity", "stroke-opacity", "stroke-width",
    "stroke-dasharray", "stroke-linecap", "stroke-linejoin", "font-family",
    "font-size", "font-weight", "font-style", "text-anchor",
    "dominant-baseline", "letter-spacing", "markerWidth", "markerHeight",
    "markerUnits", "refX", "refY", "orient",
}
COLOR_RE = re.compile(r"^(none|currentColor|#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,20})$")
# 図の id は ah で始まる名前だけ。画面の id（grade、score、q0、tab-list など）と重なると、
# 画面が getElementById で図の要素を先に拾い、採点が動かなくなる。
MARKER_REF_RE = re.compile(r"^url\(#(ah[0-9A-Za-z-]{0,20})\)$")
ID_RE = re.compile(r"^ah[0-9A-Za-z-]{0,20}$")
# 根の svg の viewBox。極端な縦横比でページを引き伸ばせないようにする。
VIEWBOX_MIN, VIEWBOX_MAX = 50, 4000
VIEWBOX_MAX_TALL, VIEWBOX_MAX_WIDE = 3, 10
TRANSFORM_RE = re.compile(r"^[a-zA-Z0-9\s,.()+-]*$")
PREFIXED_TAG_RE = re.compile(r"</?[^\s<>/=\"']*:")
SECRET_RE = re.compile(r"sk-ant-[A-Za-z0-9]")


def jst_today() -> str:
    return datetime.datetime.now(JST).date().isoformat()


def day_filename(day: int) -> str:
    return f"day-{day:03d}.json"


def dump_day(obj: dict) -> str:
    """1 日分を、置く時の決まった形の文字列にする。"""
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def load_days(days_dir: Path) -> tuple[list[tuple[str, object]], list[str]]:
    """days_dir の day-NNN.json を番号順に読む。(ファイル名, 中身) の並びと、読めなかった理由を返す。"""
    days: list[tuple[str, object]] = []
    errors: list[str] = []
    numbered: list[tuple[int, Path]] = []
    for path in sorted(days_dir.iterdir()):
        m = DAY_FILE_RE.match(path.name)
        if not m or path.is_symlink() or not path.is_file():
            errors.append(f"{path.name}: day-NNN.json の形の通常ファイルではない")
            continue
        numbered.append((int(m.group(1)), path))
    for _, path in sorted(numbered):
        try:
            days.append((path.name, json.loads(path.read_text(encoding="utf-8"))))
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            errors.append(f"{path.name}: JSON として読めない（{e}）")
    return days, errors


def _check_text(where: str, value: object, limit: int, errors: list[str]) -> bool:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{where}: 空でない文字列が要る")
        return False
    if len(value) > limit:
        errors.append(f"{where}: {limit} 文字を超えている（{len(value)} 文字）")
    # 画面は innerHTML で差し込む。文字の欄にタグを入れさせない。
    if "<" in value or ">" in value:
        errors.append(f"{where}: < と > は使えない")
    # 画面は HTML として読むので、&copy や &#45; は別の文字に変わる。トークンの検査も抜けられる。
    if html.unescape(value) != value:
        errors.append(f"{where}: & で始まる文字参照（&amp; や &#45; など）は使えない")
    if SECRET_RE.search(value):
        errors.append(f"{where}: トークンの形の文字列がある")
    return True


def check_diagram(where: str, value: object) -> list[str]:
    """図（SVG の文字列）が、許可した要素と属性だけでできているかを見る。

    画面はこの文字列を HTML として差し込む。XML として読めても HTML では別の意味になる書き方
    （コメント、処理命令、CDATA、名前空間の接頭辞）は、解析の前に生の文字列で落とす。
    """
    errors: list[str] = []
    if not isinstance(value, str):
        return [f"{where}: 文字列が要る"]
    raw = value.strip()
    if len(value) > MAX_DIAGRAM_LEN:
        errors.append(f"{where}: {MAX_DIAGRAM_LEN} 文字を超えている（{len(value)} 文字）")
    if not raw.startswith("<svg") or not raw.endswith("</svg>"):
        errors.append(f"{where}: <svg で始まり </svg> で終わること")
    if "<!" in raw or "<?" in raw:
        errors.append(f"{where}: コメント・CDATA・DOCTYPE・処理命令は使えない")
    if PREFIXED_TAG_RE.search(raw):
        errors.append(f"{where}: 名前空間の接頭辞が付いた要素は使えない")
    if SECRET_RE.search(raw) or SECRET_RE.search(html.unescape(raw)):
        errors.append(f"{where}: トークンの形の文字列がある")
    if errors:
        return errors
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        return [f"{where}: XML として読めない（{e}）"]
    ids: set[str] = set()
    refs: list[str] = []
    parents = {child: parent for parent in root.iter() for child in parent}
    errors.extend(_check_viewbox(where, root.get("viewBox")))
    for el in root.iter():
        ns, _, name = el.tag.rpartition("}")
        if ns != "{" + SVG_NS or name not in SVG_ELEMENTS:
            errors.append(f"{where}: 使えない要素 {el.tag}")
            continue
        if name not in SVG_TEXT_ELEMENTS and (el.text or "").strip():
            errors.append(f"{where}: <{name}> の中に文字は置けない")
        if el is not root and name == "svg":
            errors.append(f"{where}: svg の入れ子は使えない")
        for attr, val in el.attrib.items():
            if attr not in SVG_ATTRS:
                errors.append(f"{where}: <{name}> に使えない属性 {attr}")
            elif attr in SVG_COLOR_ATTRS:
                if not COLOR_RE.match(val):
                    errors.append(f"{where}: {attr} は色か none だけ（{val!r}）")
            elif attr in SVG_MARKER_REF_ATTRS:
                m = MARKER_REF_RE.match(val)
                if m:
                    refs.append(m.group(1))
                else:
                    errors.append(f"{where}: {attr} は url(#id) の形だけ（{val!r}）")
            elif attr == "id":
                if ID_RE.match(val):
                    ids.add(val)
                else:
                    errors.append(f"{where}: id は ah で始まる英数字とハイフンだけ（{val!r}）")
            elif attr == "transform":
                # 根の svg の transform は枠の外まで効き、画面全体を覆える。
                if el is root:
                    errors.append(f"{where}: 根の svg に transform は使えない")
                elif not TRANSFORM_RE.match(val):
                    errors.append(f"{where}: transform に使えない文字がある（{val!r}）")
            elif attr != "aria-label" and ("\\" in val or "(" in val or ")" in val):
                errors.append(f"{where}: {attr} に括弧とバックスラッシュは使えない（{val!r}）")
        tail = (el.tail or "").strip()
        parent = parents.get(el)
        parent_name = parent.tag.rpartition("}")[2] if parent is not None else ""
        # text の中で tspan の後ろに続く文字は、text の文字として許す。
        if tail and parent_name not in SVG_TEXT_ELEMENTS:
            errors.append(f"{where}: 要素の外に文字がある（{tail[:20]!r}）")
    for ref in refs:
        if ref not in ids:
            errors.append(f"{where}: url(#{ref}) の指す id が図の中に無い")
    return errors


def _check_viewbox(where: str, value: str | None) -> list[str]:
    if value is None:
        return [f"{where}: 根の svg に viewBox が要る"]
    parts = value.replace(",", " ").split()
    if len(parts) != 4 or not all(re.fullmatch(r"\d+(\.\d+)?", p) for p in parts):
        return [f"{where}: viewBox は 0 以上の数 4 つ（{value!r}）"]
    min_x, min_y, width, height = (float(p) for p in parts)
    if min_x != 0 or min_y != 0:
        return [f"{where}: viewBox は 0 0 で始める（{value!r}）"]
    if not (VIEWBOX_MIN <= width <= VIEWBOX_MAX and VIEWBOX_MIN <= height <= VIEWBOX_MAX):
        return [f"{where}: viewBox の幅と高さは {VIEWBOX_MIN}〜{VIEWBOX_MAX}（{value!r}）"]
    if height > width * VIEWBOX_MAX_TALL or width > height * VIEWBOX_MAX_WIDE:
        return [f"{where}: viewBox の縦横比が極端（{value!r}）"]
    return []


def validate_days(days: list[tuple[str, object]]) -> list[str]:
    """全日分を検査し、違反の一覧を返す。空なら合格。"""
    errors: list[str] = []
    if not days:
        return ["日のデータが 1 つも無い"]
    seen_questions: dict[str, str] = {}
    prev_date = ""
    for index, (name, day) in enumerate(days, start=1):
        if not isinstance(day, dict):
            errors.append(f"{name}: オブジェクトではない")
            continue
        keys = set(day)
        missing = DAY_KEYS_REQUIRED - keys
        extra = keys - DAY_KEYS_REQUIRED - DAY_KEYS_OPTIONAL
        if missing:
            errors.append(f"{name}: キーが足りない {sorted(missing)}")
        if extra:
            errors.append(f"{name}: 知らないキーがある {sorted(extra)}")
        if missing:
            continue

        number = day["day"]
        if type(number) is not int or number != index:
            errors.append(f"{name}: day は {index} のはず（{number!r}）。日番号は 1 から連続させる")
        if name != day_filename(index):
            errors.append(f"{name}: ファイル名は {day_filename(index)} のはず")

        date = day["date"]
        date_ok = isinstance(date, str) and bool(DATE_RE.match(date))
        if date_ok:
            try:
                datetime.date.fromisoformat(date)
            except ValueError:
                date_ok = False
        if not date_ok:
            errors.append(f"{name}: date は YYYY-MM-DD の実在する日付（{date!r}）")
        else:
            if prev_date and date <= prev_date:
                errors.append(f"{name}: date {date} が前の日 {prev_date} より後になっていない")
            prev_date = date

        if _check_text(f"{name} theme", day["theme"], MAX_LEN["theme"], errors):
            is_scenario = day["theme"].startswith(SCENARIO_PREFIX)
            if index % 7 == 0 and not is_scenario:
                errors.append(f"{name}: 7 の倍数の日は「{SCENARIO_PREFIX}」で始まる週次シナリオにする")
            if index % 7 != 0 and is_scenario:
                errors.append(f"{name}: 週次シナリオは 7 の倍数の日だけ")
        _check_text(f"{name} intro", day["intro"], MAX_LEN["intro"], errors)
        errors.extend(check_diagram(f"{name} diagram", day["diagram"]))

        questions = day["questions"]
        if not isinstance(questions, list) or len(questions) != QUESTIONS_PER_DAY:
            errors.append(f"{name}: questions は {QUESTIONS_PER_DAY} 問の配列")
            continue
        answers: list[int] = []
        for qi, question in enumerate(questions, start=1):
            where = f"{name} Q{qi}"
            if not isinstance(question, dict) or set(question) != QUESTION_KEYS:
                errors.append(f"{where}: キーは {sorted(QUESTION_KEYS)} だけ")
                continue
            if _check_text(f"{where} q", question["q"], MAX_LEN["q"], errors):
                norm = "".join(question["q"].split())
                if norm in seen_questions:
                    errors.append(f"{where}: {seen_questions[norm]} と同じ問題文")
                else:
                    seen_questions[norm] = where
            _check_text(f"{where} why", question["why"], MAX_LEN["why"], errors)
            choices = question["choices"]
            if not isinstance(choices, list) or len(choices) != CHOICES_PER_QUESTION:
                errors.append(f"{where}: choices は {CHOICES_PER_QUESTION} 択の配列")
            else:
                texts_ok = all(
                    [_check_text(f"{where} 選択肢{ci}", c, MAX_LEN["choice"], errors)
                     for ci, c in enumerate(choices, start=1)]
                )
                if texts_ok and len({c.strip() for c in choices}) != len(choices):
                    errors.append(f"{where}: 選択肢が重複している")
            answer = question["answer"]
            if type(answer) is not int or not 0 <= answer < CHOICES_PER_QUESTION:
                errors.append(f"{where}: answer は 0〜{CHOICES_PER_QUESTION - 1} の整数（{answer!r}）")
            else:
                answers.append(answer)
        if index > LAST_LEGACY_DAY and len(answers) == QUESTIONS_PER_DAY and len(set(answers)) == 1:
            errors.append(f"{name}: 5 問とも正解が同じ位置（{answers[0] + 1} 番目）。位置をばらけさせる")
    return errors


JS_HEADER = (
    "// SRE Daily Study - 問題データ\n"
    "// このファイルは data/days/*.json から scripts/build_quizzes.py が作る。手で編集しない。\n"
    "// day: 通算日数 / date: 出題日 / theme / intro: ミニ解説 / diagram: 図（SVG）/ questions: q, choices, answer(0始まり), why\n"
)


def render_js(days: list[tuple[str, object]]) -> str:
    """quizzes.js の中身を、正本から決まった形で作る。"""
    body = json.dumps([day for _, day in days], ensure_ascii=False, indent=2)
    return JS_HEADER + "const QUIZZES = " + body + ";\n"


def parse_curriculum(text: str) -> tuple[dict[int, list[str]], dict[int, list[str]]]:
    """CURRICULUM.md から、週ごとのテーマ（表）とフェーズごとの候補（箇条書き）を読む。

    表の区切りは、前後どちらかに空白がある「/」だけ。「CI/CD」のような語の中の「/」では割らない。
    """
    weeks: dict[int, list[str]] = {}
    phases: dict[int, list[str]] = {}
    phase = 0
    for line in text.splitlines():
        heading = re.match(r"^##\s*フェーズ(\d+)", line)
        if heading:
            phase = int(heading.group(1))
            continue
        if line.startswith("## "):
            phase = 0
            continue
        row = re.match(r"^\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*$", line)
        if row:
            weeks[int(row.group(1))] = [
                t.strip() for t in re.split(r"\s+/\s*|\s*/\s+", row.group(2)) if t.strip()
            ]
            continue
        bullet = re.match(r"^-\s+(.+?)\s*$", line)
        if bullet and phase:
            phases.setdefault(phase, []).append(bullet.group(1))
    return weeks, phases


def check_curriculum(weeks: dict[int, list[str]], phases: dict[int, list[str]]) -> list[str]:
    errors: list[str] = []
    if not weeks:
        errors.append("CURRICULUM.md: 週の表が読めない")
    elif sorted(weeks) != [1, 2, 3, 4]:
        errors.append(f"CURRICULUM.md: 週の表は Week 1〜4 の 4 行のはず（読めた週: {sorted(weeks)}）")
    for week, themes in sorted(weeks.items()):
        if len(themes) != 7:
            errors.append(f"CURRICULUM.md: Week {week} のテーマが 7 件ではない（{len(themes)} 件）")
        elif themes[6] != "週次シナリオ":
            errors.append(f"CURRICULUM.md: Week {week} の 7 件目は「週次シナリオ」のはず")
    for phase in (2, 3):
        if not phases.get(phase):
            errors.append(f"CURRICULUM.md: フェーズ{phase} の箇条書きが読めない")
    return errors
