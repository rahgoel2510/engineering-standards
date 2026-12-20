import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import github_export as G  # noqa: E402


class ExportTests(unittest.TestCase):
    def test_diagram_becomes_mermaid(self):
        out = G.diagram_to_mermaid("caption: a | b\nstages: One ~ first | Two\nband: Everywhere\ncols: x | y")
        self.assertTrue(out.startswith("```mermaid\nflowchart TB"))
        self.assertIn("N1 --> N2", out)
        self.assertIn("<i>a</i>", out)
        self.assertIn("Everywhere", out)
        self.assertNotIn("stages:", out)

    def test_whole_export_has_no_diagram_fences_and_renames_indexes(self):
        files = G.build()
        self.assertIn("README.md", files)
        self.assertIn("01-engineering-practices/README.md", files)
        self.assertFalse(any("_index" in k for k in files))
        self.assertFalse(any("```diagram" in v for v in files.values()))
        self.assertFalse(any("_index.md" in v for v in files.values()))
        self.assertIn("## Contents", files["README.md"])

    def test_committed_handbook_is_current(self):
        self.assertEqual(G.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()


class SiteDiagramTests(unittest.TestCase):
    def test_site_draws_diagram_blocks(self):
        import build_site as B
        out = B.diagram_html("caption: a | b\nstages: One ~ first | Two\nband: Everywhere\ncols: x | y")
        self.assertIn("Everywhere", out)
        self.assertIn("first", out)
        self.assertNotIn("stages:", out)
