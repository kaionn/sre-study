"""テストで使う、検査に通る 1 日分のデータの作り方。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import quizlib  # noqa: E402

SVG = '<svg viewBox="0 0 680 300" xmlns="http://www.w3.org/2000/svg">%s</svg>'


def make_day(day: int, date: str, theme: str | None = None, answers=(0, 1, 2, 3, 0)) -> dict:
    if theme is None:
        theme = f"{quizlib.SCENARIO_PREFIX}障害{day}" if day % 7 == 0 else f"テーマ{day}"
    return {
        "day": day,
        "date": date,
        "theme": theme,
        "intro": f"Day {day} の解説。",
        "diagram": SVG % "",
        "questions": [
            {
                "q": f"Day {day} の問題 {i + 1}",
                "choices": ["あ", "い", "う", "え"],
                "answer": answers[i],
                "why": "理由。",
            }
            for i in range(5)
        ],
    }


def make_days(count: int, start: str = "2026-01-01") -> list[tuple[str, dict]]:
    import datetime

    first = datetime.date.fromisoformat(start)
    return [
        (quizlib.day_filename(n), make_day(n, (first + datetime.timedelta(days=n - 1)).isoformat()))
        for n in range(1, count + 1)
    ]


def write_days(days_dir: Path, days: list[tuple[str, dict]]) -> None:
    days_dir.mkdir(parents=True, exist_ok=True)
    for name, day in days:
        (days_dir / name).write_text(quizlib.dump_day(day), encoding="utf-8")
