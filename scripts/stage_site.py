#!/usr/bin/env python3
"""公開する 4 ファイルだけを、デプロイ用のディレクトリへ写す。

リポジトリ全体を載せると scripts や prompts まで公開されるので、載せるものをここで決める。
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_FILES = ("index.html", "quizzes.js", "README.md", "CURRICULUM.md")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args(argv)
    if args.dest.exists() and any(args.dest.iterdir()):
        print(f"error: {args.dest} が空ではない", file=sys.stderr)
        return 2
    args.dest.mkdir(parents=True, exist_ok=True)
    for name in PUBLIC_FILES:
        shutil.copyfile(ROOT / name, args.dest / name)
    print(f"staged {len(PUBLIC_FILES)} files to {args.dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
