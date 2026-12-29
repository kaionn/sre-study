#!/usr/bin/env python3
"""data/days/*.json から quizzes.js を作る。

--check を付けると書き込まず、今の quizzes.js と一致するかだけを見る（ずれていれば exit 1）。
検査に通らないデータからは作らない。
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
    parser.add_argument("--out", type=Path, default=quizlib.QUIZZES_JS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if not args.days_dir.is_dir():
        print(f"error: {args.days_dir} というディレクトリが無い", file=sys.stderr)
        return 2
    days, errors = quizlib.load_days(args.days_dir)
    if not errors:
        errors = quizlib.validate_days(days)
    if errors:
        for line in errors:
            print(line, file=sys.stderr)
        print("NG: 検査に通らないデータからは quizzes.js を作らない", file=sys.stderr)
        return 1
    rendered = quizlib.render_js(days)
    if args.check:
        current = args.out.read_text(encoding="utf-8") if args.out.is_file() else ""
        if current != rendered:
            print(f"NG: {args.out.name} が data/days とずれている。python3 scripts/build_quizzes.py で作り直す", file=sys.stderr)
            return 1
        print(f"ok: {args.out.name} は data/days と一致（{len(days)} 日分）")
        return 0
    args.out.write_text(rendered, encoding="utf-8")
    print(f"wrote {args.out.name}（{len(days)} 日分）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
