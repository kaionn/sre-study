#!/usr/bin/env python3
"""問題データを検査する。違反があれば 1 行ずつ出して exit 1、無ければ exit 0。

既定では data/days を見て、CURRICULUM.md が読めることも確かめる。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quizlib  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days-dir", type=Path, default=quizlib.DAYS_DIR)
    args = parser.parse_args(argv)
    if not args.days_dir.is_dir():
        print(f"error: {args.days_dir} というディレクトリが無い", file=sys.stderr)
        return 2
    days, errors = quizlib.load_days(args.days_dir)
    if not errors:
        errors = quizlib.validate_days(days)
    weeks, phases = quizlib.parse_curriculum(quizlib.CURRICULUM.read_text(encoding="utf-8"))
    errors += quizlib.check_curriculum(weeks, phases)
    for line in errors:
        print(line, file=sys.stderr)
    if errors:
        print(f"NG: {len(errors)} 件の違反", file=sys.stderr)
        return 1
    print(f"ok: {len(days)} 日分")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
