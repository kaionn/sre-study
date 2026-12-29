import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import make_day, make_days, quizlib, write_days

import accept_day  # noqa: E402  (tests.helpers が scripts を path に足す)

CURRICULUM_TEXT = quizlib.CURRICULUM.read_text(encoding="utf-8")
TODAY = "2026-03-01"


class AcceptTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.days_dir = self.tmp / "days"
        self.incoming = self.tmp / "incoming"
        self.incoming.mkdir()
        write_days(self.days_dir, make_days(6))

    def put(self, name, day):
        (self.incoming / name).write_text(json.dumps(day, ensure_ascii=False), encoding="utf-8")

    def accept(self):
        return accept_day.accept(self.incoming, self.days_dir, TODAY, CURRICULUM_TEXT)

    def assert_rejected(self):
        before = sorted(p.name for p in self.days_dir.iterdir())
        with self.assertRaises(accept_day.AcceptError):
            self.accept()
        self.assertEqual(sorted(p.name for p in self.days_dir.iterdir()), before)

    def test_expected_day_is_accepted_and_passes_validation(self):
        self.put("day-007.json", make_day(7, TODAY))
        target, day = self.accept()
        self.assertEqual(target, self.days_dir / "day-007.json")
        days, errors = quizlib.load_days(self.days_dir)
        self.assertEqual(errors, [])
        self.assertEqual(quizlib.validate_days(days), [])

    def test_future_date_is_rejected(self):
        self.put("day-007.json", make_day(7, "2030-01-01"))
        self.assert_rejected()

    def test_wrong_day_number_is_rejected(self):
        self.put("day-007.json", make_day(8, TODAY, theme="テーマ8"))
        self.assert_rejected()

    def test_wrong_file_name_is_rejected(self):
        self.put("day-008.json", make_day(7, TODAY))
        self.assert_rejected()

    def test_overwriting_an_existing_day_is_rejected(self):
        self.put("day-001.json", make_day(1, TODAY))
        self.assert_rejected()

    def test_extra_file_is_rejected(self):
        self.put("day-007.json", make_day(7, TODAY))
        self.put("quizlib.py", {})
        self.assert_rejected()

    def test_empty_incoming_is_rejected(self):
        self.assert_rejected()

    def test_lesson_on_scenario_day_is_rejected(self):
        self.put("day-007.json", make_day(7, TODAY, theme="ふつうの回"))
        self.assert_rejected()

    def test_symlink_is_rejected(self):
        outside = self.tmp / "outside.json"
        outside.write_text(json.dumps(make_day(7, TODAY)), encoding="utf-8")
        os.symlink(outside, self.incoming / "day-007.json")
        self.assert_rejected()

    def test_non_json_and_non_object_are_rejected(self):
        (self.incoming / "day-007.json").write_text("not json", encoding="utf-8")
        self.assert_rejected()
        self.put("day-007.json", [1, 2])
        self.assert_rejected()

    def test_nothing_to_accept_when_today_exists(self):
        self.put("day-007.json", make_day(7, "2026-01-06"))
        with self.assertRaises(accept_day.AcceptError):
            accept_day.accept(self.incoming, self.days_dir, "2026-01-06", CURRICULUM_TEXT)


if __name__ == "__main__":
    unittest.main()
