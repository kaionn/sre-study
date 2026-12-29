"""レビューで見つかった抜けが戻らないことを確かめる。"""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT, SVG, make_day, make_days, quizlib, write_days

import accept_day  # noqa: E402  (tests.helpers が scripts を path に足す)

CURRICULUM_TEXT = quizlib.CURRICULUM.read_text(encoding="utf-8")
MARKER = '<defs><marker id="%s" markerWidth="8" markerHeight="8"><path d="M0,0 L7,3 L0,6 Z"/></marker></defs>'


def diagram(inner: str) -> list[str]:
    return quizlib.check_diagram("d", SVG % inner)


class DiagramIsRequiredTest(unittest.TestCase):
    def test_day_without_diagram_is_rejected(self):
        days = make_days(1)
        del days[0][1]["diagram"]
        self.assertTrue(any("diagram" in e for e in quizlib.validate_days(days)))


class DiagramIdTest(unittest.TestCase):
    def test_every_id_of_the_page_is_rejected(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        static = set(re.findall(r'\bid="([^"${}]+)"', page))
        looked_up = set(re.findall(r"getElementById\('([^'${}]+)'\)", page))
        # 画面が組み立てる id（q0〜q4 など）は、代表の値で確かめる。
        built = {"q0", "q4", "q10", "grade", "score", "main", "stats"}
        ids = static | looked_up | built
        self.assertGreaterEqual(len(ids), 7)
        for name in sorted(ids):
            self.assertTrue(diagram(MARKER % name), name)
            self.assertTrue(diagram('<g id="%s"></g>' % name), name)

    def test_arrow_ids_pass(self):
        for name in ("ah", "ah2", "ah-red"):
            self.assertEqual(diagram(MARKER % name + '<line x1="0" y1="0" x2="9" y2="9" marker-end="url(#%s)"/>' % name), [])

    def test_reference_to_other_id_is_rejected(self):
        self.assertTrue(diagram('<line x1="0" y1="0" x2="9" y2="9" marker-end="url(#grade)"/>'))


class DiagramTextTest(unittest.TestCase):
    def test_text_after_tspan_passes(self):
        self.assertEqual(diagram('<text x="1" y="1">a<tspan fill="#ff0000">b</tspan>c</text>'), [])
        self.assertEqual(diagram('<text x="1" y="1"><tspan>a<tspan>b</tspan>c</tspan>d</text>'), [])

    def test_text_outside_text_elements_is_still_rejected(self):
        self.assertTrue(diagram('<g><rect width="1" height="1"/>c</g>'))
        self.assertTrue(diagram('<text x="1" y="1">a</text>c'))
        self.assertTrue(diagram('<g>c</g>'))


class DiagramRootTest(unittest.TestCase):
    def root(self, attrs: str) -> list[str]:
        return quizlib.check_diagram("d", '<svg %s xmlns="http://www.w3.org/2000/svg"></svg>' % attrs)

    def test_normal_viewbox_passes(self):
        self.assertEqual(self.root('viewBox="0 0 680 300"'), [])
        self.assertEqual(self.root('viewBox="0 0 400 900"'), [])

    def test_root_transform_is_rejected(self):
        self.assertTrue(self.root('viewBox="0 0 680 300" transform="scale(50)"'))

    def test_inner_transform_still_passes(self):
        self.assertEqual(diagram('<g transform="translate(10,20)"></g>'), [])

    def test_extreme_viewbox_is_rejected(self):
        for value in ("0 0 1 100000", "0 0 1 9999", "0 0 100 5000", "0 0 4000 100", "0 0 10 10",
                      "-9999 -9999 680 300", "0 0 680", "0 0 1e3 300", "0 0 680 0", ""):
            self.assertTrue(self.root('viewBox="%s"' % value), value)

    def test_missing_viewbox_is_rejected(self):
        self.assertTrue(self.root('role="img"'))


class CharacterReferenceTest(unittest.TestCase):
    def errors_for(self, intro: str) -> list[str]:
        days = make_days(1)
        days[0][1]["intro"] = intro
        return quizlib.validate_days(days)

    def test_character_references_in_text_are_rejected(self):
        for intro in ("?a=1&copy=2", "x &lt; y", "sk&#45;ant-oat01-abc", "a &amp; b", "&#x41;"):
            self.assertTrue(self.errors_for(intro), intro)

    def test_plain_ampersand_passes(self):
        for intro in ("a && b", "R&D の話", "A & B"):
            self.assertEqual(self.errors_for(intro), [], intro)

    def test_token_hidden_by_reference_in_diagram_is_rejected(self):
        for text in ("sk-ant-oat01-abc", "sk&#45;ant-oat01-abc", "sk&#x2d;ant-oat01-abc"):
            errors = diagram('<text x="1" y="1">%s</text>' % text)
            self.assertTrue(any("トークン" in e for e in errors), text)


class CurriculumWeeksTest(unittest.TestCase):
    def test_missing_week_row_is_reported(self):
        lines = [line for line in CURRICULUM_TEXT.splitlines() if not re.match(r"^\|\s*3\s*\|", line)]
        self.assertLess(len(lines), len(CURRICULUM_TEXT.splitlines()))
        weeks, phases = quizlib.parse_curriculum("\n".join(lines))
        self.assertTrue(any("Week 1〜4" in e for e in quizlib.check_curriculum(weeks, phases)))


class AcceptOddJsonTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.days_dir = self.tmp / "days"
        write_days(self.days_dir, make_days(1, start="2026-01-01"))
        self.incoming = self.tmp / "incoming"
        self.incoming.mkdir()

    def accept(self, text: str):
        (self.incoming / "day-002.json").write_text(text, encoding="utf-8")
        return accept_day.accept(self.incoming, self.days_dir, "2026-01-02", CURRICULUM_TEXT)

    def test_lone_surrogate_is_a_clear_error_and_leaves_no_file(self):
        text = quizlib.dump_day(make_day(2, "2026-01-02")).replace("Day 2 の解説。", "\\ud83d")
        with self.assertRaises(accept_day.AcceptError):
            self.accept(text)
        self.assertFalse((self.days_dir / "day-002.json").exists())

    def test_deep_nesting_is_a_clear_error(self):
        with self.assertRaises(accept_day.AcceptError):
            self.accept("[" * 100000)
        self.assertFalse((self.days_dir / "day-002.json").exists())


if __name__ == "__main__":
    unittest.main()
