"""次の 1 日を足した後も、全部のテストが通ることを確かめる。

毎日の job が 1 日足すたびに、デプロイの前のテストが同じ形で回る。
実データの日数を決め打ちしたテストがあると、ここで落ちる。
"""
import datetime
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT, make_day, quizlib

NESTED = "SRE_STUDY_NESTED_TEST"


class AfterNewDayTest(unittest.TestCase):
    @unittest.skipIf(os.environ.get(NESTED), "写しの中では、さらに写しを作らない")
    def test_all_tests_pass_after_one_more_day(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        repo = tmp / "repo"
        shutil.copytree(
            ROOT, repo,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "dist", "node_modules", ".wrangler"),
        )
        days, errors = quizlib.load_days(repo / "data" / "days")
        self.assertEqual(errors, [])
        last = days[-1][1]
        number = last["day"] + 1
        date = (datetime.date.fromisoformat(last["date"]) + datetime.timedelta(days=1)).isoformat()
        incoming = tmp / "incoming"
        incoming.mkdir()
        (incoming / quizlib.day_filename(number)).write_text(
            quizlib.dump_day(make_day(number, date)), encoding="utf-8"
        )
        env = dict(os.environ, **{NESTED: "1"})
        for command in (
            ["scripts/accept_day.py", "--incoming", str(incoming), "--today", date],
            ["scripts/validate_quizzes.py"],
            ["scripts/build_quizzes.py"],
            ["scripts/build_quizzes.py", "--check"],
            ["-m", "unittest", "discover", "-s", "tests", "-t", "."],
        ):
            done = subprocess.run(
                [sys.executable, *command], cwd=repo, env=env, capture_output=True, text=True
            )
            self.assertEqual(done.returncode, 0, f"{command}\n{done.stdout}\n{done.stderr}")


if __name__ == "__main__":
    unittest.main()
