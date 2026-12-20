#!/usr/bin/env python3
"""handbook-as-code publisher: a Markdown page tree -> a Confluence Cloud space.

Commands
  validate   check front matter, unique titles, links, XML well-formedness (offline)
  plan       show the page tree; with credentials, also what would be created/updated
  render     write each page as Confluence storage-format HTML to a folder (offline)
  apply      create/update pages in the space (asks for confirmation unless --yes)

Safety: apply never deletes anything. It only creates pages or updates pages whose
title matches a page in this repo. Unchanged pages are skipped (content hash is kept
in the page's version message), so re-running is cheap and idempotent.

Credentials come from environment variables or a local .env file (never committed):
  CONFLUENCE_BASE_URL, CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN, CONFLUENCE_SPACE_KEY
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
PAGES_DIR = ROOT / "pages"
GLOBAL_LABEL = "handbook"
VALID_STATUS = {"draft", "approved"}
LABEL_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


class HandbookError(Exception):
    pass


try:
    import confluence_design as design
except ImportError:  # pragma: no cover
    design = None

# Enterprise visual layer (layouts, panels, lozenges). --plain turns it off.
STYLE = {"design": True}


# --------------------------------------------------------------------------- model
@dataclass
class Node:
    file: Path                      # absolute path of the .md file
    rel: str                        # path relative to the pages dir, posix style
    title: str
    labels: list
    status: str
    toc: bool
    body: str
    is_index: bool
    children: list = field(default_factory=list)
    parent: Optional["Node"] = None
    page_id: Optional[str] = None
    blueprint: str = ""             # "intent-v1" opts the page in to the intent.md page blueprint check


def parse_front_matter(text: str, name: str = "?"):
    text = text.replace("\r\n", "\n").lstrip("﻿")
    if not text.startswith("---\n"):
        raise HandbookError(f"{name}: missing front matter (file must start with '---')")
    end = text.find("\n---", 4)
    if end == -1:
        raise HandbookError(f"{name}: front matter is not closed with '---'")
    meta = {}
    for line in text[4:end].split("\n"):
        if not line.strip() or line.strip().startswith("#"):
            continue
        if ":" not in line:
            raise HandbookError(f"{name}: bad front matter line: {line!r}")
        k, v = line.split(":", 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        meta[k.strip().lower()] = v
    body = text[end + 4:].lstrip("\n")
    return meta, body


def load_node(file: Path, pages_dir: Path, is_index: bool) -> Node:
    rel = file.relative_to(pages_dir).as_posix()
    meta, body = parse_front_matter(file.read_text(encoding="utf-8"), rel)
    title = meta.get("title", "").strip()
    labels = [x.strip() for x in meta.get("labels", "").split(",") if x.strip()]
    toc = meta.get("toc", "true").lower() != "false"
    node = Node(file, rel, title, labels, meta.get("status", "draft").lower(), toc, body, is_index)
    node.blueprint = meta.get("blueprint", "").strip().lower()
    node.owner = meta.get("owner", "").strip()
    return node


def build_tree(pages_dir: Path = PAGES_DIR) -> Node:
    root_file = pages_dir / "_index.md"
    if not root_file.exists():
        raise HandbookError(f"{root_file} not found (the root _index.md is the space home page)")
    root = load_node(root_file, pages_dir, True)

    def walk(directory: Path, parent: Node):
        for entry in sorted(directory.iterdir(), key=lambda p: p.name):
            if entry.is_file() and entry.suffix == ".md" and entry.name != "_index.md":
                child = load_node(entry, pages_dir, False)
            elif entry.is_dir() and (entry / "_index.md").exists():
                child = load_node(entry / "_index.md", pages_dir, True)
            else:
                continue
            child.parent = parent
            parent.children.append(child)
            if entry.is_dir():
                walk(entry, child)

    walk(pages_dir, root)
    return root


def flatten(root: Node):
    out = [root]
    for c in root.children:
        out.extend(flatten(c))
    return out


def link_map(nodes):
    """Absolute .md path -> Node. A directory path maps to its _index.md node."""
    m = {}
    for n in nodes:
        m[n.file.resolve()] = n
        if n.is_index:
            m[n.file.parent.resolve()] = n
    return m


# --------------------------------------------------------------------------- validate
def _strip_code(text: str) -> str:
    """Remove fenced blocks and inline code spans (for raw-HTML detection)."""
    out, fenced = [], False
    for line in text.split("\n"):
        if FENCE_RE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            out.append(re.sub(r"`[^`]*`", "", line))
    return "\n".join(out)


def resolve_link(node: Node, target: str, lmap) -> Optional[Node]:
    path = target.split("#", 1)[0]
    if not path:
        return None
    return lmap.get((node.file.parent / path).resolve())


BLUEPRINT_VERSIONS = {"", "intent-v1"}
BLUEPRINT_ROLES_HINT = "Applies to:"
LIFECYCLE_STAGES = {"govern", "spec", "plan", "build", "test", "deploy", "operate", "evaluate"}
LIFECYCLE_RE = re.compile(r"Lifecycle stage:\**\s*(.+)", re.I)


def _h2_headings(body: str):
    """Return [(line_number, heading_text)] for '## ' headings outside code fences."""
    out, fenced = [], False
    for i, line in enumerate(body.split("\n"), 1):
        if FENCE_RE.match(line):
            fenced = not fenced
            continue
        if not fenced and line.startswith("## "):
            out.append((i, line[3:].strip()))
    return out


def _norm(s: str) -> str:
    """Lowercase, straighten curly apostrophes, collapse separators for heading comparison."""
    s = s.replace("’", "'").replace("‘", "'").lower()
    return re.sub(r"[\s\-_]+", " ", s).strip()


def check_blueprint(n: Node):
    """Return error strings for a page that opted in with `blueprint: intent-v1`.

    The page must follow intent.md section 3, in this order:
      1. first H2  = What's in it for you?  (and an 'Applies to:' line and a 'Lifecycle stage:' line
         before the second H2; stages: Govern, Spec, Plan, Build, Test, Deploy, Operate, Evaluate)
      2. an H2 starting with 'The standard'
      3. an H2 starting with 'Step by step'
      4. an H2 starting with 'Starter boilerplate'
      5. an H2 starting with 'Role responsibilities'
      6. last H2   = Adoption and verification checklist, containing at least one '- [ ]' item
    """
    errs = []
    where = n.rel
    if n.blueprint not in BLUEPRINT_VERSIONS:
        return [f"{where}: unknown blueprint {n.blueprint!r} (use 'intent-v1')"]
    if n.blueprint != "intent-v1":
        return errs
    heads = _h2_headings(n.body)
    names = [_norm(h) for _, h in heads]
    if not heads:
        return [f"{where}: blueprint intent-v1 needs '##' sections (none found)"]
    if not names[0].startswith("what's in it for you"):
        errs.append(f"{where}: first section must be \"What's in it for you?\" (found {heads[0][1]!r})")
    second = heads[1][0] if len(heads) > 1 else len(n.body.split("\n")) + 1
    first_block = "\n".join(n.body.split("\n")[heads[0][0] - 1: second - 1])
    if BLUEPRINT_ROLES_HINT not in first_block:
        errs.append(f"{where}: the WIIFM section must include an 'Applies to:' line naming the roles")
    m = LIFECYCLE_RE.search(first_block)
    if not m:
        errs.append(f"{where}: the WIIFM section must include a 'Lifecycle stage:' line (Govern, Spec, Plan, Build, Test, Deploy, Operate, Evaluate)")
    else:
        given = [x.strip().lower() for x in re.split(r"[,/|]", m.group(1).replace("**", "")) if x.strip()]
        bad = [x for x in given if x not in LIFECYCLE_STAGES]
        if not given or bad:
            errs.append(f"{where}: unknown lifecycle stage {bad or m.group(1)!r}; use Govern, Spec, Plan, Build, Test, Deploy, Operate, Evaluate")
    required = [("the standard", "The standard"), ("step by step", "Step by step"),
                ("starter boilerplate", "Starter boilerplate"),
                ("role responsibilities", "Role responsibilities")]
    cursor = 0
    for prefix, label in required:
        idx = next((i for i in range(cursor, len(names)) if names[i].startswith(prefix)), None)
        if idx is None:
            errs.append(f"{where}: missing section '{label}' (or out of order)")
        else:
            cursor = idx + 1
    if not names[-1].startswith("adoption and verification checklist"):
        errs.append(f"{where}: last section must be 'Adoption and verification checklist' (found {heads[-1][1]!r})")
    else:
        tail = "\n".join(n.body.split("\n")[heads[-1][0]:])
        if not re.search(r"^\s*[-*] \[[ xX]\] ", tail, re.M):
            errs.append(f"{where}: the checklist section needs at least one '- [ ]' item")
    return errs


def validate(root: Node):
    """Return (errors, warnings)."""
    nodes = flatten(root)
    lmap = link_map(nodes)
    errors, warnings = [], []
    seen = {}
    for n in nodes:
        where = n.rel
        if not n.title:
            errors.append(f"{where}: title is required")
        key = n.title.lower()
        if key in seen:
            errors.append(f"{where}: duplicate title {n.title!r} (also {seen[key]})")
        seen[key] = where
        if n.status not in VALID_STATUS:
            errors.append(f"{where}: status must be one of {sorted(VALID_STATUS)}")
        for lab in n.labels:
            if not LABEL_RE.match(lab):
                errors.append(f"{where}: bad label {lab!r} (lowercase, digits, hyphens)")
        if not n.body.strip():
            errors.append(f"{where}: empty body")
        if n.blueprint:
            errors.extend(check_blueprint(n))
        fenced = False
        for i, line in enumerate(n.body.split("\n"), 1):
            if FENCE_RE.match(line):
                fenced = not fenced
                continue
            if fenced:
                continue
            if re.match(r"^# ", line):
                warnings.append(f"{where}:{i}: H1 found (Confluence shows the title; use ##)")
            for m in LINK_RE.finditer(line):
                target = m.group(2)
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                if resolve_link(n, target, lmap) is None:
                    errors.append(f"{where}:{i}: broken link {target!r}")
        if fenced:
            errors.append(f"{where}: unclosed code fence")
        if re.search(r"<[A-Za-z/!]", _strip_code(n.body)):
            errors.append(f"{where}: raw HTML or '<tag>' text outside code (wrap it in backticks)")
        if len(n.body.split("\n")) < 8 and not n.is_index and n.rel != "_index.md":
            warnings.append(f"{where}: very short page ({len(n.body.splitlines())} lines)")
    if not errors:
        for n in nodes:
            try:
                check_well_formed(render_body(n, lmap))
            except HandbookError as e:
                errors.append(f"{n.rel}: {e}")
    return errors, warnings


def check_well_formed(storage: str):
    try:
        ET.fromstring(
            '<root xmlns:ac="http://atlassian.com/content" xmlns:ri="http://atlassian.com/resource">'
            + storage + "</root>"
        )
    except ET.ParseError as e:
        raise HandbookError(f"generated storage XML is not well-formed: {e}")


# --------------------------------------------------------------------------- render
CODE_LANGS = {
    "bash": "bash", "sh": "bash", "shell": "bash", "java": "java", "python": "python", "py": "python",
    "javascript": "javascript", "js": "javascript", "typescript": "javascript", "ts": "javascript",
    "sql": "sql", "xml": "xml", "yaml": "yaml", "yml": "yaml", "json": "json", "powershell": "powershell",
}
INFO_WORDS = {"tenet", "note", "tip", "principle"}
WARN_WORDS = {"warning", "anti-pattern", "antipattern", "caution", "risk"}


def _cdata(s: str) -> str:
    return "<![CDATA[" + s.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def _rewrite_links(body: str, node: Node, lmap) -> str:
    out, fenced = [], False
    for line in body.split("\n"):
        if FENCE_RE.match(line):
            fenced = not fenced
            out.append(line)
            continue
        if fenced:
            out.append(line)
            continue

        def sub(m):
            text, target = m.group(1), m.group(2)
            if re.match(r"^(https?:|mailto:|#)", target):
                return m.group(0)
            dest = resolve_link(node, target, lmap)
            if dest is None:
                return m.group(0)
            return f"[{text}](confluence-page:{urllib.parse.quote(dest.title, safe='')})"

        out.append(LINK_RE.sub(sub, line))
    return "\n".join(out)


def render_body(node: Node, lmap, banner: bool = True) -> str:
    try:
        import markdown
    except ImportError:
        raise HandbookError("the 'markdown' package is missing: pip install -r requirements.txt")

    text = _rewrite_links(node.body, node, lmap)
    rendered = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"],
                                 output_format="xhtml")

    stash = []

    def code_sub(m):
        lang = CODE_LANGS.get((m.group(1) or "").lower(), "none")
        if (m.group(1) or "").lower() == "diagram" and STYLE["design"] and design:
            stash.append(design.render_diagram(html.unescape(m.group(2))))
            return f"@@CODE{len(stash) - 1}@@"
        code = html.unescape(m.group(2)).rstrip("\n")
        if STYLE["design"] and design:
            stash.append(design.style_code(lang, code))
        else:
            stash.append(
                '<ac:structured-macro ac:name="code"><ac:parameter ac:name="language">' + lang +
                '</ac:parameter><ac:plain-text-body>' + _cdata(code) + "</ac:plain-text-body></ac:structured-macro>")
        return f"@@CODE{len(stash) - 1}@@"

    rendered = re.sub(r'<pre><code(?: class="language-([\w+#-]+)")?>(.*?)</code></pre>', code_sub,
                      rendered, flags=re.S)

    # task markers
    rendered = re.sub(r"<li>\[ \]\s*", "<li>☐ ", rendered)
    rendered = re.sub(r"<li>\[[xX]\]\s*", "<li>☑ ", rendered)

    # callouts: a blockquote may hold several (Markdown merges adjacent quotes), so split at each keyword
    words = "|".join(sorted((re.escape(w) for w in INFO_WORDS | WARN_WORDS), key=len, reverse=True))
    boundary = re.compile(r"(?=\s*<p><strong>(?:" + words + r")[:.]?</strong>)", re.I)

    def panel(segment: str) -> str:
        w = re.match(r"\s*<p><strong>([A-Za-z -]+?)[:.]?</strong>", segment)
        word = w.group(1).strip().lower() if w else ""
        name = "info" if word in INFO_WORDS else "warning" if word in WARN_WORDS else None
        if not name:
            return f"<blockquote>{segment}</blockquote>"
        if STYLE["design"] and design:
            styled = design.style_callout(word, segment)
            if styled:
                return styled
        return (f'<ac:structured-macro ac:name="{name}"><ac:rich-text-body>{segment}'
                f"</ac:rich-text-body></ac:structured-macro>")

    def quote_sub(m):
        segments = [x for x in boundary.split(m.group(1)) if x.strip()]
        return "\n".join(panel(x) for x in segments)

    rendered = re.sub(r"<blockquote>(.*?)</blockquote>", quote_sub, rendered, flags=re.S)

    # internal page links
    def link_sub(m):
        title = urllib.parse.unquote(m.group(1))
        label = html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))
        return (f'<ac:link><ri:page ri:content-title="{html.escape(title, quote=True)}" />'
                f"<ac:plain-text-link-body>{_cdata(label)}</ac:plain-text-link-body></ac:link>")

    rendered = re.sub(r'<a href="confluence-page:([^"]+)">(.*?)</a>', link_sub, rendered, flags=re.S)

    if STYLE["design"] and design:
        result = design.assemble(node, design.style_tables(rendered), banner)
        for i, block in enumerate(stash):
            result = result.replace(f"@@CODE{i}@@", block)
        return result

    head = ""
    colour, label = ("Green", "APPROVED") if node.status == "approved" else ("Yellow", "DRAFT")
    head += (f'<p><ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">{colour}'
             f'</ac:parameter><ac:parameter ac:name="title">{label}</ac:parameter></ac:structured-macro></p>')
    if node.toc and not node.is_index:
        head += ('<ac:structured-macro ac:name="toc"><ac:parameter ac:name="maxLevel">3</ac:parameter>'
                 "</ac:structured-macro>")
    tail = ""
    if node.children:
        tail += ('<h2>In this section</h2><ac:structured-macro ac:name="children">'
                 '<ac:parameter ac:name="depth">1</ac:parameter></ac:structured-macro>')
    if banner:
        tail += ("<hr /><p><em>Source: handbook-as-code repository, <code>pages/" + html.escape(node.rel) +
                 "</code>. Edit the source file; changes made here are overwritten on the next publish.</em></p>")
    result = head + rendered + tail
    for i, block in enumerate(stash):
        result = result.replace(f"@@CODE{i}@@", block)
    return result


# --------------------------------------------------------------------------- Confluence API
class ApiError(Exception):
    pass


class Confluence:
    def __init__(self, base_url: str, email: str, token: str, pause: float = 0.15):
        base = base_url.rstrip("/")
        if base.endswith("/wiki"):
            base = base[:-5]
        self.base = base
        self.auth = "Basic " + base64.b64encode(f"{email}:{token}".encode()).decode()
        self.pause = pause

    def _req(self, method, path, params=None, body=None):
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        data = json.dumps(body).encode() if body is not None else None
        for attempt in range(6):
            req = urllib.request.Request(url, data=data, method=method, headers={
                "Authorization": self.auth, "Accept": "application/json",
                "Content-Type": "application/json", "User-Agent": "handbook-as-code"})
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    raw = resp.read().decode() or "{}"
                    time.sleep(self.pause)
                    return json.loads(raw)
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")
                if e.code in (429, 502, 503, 504) and attempt < 5:
                    time.sleep(float(e.headers.get("Retry-After", 2 ** attempt)))
                    continue
                raise ApiError(f"{method} {path} -> HTTP {e.code}: {detail[:600]}")
            except urllib.error.URLError as e:
                if attempt < 5:
                    time.sleep(2 ** attempt)
                    continue
                raise ApiError(f"{method} {path} failed: {e}")
        raise ApiError(f"{method} {path} failed after retries")

    def get_space(self, key):
        res = self._req("GET", "/wiki/api/v2/spaces", {"keys": key}).get("results", [])
        if not res:
            raise ApiError(f"space {key!r} not found, or this account cannot see it")
        return res[0]

    def find_page(self, space_id, title):
        res = self._req("GET", "/wiki/api/v2/pages",
                        {"space-id": space_id, "title": title, "status": "current"}).get("results", [])
        return res[0] if res else None

    def get_page(self, page_id):
        return self._req("GET", f"/wiki/api/v2/pages/{page_id}")

    def create_page(self, space_id, parent_id, title, body):
        payload = {"spaceId": str(space_id), "status": "current", "title": title,
                   "body": {"representation": "storage", "value": body}}
        if parent_id:
            payload["parentId"] = str(parent_id)
        return self._req("POST", "/wiki/api/v2/pages", body=payload)

    def update_page(self, page_id, parent_id, title, body, version, message):
        payload = {"id": str(page_id), "status": "current", "title": title,
                   "body": {"representation": "storage", "value": body},
                   "version": {"number": version, "message": message}}
        if parent_id:
            payload["parentId"] = str(parent_id)
        return self._req("PUT", f"/wiki/api/v2/pages/{page_id}", body=payload)

    def add_labels(self, page_id, labels):
        if labels:
            self._req("POST", f"/wiki/rest/api/content/{page_id}/label",
                      body=[{"prefix": "global", "name": x} for x in labels])


# --------------------------------------------------------------------------- apply / plan
def content_digest(node: Node, body: str, parent_title: str, labels) -> str:
    h = hashlib.sha256()
    for part in (node.title, parent_title, body, ",".join(labels)):
        h.update(part.encode("utf-8"))
        h.update(b"\x00")
    return h.hexdigest()[:16]


def page_labels(node: Node):
    return sorted(set([GLOBAL_LABEL] + node.labels))


def run_publish(root: Node, api, space_key: str, only: Optional[str] = None, dry_run: bool = False,
                banner: bool = True, log=print):
    """Create or update pages. Returns a summary dict. Never deletes."""
    nodes = flatten(root)
    lmap = link_map(nodes)
    space = api.get_space(space_key)
    space_id, home_id = space["id"], space.get("homepageId")
    summary = {"created": 0, "updated": 0, "unchanged": 0}

    def ensure_id(node: Node):
        """Page id of a node that is not part of this run (an ancestor when --only is used)."""
        if node.page_id:
            return node.page_id
        found = api.get_page(home_id) if node.parent is None and home_id else api.find_page(space_id, node.title)
        if not found:
            raise ApiError(f"ancestor page {node.title!r} does not exist yet; publish it first (drop --only)")
        node.page_id = found["id"]
        return node.page_id

    for n in nodes:
        if only and not n.rel.startswith(only):
            continue
        body = render_body(n, lmap, banner)
        labels = page_labels(n)
        digest = content_digest(n, body, n.parent.title if n.parent else "", labels)
        message = f"handbook-as-code {digest}"
        if n.parent is None:
            existing = api.get_page(home_id) if home_id else api.find_page(space_id, n.title)
            parent_id = None
        else:
            existing = api.find_page(space_id, n.title)
            parent_id = "dry-run" if (dry_run and not n.parent.page_id) else ensure_id(n.parent)
        if existing:
            n.page_id = existing["id"]
            cur = existing if "version" in existing else api.get_page(existing["id"])
            version = cur.get("version") or {}
            if version.get("message") == message:
                summary["unchanged"] += 1
                log(f"  =  {n.rel}")
            else:
                summary["updated"] += 1
                log(f"  ~  update  {n.rel}")
                if not dry_run:
                    api.update_page(n.page_id, parent_id, n.title, body, version.get("number", 1) + 1, message)
        else:
            summary["created"] += 1
            log(f"  +  create  {n.rel}")
            if dry_run:
                n.page_id = "dry-run"
            else:
                created = api.create_page(space_id, parent_id or home_id, n.title, body)
                n.page_id = created["id"]
                # Stamp the content hash so the next run can skip this page when unchanged.
                api.update_page(n.page_id, parent_id or home_id, n.title, body, 2, message)
        if not dry_run and n.page_id != "dry-run":
            api.add_labels(n.page_id, labels)
    return summary


# --------------------------------------------------------------------------- cli
def load_env():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def get_api(required: bool):
    load_env()
    keys = ("CONFLUENCE_BASE_URL", "CONFLUENCE_EMAIL", "CONFLUENCE_API_TOKEN", "CONFLUENCE_SPACE_KEY")
    missing = [k for k in keys if not os.environ.get(k)]
    if missing:
        if required:
            raise HandbookError("missing environment variables: " + ", ".join(missing) + " (see .env.example)")
        return None, None
    api = Confluence(os.environ["CONFLUENCE_BASE_URL"], os.environ["CONFLUENCE_EMAIL"],
                     os.environ["CONFLUENCE_API_TOKEN"])
    return api, os.environ["CONFLUENCE_SPACE_KEY"]


def print_tree(node: Node, depth=0):
    print("  " * depth + f"- {node.title}  [{node.rel}]")
    for c in node.children:
        print_tree(c, depth + 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["validate", "plan", "render", "apply"])
    ap.add_argument("--pages", default=str(PAGES_DIR), help="pages directory")
    ap.add_argument("--out", default=str(ROOT / "build"), help="output folder for render")
    ap.add_argument("--only", help="only publish pages whose path starts with this (e.g. 03-scaling)")
    ap.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    ap.add_argument("--no-banner", action="store_true", help="omit the 'managed in repo' footer")
    ap.add_argument("--plain", action="store_true", help="plain rendering without the enterprise visual layer")
    args = ap.parse_args(argv)
    STYLE["design"] = not args.plain

    try:
        root = build_tree(Path(args.pages))
        nodes = flatten(root)
        errors, warnings = validate(root)
        for w in warnings:
            print("warning:", w)
        for e in errors:
            print("ERROR:", e)
        if errors:
            print(f"\n{len(errors)} error(s). Fix them before publishing.")
            return 1
        if args.command == "validate":
            print(f"OK: {len(nodes)} pages, {len(warnings)} warning(s).")
            return 0
        if args.command == "render":
            out = Path(args.out)
            out.mkdir(parents=True, exist_ok=True)
            lmap = link_map(nodes)
            for n in nodes:
                target = out / (n.rel[:-3] + ".storage.html")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(render_body(n, lmap, not args.no_banner), encoding="utf-8")
            print(f"Rendered {len(nodes)} pages to {out}")
            return 0
        if args.command == "plan":
            print_tree(root)
            api, space = get_api(required=False)
            if api:
                print(f"\nPlan against space {space}:")
                s = run_publish(root, api, space, args.only, dry_run=True, banner=not args.no_banner)
                print(f"\nWould create {s['created']}, update {s['updated']}, leave {s['unchanged']} unchanged.")
            else:
                print("\n(no credentials set: showing the tree only)")
            return 0
        api, space = get_api(required=True)
        print(f"About to publish {len(nodes)} pages to space {space} at {api.base}.")
        print("Nothing is deleted. Existing pages with the same titles are updated.")
        if not args.yes and input("Type 'yes' to continue: ").strip().lower() != "yes":
            print("Aborted.")
            return 2
        s = run_publish(root, api, space, args.only, dry_run=False, banner=not args.no_banner)
        print(f"\nDone: created {s['created']}, updated {s['updated']}, unchanged {s['unchanged']}.")
        return 0
    except (HandbookError, ApiError) as e:
        print("ERROR:", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
