"""毎日のワークフローの権限の分け方が崩れていないかを、文面で確かめる。

YAML の解析器は標準ライブラリに無いので、job ごとの塊に切って文字列で見る。
"""
import re
import unittest

from tests.helpers import ROOT

WORKFLOWS = ROOT / ".github" / "workflows"


def jobs_of(name: str) -> dict[str, str]:
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    body = text.split("\njobs:\n", 1)[1]
    parts = re.split(r"^  ([A-Za-z_-]+):\n", body, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


def code_lines(block: str) -> str:
    """コメントを除いた文面。"""
    return "\n".join(line for line in block.splitlines() if not line.lstrip().startswith("#"))


class DailyQuizWorkflowTest(unittest.TestCase):
    def setUp(self):
        self.text = (WORKFLOWS / "daily-quiz.yml").read_text(encoding="utf-8")
        self.jobs = {k: code_lines(v) for k, v in jobs_of("daily-quiz.yml").items()}

    def test_three_jobs(self):
        self.assertEqual(list(self.jobs), ["generate", "publish", "deploy"])

    def test_default_permissions_are_empty(self):
        self.assertIn("\npermissions: {}\n", self.text)

    def test_generate_job_cannot_write(self):
        job = self.jobs["generate"]
        self.assertIn("permissions:\n      contents: read\n", job)
        self.assertNotRegex(job, r":\s*write\b")
        self.assertNotIn("id-token", job)
        self.assertIn("persist-credentials: false", job)
        self.assertIn("github_token: ${{ github.token }}", job)
        self.assertNotIn("git push", job)
        self.assertNotIn("CLOUDFLARE", job)

    def test_generator_gets_no_shell_and_no_web(self):
        job = self.jobs["generate"]
        allowed = re.search(r'--allowedTools "([^"]*)"', job).group(1).split(",")
        self.assertEqual(sorted(allowed), ["Edit", "Glob", "Grep", "Read", "Write"])
        disallowed = re.search(r'--disallowedTools "([^"]*)"', job).group(1).split(",")
        for tool in ("Bash", "WebSearch", "WebFetch"):
            self.assertIn(tool, disallowed)

    def test_generate_hands_over_one_file_decided_before_generation(self):
        job = self.jobs["generate"]
        self.assertLess(job.index("scripts/next_day.py"), job.index("claude-code-action"))
        self.assertIn("path: ${{ steps.brief.outputs.file }}", job)

    def test_publish_checks_before_push(self):
        job = self.jobs["publish"]
        self.assertIn("permissions:\n      contents: write\n", job)
        self.assertIn("needs: generate", job)
        self.assertNotIn("claude", job.lower())
        self.assertNotIn("CLOUDFLARE", job)
        order = [
            job.index("actions/checkout@v4"),
            job.index("actions/download-artifact@v4"),
            job.index("scripts/accept_day.py"),
            job.index("scripts/validate_quizzes.py"),
            job.index("scripts/build_quizzes.py"),
            job.index("git push"),
        ]
        self.assertEqual(order, sorted(order))
        self.assertIn("path: ${{ runner.temp }}/incoming", job)

    def test_deploy_is_called_only_after_push_with_secrets(self):
        job = self.jobs["deploy"]
        self.assertIn("needs: publish", job)
        self.assertIn("if: needs.publish.outputs.pushed == 'true'", job)
        self.assertIn("uses: ./.github/workflows/deploy-site.yml", job)
        for secret in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"):
            self.assertIn(f"{secret}: ${{{{ secrets.{secret} }}}}", job)
        self.assertNotRegex(job, r":\s*write\b")


class DeploySiteWorkflowTest(unittest.TestCase):
    def setUp(self):
        self.text = (WORKFLOWS / "deploy-site.yml").read_text(encoding="utf-8")
        self.job = code_lines(jobs_of("deploy-site.yml")["deploy"])

    def test_callable_and_declares_secrets(self):
        head = self.text.split("\njobs:\n", 1)[0]
        self.assertIn("workflow_call:", head)
        for secret in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"):
            self.assertRegex(head, rf"{secret}:\n\s+required: true")
        self.assertIn("permissions:\n  contents: read\n", head)

    def test_deploys_main_tip_after_checks(self):
        self.assertIn("ref: main", self.job)
        order = [
            self.job.index("unittest discover"),
            self.job.index("scripts/validate_quizzes.py"),
            self.job.index("scripts/build_quizzes.py --check"),
            self.job.index("scripts/stage_site.py"),
            self.job.index("wrangler@4 deploy"),
        ]
        self.assertEqual(order, sorted(order))


if __name__ == "__main__":
    unittest.main()
