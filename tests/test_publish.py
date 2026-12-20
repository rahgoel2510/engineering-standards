import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import publish as p  # noqa: E402


def make_tree(files: dict) -> Path:
    d = Path(tempfile.mkdtemp())
    for rel, text in files.items():
        f = d / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    return d


def page(title, body, extra=""):
    return f"---\ntitle: {title}\nlabels: a, b-c\nstatus: draft\n{extra}---\n{body}\n"


GOOD = {
    "_index.md": page("Home", "Intro\n\n## Section\n" + "text\n" * 8),
    "01-x/_index.md": page("X", "X intro\n\n- [Y page](y.md)\n" + "text\n" * 8),
    "01-x/y.md": page("Y", "Body with [home](../_index.md) and [X](_index.md)\n\n"
                           "> **Tenet:** keep it simple\n\n> **Warning:** careful\n\n"
                           "| a | b |\n|---|---|\n| 1 | 2 |\n\n- [ ] todo\n- [x] done\n\n"
                           "```python\nprint('a < b && c')\n```\n\n```text\nA --> B\n```\n"),
    "02-z.md": page("Z", "Z body\n" * 9),
}


class FakeApi:
    def __init__(self):
        self.pages = {}
        self.next_id = 100
        self.calls = []
        self.labels = {}
        self.pages["1"] = {"id": "1", "title": "Home default", "parentId": None,
                           "version": {"number": 1, "message": ""}}

    def get_space(self, key):
        return {"id": "S1", "homepageId": "1"}

    def find_page(self, space_id, title):
        for pg in self.pages.values():
            if pg["title"] == title:
                return dict(pg)
        return None

    def get_page(self, pid):
        return dict(self.pages[pid])

    def create_page(self, space_id, parent_id, title, body):
        self.next_id += 1
        pid = str(self.next_id)
        assert parent_id in self.pages, f"parent {parent_id} must exist before child {title}"
        self.pages[pid] = {"id": pid, "title": title, "parentId": parent_id, "body": body,
                           "version": {"number": 1, "message": ""}}
        self.calls.append(("create", title))
        return {"id": pid}

    def update_page(self, pid, parent_id, title, body, version, message):
        self.pages[pid].update(title=title, body=body, version={"number": version, "message": message})
        if parent_id:
            self.pages[pid]["parentId"] = parent_id
        self.calls.append(("update", title))

    def add_labels(self, pid, labels):
        self.labels[pid] = set(labels)


class FrontMatterTests(unittest.TestCase):
    def test_parse(self):
        meta, body = p.parse_front_matter("---\ntitle: A\nlabels: x, y\n---\nHello\n")
        self.assertEqual(meta["title"], "A")
        self.assertEqual(body.strip(), "Hello")

    def test_missing(self):
        with self.assertRaises(p.HandbookError):
            p.parse_front_matter("no front matter")


class TreeTests(unittest.TestCase):
    def setUp(self):
        self.root = p.build_tree(make_tree(GOOD))

    def test_structure_and_order(self):
        self.assertEqual(self.root.title, "Home")
        self.assertEqual([c.title for c in self.root.children], ["X", "Z"])
        self.assertEqual([c.title for c in self.root.children[0].children], ["Y"])
        self.assertIs(self.root.children[0].children[0].parent, self.root.children[0])

    def test_validate_ok(self):
        errors, _ = p.validate(self.root)
        self.assertEqual(errors, [])

    def test_duplicate_title(self):
        files = dict(GOOD)
        files["03-dup.md"] = page("Z", "dup\n" * 9)
        errors, _ = p.validate(p.build_tree(make_tree(files)))
        self.assertTrue(any("duplicate title" in e for e in errors))

    def test_broken_link(self):
        files = dict(GOOD)
        files["04-bad.md"] = page("Bad", "see [nope](missing.md)\n" + "x\n" * 9)
        errors, _ = p.validate(p.build_tree(make_tree(files)))
        self.assertTrue(any("broken link" in e for e in errors))

    def test_raw_html_outside_code_rejected(self):
        files = dict(GOOD)
        files["05-html.md"] = page("Html", "use <name> here and `<ok>` there\n" + "x\n" * 9)
        errors, _ = p.validate(p.build_tree(make_tree(files)))
        self.assertTrue(any("raw HTML" in e for e in errors))

    def test_bad_label_and_status(self):
        files = dict(GOOD)
        files["06-l.md"] = "---\ntitle: L\nlabels: Bad Label\nstatus: wip\n---\n" + "x\n" * 9
        errors, _ = p.validate(p.build_tree(make_tree(files)))
        self.assertTrue(any("bad label" in e for e in errors))
        self.assertTrue(any("status must be" in e for e in errors))


