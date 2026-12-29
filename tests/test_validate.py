import subprocess
import sys
import unittest

from tests.helpers import ROOT, SVG, make_day, make_days, quizlib


def errors_for(mutate, count=8):
    days = make_days(count)
    mutate(days)
    return quizlib.validate_days(days)


class ValidateDaysTest(unittest.TestCase):
    def test_valid_days_pass(self):
        self.assertEqual(quizlib.validate_days(make_days(14)), [])

    def test_real_data_passes(self):
        days, errors = quizlib.load_days(quizlib.DAYS_DIR)
        self.assertEqual(errors, [])
        self.assertEqual(quizlib.validate_days(days), [])

    def assert_rejected(self, mutate, needle, count=8):
        errors = errors_for(mutate, count)
        self.assertTrue(any(needle in e for e in errors), errors)

    def test_answer_out_of_range(self):
        self.assert_rejected(lambda d: d[0][1]["questions"][0].update(answer=4), "answer は")

    def test_answer_must_be_int_not_bool_or_string(self):
        self.assert_rejected(lambda d: d[0][1]["questions"][0].update(answer=True), "answer は")
        self.assert_rejected(lambda d: d[0][1]["questions"][0].update(answer="1"), "answer は")

    def test_question_count(self):
        self.assert_rejected(lambda d: d[0][1]["questions"].pop(), "5 問")

    def test_choice_count_and_duplicates(self):
        self.assert_rejected(lambda d: d[0][1]["questions"][0]["choices"].pop(), "4 択")
        self.assert_rejected(lambda d: d[0][1]["questions"][0].update(choices=["あ", "あ", "う", "え"]), "重複")

    def test_duplicate_question_across_days(self):
        def mutate(d):
            d[1][1]["questions"][0]["q"] = d[0][1]["questions"][0]["q"]
        self.assert_rejected(mutate, "同じ問題文")

    def test_day_numbers_must_be_contiguous(self):
        self.assert_rejected(lambda d: d[2][1].update(day=5), "連続")

    def test_dates_must_increase(self):
        self.assert_rejected(lambda d: d[1][1].update(date=d[0][1]["date"]), "後になっていない")

    def test_invalid_date(self):
        self.assert_rejected(lambda d: d[0][1].update(date="2026-02-30"), "実在する日付")

    def test_unknown_and_missing_keys(self):
        self.assert_rejected(lambda d: d[0][1].update(extra=1), "知らないキー")
        self.assert_rejected(lambda d: d[0][1].pop("intro"), "キーが足りない")

    def test_html_in_text_fields(self):
        self.assert_rejected(lambda d: d[0][1].update(intro="<img src=x onerror=alert(1)>"), "< と >")
        self.assert_rejected(lambda d: d[0][1]["questions"][0].update(why="a<b"), "< と >")
        self.assert_rejected(
            lambda d: d[0][1]["questions"][0].update(choices=["<b>あ</b>", "い", "う", "え"]), "< と >"
        )

    def test_token_shaped_string(self):
        self.assert_rejected(lambda d: d[0][1].update(intro="sk-ant-oat01-abcdef"), "トークン")

    def test_weekly_scenario_title(self):
        self.assert_rejected(lambda d: d[6][1].update(theme="ふつうの回"), "週次シナリオにする")
        self.assert_rejected(lambda d: d[0][1].update(theme=quizlib.SCENARIO_PREFIX + "x"), "7 の倍数の日だけ")

    def test_answer_position_bias_only_after_legacy_days(self):
        self.assertEqual(errors_for(lambda d: [q.update(answer=1) for q in d[6][1]["questions"]]), [])
        self.assert_rejected(lambda d: [q.update(answer=1) for q in d[7][1]["questions"]], "同じ位置")

    def test_filename_must_match_day(self):
        days = make_days(2)
        days[1] = ("day-009.json", days[1][1])
        self.assertTrue(any("ファイル名" in e for e in quizlib.validate_days(days)))


