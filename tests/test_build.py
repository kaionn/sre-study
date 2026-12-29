import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT, make_days, quizlib, write_days

BUILD = str(ROOT / "scripts" / "build_quizzes.py")


def eval_quizzes_js(text: str):
    """quizzes.js の中身を、ブラウザを使わずに読み戻す（const QUIZZES = <JSON>; の形を前提にする）。"""
    start = text.index("const QUIZZES = ") + len("const QUIZZES = ")
    assert text.endswith(";\n")
    return json.loads(text[start:-2])


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.days_dir = self.tmp / "days"
        self.out = self.tmp / "quizzes.js"

    def run_build(self, *args):
        return subprocess.run(
            [sys.executable, BUILD, "--days-dir", str(self.days_dir), "--out", str(self.out), *args],
            capture_output=True, text=True,
        )

    def test_build_then_check(self):
        days = make_days(3)
        write_days(self.days_dir, days)
        self.assertEqual(self.run_build().returncode, 0)
        self.assertEqual(eval_quizzes_js(self.out.read_text(encoding="utf-8")), [d for _, d in days])
        self.assertEqual(self.run_build("--check").returncode, 0)

    def test_check_detects_drift_and_does_not_write(self):
        write_days(self.days_dir, make_days(3))
        self.run_build()
        write_days(self.days_dir, make_days(4))
        before = self.out.read_text(encoding="utf-8")
        self.assertEqual(self.run_build("--check").returncode, 1)
        self.assertEqual(self.out.read_text(encoding="utf-8"), before)

    def test_invalid_data_is_not_built(self):
        days = make_days(2)
        days[0][1]["questions"][0]["answer"] = 9
        write_days(self.days_dir, days)
        self.assertEqual(self.run_build().returncode, 1)
        self.assertFalse(self.out.exists())

    def test_committed_quizzes_js_is_in_sync(self):
        result = subprocess.run([sys.executable, BUILD, "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_days_are_ordered_by_number_not_by_name(self):
        days = make_days(3)
        self.assertIn("day-002.json", [n for n, _ in days])
        text = quizlib.render_js(days)
        self.assertEqual([d["day"] for d in eval_quizzes_js(text)], [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
