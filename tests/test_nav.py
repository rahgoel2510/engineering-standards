import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import site_nav as N  # noqa: E402


class GlossaryTests(unittest.TestCase):
    MD = "| Term | Plain meaning | Where it appears |\n|---|---|---|\n| ROM estimate | A rough size of the work, as a range | Design |\n| Kiro | An AI coding tool | AI |\n"

    def test_parse(self):
        self.assertEqual(N.parse_glossary(self.MD), [("ROM estimate", "A rough size of the work, as a range"), ("Kiro", "An AI coding tool")])

    def test_first_use_only_and_skips_code_links_headings(self):
        terms = N.parse_glossary(self.MD)
        html = "<h2>Kiro</h2><p>Use Kiro and Kiro again.</p><pre><code>Kiro</code></pre><p><a href='x'>Kiro</a> a ROM estimate</p>"
        out = N.glossarise_html(html, terms, "g.html")
        self.assertEqual(out.count('class="gl"'), 2)           # Kiro once, ROM estimate once
        self.assertIn("<h2>Kiro</h2>", out)
        self.assertIn("<pre><code>Kiro</code></pre>", out)
        self.assertIn('data-tip="An AI coding tool"', out)

    def test_no_terms_is_a_no_op(self):
        self.assertEqual(N.glossarise_html("<p>Kiro</p>", [], "g.html"), "<p>Kiro</p>")

    def test_whole_words_only(self):
        out = N.glossarise_html("<p>Kirosomething</p>", [("Kiro", "x")], "g.html")
        self.assertNotIn("gl", out)


class SixtyTests(unittest.TestCase):
    def test_card_moves_to_top(self):
        body = '<p>Intro</p><h2 id="in-60-seconds">In 60 seconds</h2><ul><li>Why it matters</li></ul><h2 id="x">Next</h2><p>t</p>'
        out = N.sixty_card(body)
        self.assertTrue(out.startswith('<aside class="sixty">'))
        self.assertIn("Why it matters", out.split("</aside>")[0])
        self.assertIn('<h2 id="x">Next</h2>', out)
        self.assertNotIn("In 60 seconds</h2>", out)

    def test_absent_is_unchanged(self):
        self.assertEqual(N.sixty_card("<p>a</p>"), "<p>a</p>")

    def test_read_minutes(self):
        self.assertEqual(N.read_minutes("word " * 400), 2)
        self.assertEqual(N.read_minutes(""), 1)


class NestedListTests(unittest.TestCase):
    def test_two_space_nested_list_becomes_ol(self):
        import build_site as b
        h, _ = b.md_to_html("- **What you do:**\n  1. Deploy\n  2. Build\n- **Start with:** x\n")
        self.assertIn("<ol>", h)
        self.assertEqual(h.count("<li>Deploy"), 1)

    def test_code_fence_untouched(self):
        import build_site as b
        self.assertEqual(b.nest_lists("```\n- a\n  - b\n```"), "```\n- a\n  - b\n```")


if __name__ == "__main__":
    unittest.main()