class DiagramTest(unittest.TestCase):
    def check(self, inner_or_full, full=False):
        return quizlib.check_diagram("d", inner_or_full if full else SVG % inner_or_full)

    def test_real_diagrams_pass(self):
        days, _ = quizlib.load_days(quizlib.DAYS_DIR)
        for name, day in days:
            self.assertEqual(quizlib.check_diagram(name, day["diagram"]), [], name)

    def test_basic_shapes_pass(self):
        inner = (
            '<defs><marker id="ah" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">'
            '<path d="M0,0 L7,3 L0,6 Z" fill="#a1a1aa"/></marker></defs>'
            '<rect x="1" y="1" width="5" height="5" fill="none" stroke="#2a2a2e" rx="2"/>'
            '<path d="M1,1 L5,5" stroke="red" marker-end="url(#ah)"/>'
            '<text x="1" y="9" font-size="3">p99 &lt; 200ms<tspan dy="2">a</tspan></text>'
        )
        self.assertEqual(self.check(inner), [])

    def test_rejected_markup(self):
        cases = {
            "script 要素": "<script>alert(1)</script>",
            "イベント属性": '<rect width="1" height="1" onclick="alert(1)"/>',
            "a と javascript の href": '<a href="javascript:alert(1)"><text y="5">x</text></a>',
            "foreignObject": "<foreignObject><p>x</p></foreignObject>",
            "image": '<image href="https://example.com/a.png"/>',
            "use": '<use href="#a"/>',
            "style 要素": "<style>rect{fill:red}</style>",
            "style 属性": '<rect width="1" height="1" style="fill:url(https://example.com)"/>',
            "animate": '<animate attributeName="x" to="1"/>',
            "title": "<title>x</title>",
            "XML のコメント（HTML では中身が生きる）": "<!--><img src=x onerror=alert(1)>-->",
            "処理命令": "<?a ><img src=x onerror=alert(1)> ?>",
            "CDATA": "<![CDATA[<img src=x onerror=alert(1)>]]>",
            "図形の中の文字": "<rect>x</rect>",
            "要素の外の文字": '<rect width="1" height="1"/>x',
            "外部を指す url()": '<rect width="1" height="1" fill="url(https://example.com/a.svg#x)"/>',
            "大文字の URL()": '<rect width="1" height="1" fill="URL(#a)"/>',
            "CSS エスケープの url()": '<rect width="1" height="1" fill="u\\72l(https://example.com/a.svg#x)"/>',
            "色でない欄の url()": '<rect width="1" height="1" stroke-width="url(#a)"/>',
            "図に無い id を指す矢印": '<path d="M0,0" marker-end="url(#nope)"/>',
            "名前空間付きの属性": '<rect width="1" height="1" xmlns:x="http://www.w3.org/1999/xlink" x:href="#a"/>',
            "svg の入れ子": '<svg xmlns="http://www.w3.org/2000/svg"></svg>',
            "大文字の要素名": '<RECT width="1" height="1"/>',
        }
        for label, inner in cases.items():
            with self.subTest(label):
                self.assertNotEqual(self.check(inner), [], label)

    def test_rejected_documents(self):
        cases = {
            "svg の後ろに続く要素": SVG % "" + '<iframe srcdoc="x"></iframe>',
            "svg で始まらない": "<div>" + SVG % "" + "</div>",
            "接頭辞付きの根": '<x:svg xmlns:x="http://www.w3.org/2000/svg"></x:svg>',
            "svg の名前空間でない根": '<svg viewBox="0 0 1 1"></svg>',
            "DOCTYPE と実体宣言": '<!DOCTYPE svg [<!ENTITY a "b">]>' + SVG % "",
            "壊れた XML": '<svg xmlns="http://www.w3.org/2000/svg"><rect></svg>',
            "文字列でない": None,
            "長すぎる": SVG % ('<rect width="1" height="1"/>' * 2000),
        }
        for label, doc in cases.items():
            with self.subTest(label):
                self.assertNotEqual(self.check(doc, full=True), [], label)


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_quizzes.py"), *args],
            capture_output=True, text=True,
        )

    def test_real_data_exit_0(self):
        self.assertEqual(self.run_cli().returncode, 0)

    def test_bad_fixtures_exit_1(self):
        for name in ("bad-answer", "bad-diagram"):
            with self.subTest(name):
                result = self.run_cli("--days-dir", str(ROOT / "tests" / "fixtures" / name))
                self.assertEqual(result.returncode, 1, result.stderr)

    def test_missing_dir_exit_2(self):
        self.assertEqual(self.run_cli("--days-dir", str(ROOT / "no-such-dir")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
