#!/usr/bin/env python3
"""次に作る日を決めて、JSON で出す。

- 日番号は最後の日 + 1。日付は JST の今日。日が抜けても番号は詰めて続ける。
- 7 の倍数の日は週次シナリオ。
- Week 1〜4 のテーマは CURRICULUM.md の表から決まる。Week 5 以降はフェーズの箇条書きを候補として渡す。
- 今日の日付の日がもうあれば {"skip": true} を出す（1 日 1 本）。
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quizlib  # noqa: E402


class BriefError(Exception):
    pass


def compute_brief(days_dir: Path, today: str, curriculum_text: str) -> dict:
    try:
        datetime.date.fromisoformat(today)
    except ValueError as e:
        raise BriefError(f"today が日付として読めない: {today!r}") from e
    days, errors = quizlib.load_days(days_dir)
    if not errors:
        errors = quizlib.validate_days(days)
    weeks, phases = quizlib.parse_curriculum(curriculum_text)
    errors += quizlib.check_curriculum(weeks, phases)
    if errors:
        raise BriefError("今あるデータが検査に通らない:\n" + "\n".join(errors))

    last = days[-1][1]
    if last["date"] == today:
        return {"skip": True, "reason": f"{today} の日（Day {last['day']}）はもうある"}
    if last["date"] > today:
        raise BriefError(f"最後の日の日付 {last['date']} が今日 {today} より先になっている")

    day = last["day"] + 1
    week = (day - 1) // 7 + 1
    position = (day - 1) % 7 + 1
    kind = "scenario" if position == 7 else "lesson"
    if week <= 4:
        phase = 1
    elif week <= 8:
        phase = 2
    else:
        phase = 3
    brief = {
        "skip": False,
        "day": day,
        "date": today,
        "week": week,
        "position": position,
        "kind": kind,
        "phase": phase,
        "file": f"data/days/{quizlib.day_filename(day)}",
        "theme_hint": "",
        "theme_candidates": [],
        "week_themes": [],
        "past_themes": [d["theme"] for _, d in days],
    }
    if week in weeks:
        brief["week_themes"] = weeks[week][:6]
        if kind == "lesson":
            brief["theme_hint"] = weeks[week][position - 1]
    else:
        brief["theme_candidates"] = phases[phase]
    return brief


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days-dir", type=Path, default=quizlib.DAYS_DIR)
    parser.add_argument("--today", default=None, help="YYYY-MM-DD。省くと JST の今日")
    parser.add_argument("--write-brief", type=Path, default=None, help="この path にも同じ JSON を書く")
    parser.add_argument("--github-output", type=Path, default=None, help="skip と file をこの path へ追記する")
    args = parser.parse_args(argv)
    try:
        brief = compute_brief(
            args.days_dir,
            args.today or quizlib.jst_today(),
            quizlib.CURRICULUM.read_text(encoding="utf-8"),
        )
    except BriefError as e:
        print(f"NG: {e}", file=sys.stderr)
        return 1
    text = json.dumps(brief, ensure_ascii=False, indent=2) + "\n"
    if args.write_brief:
        args.write_brief.write_text(text, encoding="utf-8")
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as f:
            f.write(f"skip={'true' if brief['skip'] else 'false'}\n")
            f.write(f"file={brief.get('file', '')}\n")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
