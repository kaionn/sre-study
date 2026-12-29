import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import make_days, quizlib, write_days

import next_day  # noqa: E402  (tests.helpers が scripts を path に足す)

CURRICULUM_TEXT = quizlib.CURRICULUM.read_text(encoding="utf-8")


class CurriculumTest(unittest.TestCase):
    def test_every_week_has_seven_themes(self):
        weeks, phases = quizlib.parse_curriculum(CURRICULUM_TEXT)
        self.assertEqual(sorted(weeks), [1, 2, 3, 4])
        for week, themes in weeks.items():
            self.assertEqual(len(themes), 7, (week, themes))
            self.assertEqual(themes[6], "週次シナリオ")
        self.assertEqual(quizlib.check_curriculum(weeks, phases), [])

    def test_slash_inside_a_word_does_not_split(self):
        weeks, _ = quizlib.parse_curriculum(CURRICULUM_TEXT)
        self.assertEqual(weeks[3][4], "CI/CDとデプロイ戦略")
        self.assertEqual(weeks[2][0], "Linux応用（systemd・障害切り分け）")
        self.assertEqual(weeks[2][1], "DNS・HTTP深掘り")

    def test_phase_candidates(self):
        _, phases = quizlib.parse_curriculum(CURRICULUM_TEXT)
        self.assertEqual(len(phases[2]), 5)
        self.assertEqual(len(phases[3]), 4)
        self.assertNotIn(1, phases)

    def test_broken_table_is_reported(self):
        weeks, phases = quizlib.parse_curriculum("| 1 | a / b |\n")
        errors = quizlib.check_curriculum(weeks, phases)
        self.assertTrue(any("7 件ではない" in e for e in errors), errors)


class BriefTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def brief(self, count, today):
        write_days(self.tmp, make_days(count, start="2026-01-01"))
        return next_day.compute_brief(self.tmp, today, CURRICULUM_TEXT)

    def test_first_seven_real_days_continue_at_day_8(self):
        # 実データは毎日増える。先頭 7 日分だけを写して確かめる。
        days, _ = quizlib.load_days(quizlib.DAYS_DIR)
        first_seven = self.tmp / "first-seven"
        write_days(first_seven, days[:7])
        brief = next_day.compute_brief(first_seven, "2026-12-27", CURRICULUM_TEXT)
        self.assertEqual((brief["day"], brief["week"], brief["position"], brief["kind"]), (8, 2, 1, "lesson"))
        self.assertEqual(brief["theme_hint"], "Linux応用（systemd・障害切り分け）")
        self.assertEqual(brief["file"], "data/days/day-008.json")
        self.assertEqual(len(brief["past_themes"]), 7)

    def test_day_19_is_ci_cd(self):
        brief = self.brief(18, "2026-03-01")
        self.assertEqual((brief["day"], brief["week"], brief["position"]), (19, 3, 5))
        self.assertEqual(brief["theme_hint"], "CI/CDとデプロイ戦略")

    def test_seventh_day_is_scenario(self):
        brief = self.brief(13, "2026-03-01")
        self.assertEqual((brief["day"], brief["kind"], brief["theme_hint"]), (14, "scenario", ""))
        self.assertEqual(len(brief["week_themes"]), 6)

    def test_week_5_and_9_use_phase_candidates(self):
        brief = self.brief(28, "2026-03-01")
        self.assertEqual((brief["day"], brief["week"], brief["phase"]), (29, 5, 2))
        self.assertEqual(brief["theme_hint"], "")
        self.assertEqual(len(brief["theme_candidates"]), 5)
        shutil.rmtree(self.tmp)
        brief = self.brief(56, "2026-03-01")
        self.assertEqual((brief["day"], brief["week"], brief["phase"]), (57, 9, 3))
        self.assertEqual(len(brief["theme_candidates"]), 4)

    def test_gap_in_calendar_keeps_numbering(self):
        brief = self.brief(3, "2026-06-01")
        self.assertEqual((brief["day"], brief["date"]), (4, "2026-06-01"))

    def test_skip_when_today_already_exists(self):
        brief = self.brief(3, "2026-01-03")
        self.assertTrue(brief["skip"])

    def test_last_date_in_future_is_an_error(self):
        with self.assertRaises(next_day.BriefError):
            self.brief(3, "2026-01-02")

    def test_invalid_existing_data_is_an_error(self):
        days = make_days(2)
        days[0][1]["questions"][0]["answer"] = 9
        write_days(self.tmp, days)
        with self.assertRaises(next_day.BriefError):
            next_day.compute_brief(self.tmp, "2026-03-01", CURRICULUM_TEXT)

    def test_bad_today_is_an_error(self):
        with self.assertRaises(next_day.BriefError):
            self.brief(3, "tomorrow")


if __name__ == "__main__":
    unittest.main()
