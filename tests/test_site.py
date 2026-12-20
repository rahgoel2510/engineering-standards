import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build_site as b  # noqa: E402


class RenderHelpers(unittest.TestCase):
    def test_callout_and_task_list_and_table(self):
        h, _ = b.md_to_html("> **Tenet:** keep it simple\n\n- [ ] todo\n- [x] done\n\n| a | b |\n|---|---|\n| 1 | 2 |\n")
        h = b.post_process(h)
        self.assertIn('class="macro info"', h)
        self.assertIn("\u2610 todo", h)
        self.assertIn("\u2611 done", h)
        self.assertIn('class="tw"', h)

    def test_warning_callout(self):
        h, _ = b.md_to_html("> **Anti-pattern:** bad idea\n")
        self.assertIn('class="macro warning"', b.post_process(h))

    def test_std_links_skip_code_and_headings(self):
        page = b.Page(id="x", title="X", kind="handbook", out="pages/x.html")
        html = "<p>See STD-A-001.</p><pre><code>STD-A-001</code></pre><h2>STD-A-001</h2><p>`STD-Z-9`</p>"
        out = b.link_std_ids(html, page, "generated/standards.html", {"STD-A-001"})
        self.assertEqual(out.count('class="std"'), 1)
        self.assertIn("../generated/standards.html#STD-A-001", out)

    def test_rel_link(self):
        page = b.Page(id="x", title="X", kind="handbook", out="pages/01/a.html")
        self.assertEqual(b.rel_link(page, "pages/02/b.html"), "../02/b.html")
        self.assertEqual(page.root_prefix(), "../../")

    def test_register_flags_duplicates(self):
        p1 = b.Page(id="1", title="One", kind="handbook", out="pages/1.html",
                    md="| ID | Level | Statement | Verified by |\n|---|---|---|---|\n| STD-A-001 | Must | do it | CI |\n")
        p2 = b.Page(id="2", title="Two", kind="handbook", out="pages/2.html",
                    md="| STD-A-001 | Should | again | review |\n| STD-B-002 | Must | other | SCP |\n")
        rows = b.parse_register([p1, p2])
        self.assertEqual(len(rows), 3)
        self.assertTrue(rows[0]["dup"] and rows[1]["dup"] and not rows[2]["dup"])
        self.assertEqual(rows[1]["anchor"], "STD-A-001-2")
        self.assertEqual(rows[0]["verifier"], "CI")


class FullBuild(unittest.TestCase):
    def test_builds_and_links_resolve(self):
        out = Path(tempfile.mkdtemp())
        stats = b.build(out)
        self.assertTrue((out / "index.html").exists())
        self.assertTrue((out / "assets" / "site.js").exists())
        self.assertFalse((out / "_review").exists())
        # only the kit's link to a non-markdown file may fall outside the site
        self.assertEqual(stats["broken"], [])

    def test_team_build_has_no_technical_text(self):
        out = Path(tempfile.mkdtemp())
        b.build(out)
        for f in out.rglob("*.html"):
            text = f.read_text(encoding="utf-8")
            for bad in ("publish.py", "build_site", "intent-v1", "Local preview", "handbook-as-code", "Reviewer build"):
                self.assertNotIn(bad, text, f"{bad} leaked into {f.name}")

    def test_review_build_adds_extras(self):
        out = Path(tempfile.mkdtemp())
        b.build(out, review=True)
        self.assertTrue((out / "_review" / "generated" / "standards.html").exists())


if __name__ == "__main__":
    unittest.main()
