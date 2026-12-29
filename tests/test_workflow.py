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


def triggers_of(name: str) -> list[str]:
    """on: の直下にある起動条件の名前。"""
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    block = re.search(r"^on:\n((?:(?: .*)?\n)*)", text, flags=re.M).group(1)
    return re.findall(r"^  ([A-Za-z_]+):", block, flags=re.M)


def permissions_of(name: str) -> list[tuple[str, str, str]]:
    """permissions の全部の出どころを、（字下げ、同じ行の値、下の塊）で返す。"""
    text = code_lines((WORKFLOWS / name).read_text(encoding="utf-8")) + "\n"
    found = re.findall(r"^( *)permissions:(.*)\n((?:\1 +.*\n)*)", text, flags=re.M)
    assert len(found) == text.count("permissions"), "permissions の書き方に読めない形がある"
    return found


def claude_args_of(job: str) -> list[str]:
    block = re.search(r"^( *)claude_args: \|\n((?:\1 +.*\n)*)", job + "\n", flags=re.M).group(2)
    return [line.strip() for line in block.splitlines()]


class ExactShapeTest(unittest.TestCase):
    """権限を広げる書き足しを見逃さないよう、期待値との一致で比べる。"""

    def test_triggers(self):
        self.assertEqual(triggers_of("daily-quiz.yml"), ["schedule", "workflow_dispatch"])
        self.assertEqual(triggers_of("deploy-site.yml"), ["push", "workflow_call", "workflow_dispatch"])
        self.assertEqual(triggers_of("validate.yml"), ["pull_request", "push"])
        for name in ("daily-quiz.yml", "deploy-site.yml", "validate.yml"):
            text = (WORKFLOWS / name).read_text(encoding="utf-8")
            self.assertEqual(text.count("\non:\n"), 1, name)
            self.assertNotIn("pull_request_target", text, name)
            self.assertNotIn("workflow_run", text, name)

    def test_permissions(self):
        self.assertEqual(permissions_of("daily-quiz.yml"), [
            ("", " {}", ""),
            ("    ", "", "      contents: read\n"),
            ("    ", "", "      contents: write\n"),
            ("    ", "", "      contents: read\n"),
        ])
        self.assertEqual(permissions_of("deploy-site.yml"), [("", "", "  contents: read\n")])
        self.assertEqual(permissions_of("validate.yml"), [("", "", "  contents: read\n")])

    def test_claude_args(self):
        job = code_lines(jobs_of("daily-quiz.yml")["generate"])
        self.assertEqual(claude_args_of(job), [
            "--model claude-opus-5-6",
            "--permission-mode dontAsk",
            '--allowedTools "Read,Write,Edit,Glob,Grep"',
            '--disallowedTools "Bash,WebSearch,WebFetch,Agent,Task,Workflow"',
        ])
        self.assertEqual(job.count("claude_args"), 1)
        self.assertEqual(job.count("--permission-mode"), 1)
        self.assertEqual(job.count("--allowedTools"), 1)
        self.assertNotIn("skip-permissions", job)
        self.assertNotIn("settings", job)

    def test_only_one_action_step_gets_secrets_in_generate(self):
        job = code_lines(jobs_of("daily-quiz.yml")["generate"])
        self.assertEqual(job.count("secrets."), 2)
        self.assertEqual(job.count("secrets.CLAUDE_CODE_OAUTH_TOKEN"), 2)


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
        # 成果物として残す前に検査する。
        self.assertLess(job.index("claude-code-action"), job.index("scripts/validate_quizzes.py"))
        self.assertLess(job.index("scripts/validate_quizzes.py"), job.index("actions/upload-artifact@v4"))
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
            job.index("unittest discover"),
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