BLUEPRINT_BODY = (
    "## What's in it for you?\nSaves a day of back and forth.\n**Applies to:** Sr SDE, SRE\n**Lifecycle stage:** Build, Test\n\n"
    "## The standard\n| ID | Level | Statement | Enforced by |\n|---|---|---|---|\n| STD-X-001 | Must | Do it | CI |\n\n"
    "## Step by step (AI-SDLC)\n1. Spec\n2. Build\n\n"
    "## Starter boilerplate\n```text\nsteering stub\n```\n\n"
    "## Role responsibilities\n| Role | Does |\n|---|---|\n| SRE | runs it |\n\n"
    "## Adoption and verification checklist\n- [ ] check one\n"
)


class BlueprintTests(unittest.TestCase):
    def _errors(self, body, blueprint="intent-v1"):
        files = dict(GOOD)
        files["07-bp.md"] = page("BP", body, extra=f"blueprint: {blueprint}\n")
        errors, _ = p.validate(p.build_tree(make_tree(files)))
        return errors

    def test_conforming_page_passes(self):
        self.assertEqual(self._errors(BLUEPRINT_BODY), [])

    def test_curly_apostrophe_and_hyphenated_step_accepted(self):
        body = BLUEPRINT_BODY.replace("What's", "What’s").replace("Step by step", "Step-by-step")
        self.assertEqual(self._errors(body), [])

    def test_legacy_page_without_flag_is_not_checked(self):
        self.assertEqual(self._errors("## Why\n" + "text\n" * 9, blueprint=""), [])

    def test_wiifm_must_be_first(self):
        body = "## Intro\ntext\n\n" + BLUEPRINT_BODY
        self.assertTrue(any("first section" in e for e in self._errors(body)))

    def test_missing_applies_to(self):
        body = BLUEPRINT_BODY.replace("**Applies to:** Sr SDE, SRE\n", "")
        self.assertTrue(any("Applies to" in e for e in self._errors(body)))

    def test_missing_lifecycle_stage(self):
        body = BLUEPRINT_BODY.replace("**Lifecycle stage:** Build, Test\n", "")
        self.assertTrue(any("Lifecycle stage" in e for e in self._errors(body)))

    def test_unknown_lifecycle_stage(self):
        body = BLUEPRINT_BODY.replace("Build, Test", "Build, Ship")
        self.assertTrue(any("unknown lifecycle stage" in e for e in self._errors(body)))

    def test_missing_boilerplate(self):
        body = BLUEPRINT_BODY.replace("## Starter boilerplate\n```text\nsteering stub\n```\n\n", "")
        self.assertTrue(any("Starter boilerplate" in e for e in self._errors(body)))

    def test_checklist_must_be_last_and_have_items(self):
        body = BLUEPRINT_BODY + "\n## Related\ntext\n"
        self.assertTrue(any("last section" in e for e in self._errors(body)))
        body = BLUEPRINT_BODY.replace("- [ ] check one", "just prose")
        self.assertTrue(any("- [ ]" in e for e in self._errors(body)))

    def test_heading_inside_code_fence_ignored(self):
        body = BLUEPRINT_BODY.replace("steering stub", "## What's in it for you?\\nfake")
        self.assertEqual(self._errors(body), [])

    def test_unknown_blueprint_rejected(self):
        self.assertTrue(any("unknown blueprint" in e for e in self._errors(BLUEPRINT_BODY, "v9")))


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.root = p.build_tree(make_tree(GOOD))
        self.lmap = p.link_map(p.flatten(self.root))
        self.y = self.root.children[0].children[0]
        self.html = p.render_body(self.y, self.lmap)

    def test_well_formed(self):
        p.check_well_formed(self.html)

    def test_code_macro_keeps_raw_text(self):
        self.assertIn('ac:name="code"', self.html)
        self.assertIn("print('a < b && c')", self.html)
        self.assertIn("<![CDATA[", self.html)

    def test_page_links(self):
        self.assertIn('<ri:page ri:content-title="Home" />', self.html)
        self.assertIn('<ri:page ri:content-title="X" />', self.html)

    def test_callouts_and_tasks(self):
        self.assertIn('ac:name="info"', self.html)
        self.assertIn('ac:name="warning"', self.html)
        self.assertIn("☐ todo", self.html)
        self.assertIn("☑ done", self.html)

    def test_table_and_toc_and_banner(self):
        self.assertIn("<table>", self.html)
        self.assertIn("data-highlight-colour", self.html)
        self.assertIn("Source: handbook-as-code", self.html)

    def test_index_renders_child_cards(self):
        h = p.render_body(self.root.children[0], self.lmap)
        self.assertIn('ac:type="three_equal"', h)
        self.assertIn('<ri:page ri:content-title="Y" />', h)
        self.assertNotIn('ac:name="toc"', h)


