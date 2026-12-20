import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import confluence_design as D  # noqa: E402
import publish as p  # noqa: E402
from test_publish import make_tree, page  # noqa: E402

BODY = (
    "Lead sentence for the page. It explains the page.\n\n"
    "> **Tenet:** Keep it simple.\n\n> **Anti-pattern:** Skipping reviews.\n\n"
    "## The standard\n\n"
    "| ID | Level | Statement | Verified by |\n|---|---|---|---|\n"
    "| STD-TEST-001 | Must | Do the thing | CI |\n| STD-TEST-002 | Should | Do the other | Review |\n"
    "| STD-TEST-003 | May | Maybe | None |\n\n"
    "## How it works\n\nText with `code`.\n\n"
    "## Anti-patterns\n\n- bad one\n\n"
    "## Review questions a Bar Raiser will ask\n\n- Why?\n\n"
    "## Related pages\n\n- [Other](other.md)\n"
)
FILES = {
    "_index.md": page("Home", "Home intro.\n\n## Part\n" + "text\n" * 8),
    "01-engineering-practices/_index.md": page("Practices", "Practices intro.\n\n## Part\n" + "x\n" * 8),
    "01-engineering-practices/main.md": page("Main", BODY, "owner: Platform\n"),
    "01-engineering-practices/other.md": page("Other", "Other lead sentence.\n\n## A\n" + "t\n" * 8),
}


def render(rel, **kw):
    root = p.build_tree(make_tree(FILES))
    nodes = p.flatten(root)
    node = next(n for n in nodes if n.rel == rel)
    return p.render_body(node, p.link_map(nodes), **kw)


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.h = render("01-engineering-practices/main.md")

    def test_well_formed_and_layout(self):
        p.check_well_formed(self.h)
        self.assertTrue(self.h.startswith("<ac:layout>"))
        self.assertIn('ac:type="three_equal"', self.h)   # info strip: toc, glance, related

    def test_hero_has_section_label_lead_and_owner(self):
        self.assertIn("ENGINEERING PRACTICES", self.h)
        self.assertIn("Lead sentence for the page.", self.h)
        self.assertIn("Owner: Platform", self.h)
        self.assertEqual(self.h.count("Lead sentence for the page."), 1)   # lifted, not repeated

    def test_level_lozenges_and_header_colours(self):
        for level, colour in (("MUST", "Red"), ("SHOULD", "Yellow"), ("MAY", "Grey")):
            self.assertIn(f'ac:name="colour">{colour}</ac:parameter><ac:parameter ac:name="title">{level}', self.h)
        self.assertIn('data-highlight-colour="#172B4D"', self.h)

    def test_callouts_are_titled_and_label_not_repeated(self):
        self.assertIn('ac:name="title">Tenet<', self.h)
        self.assertIn('ac:name="title">Anti-pattern<', self.h)
        self.assertNotIn("<strong>Tenet:</strong>", self.h)

    def test_collapsible_sections(self):
        self.assertEqual(self.h.count('ac:name="expand"'), 2)    # anti-patterns, review questions
        self.assertIn("<h2>Anti-patterns</h2>", self.h)          # heading stays for the TOC

    def test_glance_counts_standards(self):
        self.assertIn("3 (1 Must, 1 Should)", self.h)

    def test_toc_only_with_three_or_more_sections(self):
        self.assertIn('ac:name="toc"', self.h)
        h = render("01-engineering-practices/other.md")
        self.assertNotIn('ac:name="toc"', h)

    def test_index_cards_use_child_summary(self):
        h = render("01-engineering-practices/_index.md")
        self.assertIn("Other lead sentence.", h)
        self.assertIn("MIN READ", h)
        h_root = render("_index.md")
        self.assertIn("PAGES", h_root)

    def test_plain_mode_restores_old_output(self):
        p.STYLE["design"] = False
        try:
            h = render("01-engineering-practices/main.md")
        finally:
            p.STYLE["design"] = True
        self.assertNotIn("<ac:layout>", h)
        self.assertIn('ac:name="toc"', h)

    def test_footer_toggle(self):
        self.assertIn("Source: handbook-as-code", self.h)
        self.assertNotIn("Source: handbook-as-code", render("01-engineering-practices/main.md", banner=False))

    def test_code_macro_theme_and_collapse(self):
        long_code = "\n".join(f"line {i}" for i in range(50))
        h = D.style_code("python", long_code)
        self.assertIn('ac:name="theme">Midnight', h)
        self.assertIn('ac:name="collapse">true', h)
        self.assertIn('ac:name="linenumbers">true', h)
        short = D.style_code("none", "A --> B")
        self.assertNotIn("linenumbers", short)

    def test_lead_text(self):
        self.assertEqual(D.lead_text("# H\n\n> quote\n\nFirst one. Second one.\n"), "First one. Second one.")

    def test_diagram_fence_renders_native_infographic(self):
        files = dict(FILES)
        files["01-engineering-practices/other.md"] = page("Other", "Lead one. Lead two.\n\n## A\n\n```diagram\ncaption: a | b\nstages: One ~ first | Two\nband: Everywhere\ncols: x | y | z\n```\n" + "t\n" * 9)
        root = p.build_tree(make_tree(files))
        nodes = p.flatten(root)
        n = next(q for q in nodes if q.rel.endswith("other.md"))
        h = p.render_body(n, p.link_map(nodes))
        p.check_well_formed(h)
        self.assertIn("\u2192", h)
        self.assertIn("first", h)
        self.assertIn("colspan=", h)
        self.assertNotIn("stages:", h)

    def test_unknown_diagram_row_is_an_error(self):
        with self.assertRaises(ValueError):
            D.render_diagram("bogus: a | b")


if __name__ == "__main__":
    unittest.main()
