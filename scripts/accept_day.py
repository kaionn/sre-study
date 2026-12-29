#!/usr/bin/env python3
"""生成の job から受け取った 1 日分を、確かめてから data/days へ置く。

生成の job が言う「どの日を作ったか」は信用しない。次の日の決定をここでやり直し、
ファイル名・日番号・日付・週次シナリオかどうかが一致する 1 ファイルだけを受け入れる。
全体の検査（validate_quizzes.py）と組み立て（build_quizzes.py）は、この後に別で実行する。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quizlib  # noqa: E402
from next_day import BriefError, compute_brief  # noqa: E402

MAX_INCOMING_BYTES = 200_000


class AcceptError(Exception):
    pass


def accept(incoming: Path, days_dir: Path, today: str, curriculum_text: str) -> tuple[Path, dict]:
    try:
        brief = compute_brief(days_dir, today, curriculum_text)
    except BriefError as e:
        raise AcceptError(str(e)) from e
    if brief["skip"]:
        raise AcceptError(f"今日は受け入れる日が無い（{brief['reason']}）")
    expected = quizlib.day_filename(brief["day"])
    entries = sorted(p.name for p in incoming.iterdir()) if incoming.is_dir() else []
    if entries != [expected]:
        raise AcceptError(f"受け取るのは {expected} の 1 ファイルだけ。届いたもの: {entries}")
    source = incoming / expected
    if source.is_symlink() or not source.is_file():
        raise AcceptError(f"{expected} が通常ファイルではない")
    if source.stat().st_size > MAX_INCOMING_BYTES:
        raise AcceptError(f"{expected} が大きすぎる（{source.stat().st_size} バイト）")
    try:
        day = json.loads(source.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as e:
        raise AcceptError(f"{expected} が JSON として読めない（{type(e).__name__}: {str(e)[:200]}）") from e
    if not isinstance(day, dict):
        raise AcceptError(f"{expected} がオブジェクトではない")
    if day.get("day") != brief["day"] or type(day.get("day")) is not int:
        raise AcceptError(f"day は {brief['day']} のはず（{day.get('day')!r}）")
    if day.get("date") != brief["date"]:
        raise AcceptError(f"date は {brief['date']} のはず（{day.get('date')!r}）")
    theme = day.get("theme")
    is_scenario = isinstance(theme, str) and theme.startswith(quizlib.SCENARIO_PREFIX)
    if is_scenario != (brief["kind"] == "scenario"):
        raise AcceptError(f"この日は {brief['kind']} のはず（theme: {theme!r}）")
    target = days_dir / expected
    if target.exists():
        raise AcceptError(f"{target} がもうある")
    # 書く前に UTF-8 にできるかを見る。片割れのサロゲートがあると、空のファイルを残して落ちるため。
    try:
        data = quizlib.dump_day(day).encode("utf-8")
    except (UnicodeEncodeError, RecursionError) as e:
        raise AcceptError(f"{expected} を書き出せない（{type(e).__name__}）") from e
    target.write_bytes(data)
    return target, day


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--incoming", type=Path, required=True, help="受け取ったファイルだけが入ったディレクトリ")
    parser.add_argument("--days-dir", type=Path, default=quizlib.DAYS_DIR)
    parser.add_argument("--today", default=None, help="YYYY-MM-DD。省くと JST の今日")
    parser.add_argument("--commit-message-file", type=Path, default=None)
    args = parser.parse_args(argv)
    try:
        target, day = accept(
            args.incoming,
            args.days_dir,
            args.today or quizlib.jst_today(),
            quizlib.CURRICULUM.read_text(encoding="utf-8"),
        )
    except AcceptError as e:
        print(f"NG: {e}", file=sys.stderr)
        return 1
    if args.commit_message_file:
        theme = " ".join(str(day["theme"]).split())
        args.commit_message_file.write_text(f"Day {day['day']}（{day['date']}）: {theme}\n", encoding="utf-8")
    print(f"accepted {target.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