class PublishTests(unittest.TestCase):
    def test_creates_parents_first_then_skips_unchanged(self):
        root = p.build_tree(make_tree(GOOD))
        api = FakeApi()
        s1 = p.run_publish(root, api, "ENG", log=lambda *_: None)
        self.assertEqual(s1["created"], 3)       # X, Y, Z (home is updated in place)
        self.assertEqual(s1["updated"], 1)       # home page
        titles = {pg["title"]: pg for pg in api.pages.values()}
        self.assertEqual(titles["Y"]["parentId"], titles["X"]["id"])
        self.assertEqual(titles["X"]["parentId"], "1")
        self.assertEqual(titles["Home"]["id"], "1")
        self.assertIn("handbook", api.labels[titles["Y"]["id"]])
        api.calls.clear()
        root2 = p.build_tree(make_tree(GOOD))
        s2 = p.run_publish(root2, api, "ENG", log=lambda *_: None)
        self.assertEqual(s2, {"created": 0, "updated": 0, "unchanged": 4})
        self.assertEqual(api.calls, [])

    def test_change_triggers_update_only_for_that_page(self):
        api = FakeApi()
        p.run_publish(p.build_tree(make_tree(GOOD)), api, "ENG", log=lambda *_: None)
        files = dict(GOOD)
        files["02-z.md"] = page("Z", "Changed body\n" * 9)
        api.calls.clear()
        s = p.run_publish(p.build_tree(make_tree(files)), api, "ENG", log=lambda *_: None)
        # Z changed, and the home page's card for Z shows Z's summary, so home refreshes too.
        self.assertEqual(s["updated"], 2)
        self.assertEqual(sorted(api.calls), [("update", "Home"), ("update", "Z")])

    def test_dry_run_changes_nothing(self):
        api = FakeApi()
        s = p.run_publish(p.build_tree(make_tree(GOOD)), api, "ENG", dry_run=True, log=lambda *_: None)
        self.assertEqual(s["created"], 3)
        self.assertEqual(api.calls, [])
        self.assertEqual(len(api.pages), 1)

    def test_only_requires_existing_ancestors(self):
        api = FakeApi()
        root = p.build_tree(make_tree(GOOD))
        with self.assertRaises(p.ApiError):
            p.run_publish(root, api, "ENG", only="01-x/y.md", log=lambda *_: None)


if __name__ == "__main__":
    unittest.main()
