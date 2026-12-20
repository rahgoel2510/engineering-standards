#!/usr/bin/env python3
"""Build a local replica of the Confluence space, from the same Markdown that publish.py publishes.

The default build shows only what teams will see in Confluence: the handbook pages, rendered the way
publish.py renders them (status lozenge, table of contents, info and warning panels, code macro,
"In this section" child list). No source paths, build notes or review tooling appear on any page.

  python tools/build_site.py             -> site/          (team replica)
  python tools/build_site.py --review    -> site-review/   (adds reviewer-only extras: rules page,
                                                            standards register, conversion status, legacy kit)

Nothing is written to Confluence and no credentials are used. Open index.html in a browser.
"""
from __future__ import annotations

import argparse
import confluence_design as CD
import site_landing as L
import site_journey as JR
import site_nav as N
import site_anim as A
import site_roadmap as RM
import html
import json
import math
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish as P  # noqa: E402
import site_design as D  # noqa: E402

try:
    import markdown
except ImportError:  # pragma: no cover
    sys.exit("The 'markdown' package is required: pip install -r requirements.txt")

ROOT = P.ROOT
REPO = ROOT.parent
SPACE_NAME = CD.BRAND.get("title", "Engineering Playbook")          # change with --name; it is only the label of the space in this preview
STD_RE = re.compile(r"\bSTD-[A-Z]+-\d+\b")
STD_ROW_RE = re.compile(r"^\|\s*(?:(STD-[A-Z]+-\d+)\s*\|\s*)?(Must|Should|May)\s*\|(.*)\|\s*$")
LEVELS = {"Must", "Should", "May"}
REVIEW_DIR = "_review"
INFO_WORDS = P.INFO_WORDS
WARN_WORDS = P.WARN_WORDS


# --------------------------------------------------------------------------- model
@dataclass
class Page:
    id: str
    title: str
    kind: str                       # handbook | kit | rules | generated | group
    out: str                        # path relative to the site root, posix
    src: Optional[Path] = None
    md: str = ""
    html_body: str = ""
    meta: dict = field(default_factory=dict)
    parent: Optional["Page"] = None
    children: list = field(default_factory=list)
    is_index: bool = False

    def root_prefix(self) -> str:
        return "../" * self.out.count("/")


def rel_link(frm: Page, to_out: str) -> str:
    return os.path.relpath(to_out, os.path.dirname(frm.out) or ".").replace("\\", "/")


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


# --------------------------------------------------------------------------- collection
def _owner(file: Path) -> str:
    meta, _ = P.parse_front_matter(file.read_text(encoding="utf-8"), file.name)
    return meta.get("owner", "").strip()


def _order(file: Path) -> int:
    """Optional front matter 'order: N' puts a page in reading order inside its section."""
    try:
        meta = P.parse_front_matter(file.read_text(encoding="utf-8"), file.name)[0]
        return int(meta.get("order", 999))
    except Exception:
        return 999


def collect_handbook(pages: list) -> Page:
    tree = P.build_tree(ROOT / "pages")

    def make(node: P.Node, parent: Optional[Page]) -> Page:
        rel = node.rel[:-3]
        out = (rel[:-len("_index")] + "index.html") if node.is_index else f"{rel}.html"
        pg = Page(id="h:" + node.rel, title=node.title, kind="handbook", out=out, src=node.file, md=node.body,
                  is_index=node.is_index, parent=parent,
                  meta={"labels": node.labels, "status": node.status, "toc": node.toc,
                        "blueprint": node.blueprint, "owner": _owner(node.file), "order": _order(node.file)})
        if parent:
            parent.children.append(pg)
        pages.append(pg)
        for c in node.children:
            make(c, pg)
        pg.children.sort(key=lambda c: c.meta.get("order", 999))      # stable: ties keep file-name order
        return pg

    return make(tree, None)


def strip_front_matter(text: str) -> str:
    text = text.replace("\r\n", "\n").lstrip("\ufeff")
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[end + 4:].lstrip("\n")
    return text


def first_h1(text: str, fallback: str):
    m = re.search(r"^# +(.+)$", text, re.M)
    if not m:
        return fallback, text
    return m.group(1).strip(), (text[:m.start()] + text[m.end():]).lstrip("\n")


def collect_kit(pages: list) -> Optional[Page]:
    dirs = sorted(d for d in REPO.iterdir()
                  if d.is_dir() and re.match(r"^\d\d-", d.name) and d.name != "handbook-as-code")
    if not dirs:
        return None
    group = Page(id="k:", title="Governance Kit (legacy)", kind="group", out=f"{REVIEW_DIR}/kit/index.html", is_index=True)
    pages.append(group)

    def add(parent, f, out):
        text = strip_front_matter(f.read_text(encoding="utf-8"))
        title, body = first_h1(text, f.stem.replace("-", " ").title())
        pg = Page(id="k:" + f.relative_to(REPO).as_posix(), title=title, kind="kit", out=out, src=f, md=body, parent=parent,
                  meta={"labels": [], "status": "", "blueprint": "", "owner": ""})
        parent.children.append(pg)
        pages.append(pg)

    if (REPO / "README.md").exists():
        add(group, REPO / "README.md", f"{REVIEW_DIR}/kit/README.html")
    for d in dirs:
        files = sorted(d.rglob("*.md"))
        if not files:
            continue
        sec = Page(id=f"k:{d.name}", title=d.name, kind="group", out=f"{REVIEW_DIR}/kit/{d.name}/index.html",
                   is_index=True, parent=group)
        group.children.append(sec)
        pages.append(sec)
        for f in files:
            add(sec, f, f"{REVIEW_DIR}/kit/{f.relative_to(REPO).as_posix()[:-3]}.html")
    return group


def collect_rules(pages: list) -> Optional[Page]:
    f = REPO / "intent.md"
    if not f.exists():
        return None
    _, body = first_h1(f.read_text(encoding="utf-8"), "intent.md")
    pg = Page(id="r:intent", title="Rules of Record", kind="rules", out=f"{REVIEW_DIR}/rules/intent.html", src=f, md=body,
              meta={"labels": [], "status": "", "blueprint": "", "owner": ""})
    pages.append(pg)
    return pg


# --------------------------------------------------------------------------- markdown -> Confluence-like html
def code_macro(code_html: str, lang: str) -> str:
    code = code_html.rstrip("\n")
    gutter = "\n".join(str(i) for i in range(1, code.count("\n") + 2))
    return (f'<div class="code-macro"><div class="gutter">{gutter}</div>'
            f'<pre class="code" data-lang="{_esc(lang)}"><code>{code}</code></pre>'
            f'<button class="copy" type="button">Copy</button></div>')


def diagram_html(spec: str) -> str:
    """Infographic for a ```diagram block: same rows and colours as the Confluence rendering."""
    import confluence_design as D
    rows = D.parse_diagram(spec)
    out = ['<div class="diagram" style="margin:16px 0;display:flex;flex-direction:column;gap:6px">']
    captions = []
    for kind, items in rows:
        if kind == "title":
            out.append(f'<div style="font-weight:700">{_esc(items[0] if items else "")}</div>')
        elif kind == "caption":
            captions = items
        elif kind == "stages":
            tiles = []
            for i, item in enumerate(items):
                text, _, detail = item.partition("~")
                cap = f'<div style="font-size:12px;opacity:.85">{_esc(captions[i])}</div>' if i < len(captions) else ""
                det = f'<div style="font-weight:400;font-size:13px">{_esc(detail.strip())}</div>' if detail.strip() else ""
                arrow = ' <span aria-hidden="true">\u2192</span>' if i < len(items) - 1 else ""
                tiles.append(f'<div style="flex:1;min-width:110px;padding:10px;border-radius:6px;color:#fff;'
                             f'background:{D.STAGE_COLOURS[i % len(D.STAGE_COLOURS)]};text-align:center">'
                             f'{cap}<strong>{_esc(text.strip())}{arrow}</strong>{det}</div>')
            captions = []
            out.append('<div style="display:flex;gap:6px;flex-wrap:wrap">' + "".join(tiles) + "</div>")
        else:
            bg, fg = (D.NAVY, "#fff") if kind == "band" else (D.SOFT, D.INK)
            tiles = "".join(f'<div style="flex:1;min-width:110px;padding:8px;border-radius:6px;background:{bg};'
                            f'color:{fg};text-align:center;font-weight:700">{_esc(x)}</div>' for x in (items or [""]))
            out.append(f'<div style="display:flex;gap:6px;flex-wrap:wrap">{tiles}</div>')
    out.append("</div>")
    return "".join(out)


_LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+")


def nest_lists(text: str) -> str:
    """CommonMark nests a list under an item when it is indented by the item's content width (two or three spaces).
    Python-Markdown wants four. Re-indent such nested items to four spaces so both readers agree. Fenced code is left alone."""
    out, fence, in_list = [], False, False
    for line in text.split("\n"):
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
        m = None if fence else _LIST_ITEM.match(line)
        if m and in_list and len(m.group(1)) in (2, 3):
            line = "    " + line[len(m.group(1)):]
        if m:
            in_list = True
        elif line.strip() and not line.startswith((" ", "\t")):
            in_list = False
        out.append(line)
    return "\n".join(out)


def md_to_html(text: str):
    text = nest_lists(text)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"],
                           extension_configs={"toc": {"toc_depth": "2-3"}})
    return md.convert(text), md.toc_tokens


def post_process(h: str) -> str:
    """The same transforms as publish.render_body, expressed as Confluence-looking HTML."""
    stash = []

    def code_sub(m):
        if (m.group(1) or "") == "diagram":
            stash.append(diagram_html(html.unescape(m.group(2))))
        elif (m.group(1) or "") in A.KINDS:
            stash.append(A.render(m.group(1), html.unescape(m.group(2))))
        else:
            stash.append(code_macro(m.group(2), m.group(1) or "text"))
        return f"@@CODE{len(stash) - 1}@@"

    h = re.sub(r'<pre><code(?: class="language-([\w+#-]+)")?>(.*?)</code></pre>', code_sub, h, flags=re.S)
    h = re.sub(r"<li>\[ \]\s*", "<li>\u2610 ", h)
    h = re.sub(r"<li>\[[xX]\]\s*", "<li>\u2611 ", h)

    words = "|".join(sorted((w.replace("-", r"\-") for w in INFO_WORDS | WARN_WORDS), key=len, reverse=True))
    boundary = re.compile(r"(?=\s*<p><strong>(?:" + words + r")[:.]?</strong>)", re.I)

    def panel(segment: str) -> str:
        w = re.match(r"\s*<p><strong>([A-Za-z -]+?)[:.]?</strong>", segment)
        word = w.group(1).strip().lower() if w else ""
        name = "info" if word in INFO_WORDS else "warning" if word in WARN_WORDS else None
        if not name:
            return f"<blockquote>{segment}</blockquote>"
        icon = "i" if name == "info" else "!"
        return f'<div class="macro {name}"><span class="micon">{icon}</span><div class="mbody">{segment}</div></div>'

    def quote_sub(m):
        return "\n".join(panel(x) for x in boundary.split(m.group(1)) if x.strip())

    h = re.sub(r"<blockquote>(.*?)</blockquote>", quote_sub, h, flags=re.S)
    h = h.replace("<table>", '<div class="tw"><table class="confluenceTable">').replace("</table>", "</table></div>")
    for i, block in enumerate(stash):
        h = h.replace(f"@@CODE{i}@@", block)
    return h


def rewrite_links(h: str, cur: Page, srcmap: dict, broken: list) -> str:
    def sub(m):
        href = m.group(1)
        if re.match(r"^(https?:|mailto:|#|@@PAGE:)", href):
            return m.group(0)
        path, _, frag = href.partition("#")
        if not path or cur.src is None:
            return m.group(0)
        tp = srcmap.get((cur.src.parent / path).resolve())
        if tp is None:
            broken.append((cur.out, href))
            return 'href="#" class="broken"'
        return f'href="{rel_link(cur, tp.out)}{("#" + frag) if frag else ""}"'

    return re.sub(r'href="([^"]+)"', sub, h)


SKIP_TAGS = {"pre", "code", "a", "h1", "h2", "h3", "h4", "h5", "h6", "th"}


def link_std_ids(h: str, cur: Page, reg_out: str, known: set) -> str:
    """Review build only: link STD IDs to the register. Skips code, links and headings."""
    parts, stack, out = re.split(r"(<[^>]+>)", h), [], []
    link = rel_link(cur, reg_out)
    for part in parts:
        if part.startswith("<") and part.endswith(">"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", part)
            if m and m.group(2).lower() in SKIP_TAGS and not part.endswith("/>"):
                if m.group(1):
                    if stack:
                        stack.pop()
                else:
                    stack.append(m.group(2).lower())
            out.append(part)
        elif stack:
            out.append(part)
        else:
            out.append(STD_RE.sub(lambda s: (f'<a class="std" href="{link}#{s.group(0)}">{s.group(0)}</a>'
                                             if s.group(0) in known else s.group(0)), part))
    return "".join(out)


def plain_text(md_text: str) -> str:
    t = re.sub(r"```.*?```", " ", md_text, flags=re.S)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[#>*_|\-]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# --------------------------------------------------------------------------- reviewer extras
def parse_register(pages: list):
    rows = []
    for pg in pages:
        if pg.kind != "handbook":
            continue
        n = 0
        folder = pg.id[2:].split("/")[0] if "/" in pg.id[2:] else "root"
        for line in pg.md.split("\n"):
            m = STD_ROW_RE.match(line)
            if not m:
                continue
            n += 1
            cells = [c.strip() for c in m.group(3).split("|")]
            # Rule codes are no longer written in pages. Rows get a hidden key from the page and position.
            key = m.group(1) or f"{pg.id[2:-3]}#{n}"
            rows.append({"id": key, "level": m.group(2),
                         "statement": cells[0] if cells else "",
                         "verifier": cells[1] if len(cells) > 1 else "", "page": pg, "n": n,
                         "area": re.sub(r"^\d+-", "", folder)})
    counts = {}
    for r in rows:
        counts[r["id"]] = counts.get(r["id"], 0) + 1
    seen = {}
    for r in rows:
        seen[r["id"]] = seen.get(r["id"], 0) + 1
        r["dup"] = counts[r["id"]] > 1
        r["anchor"] = r["id"] if seen[r["id"]] == 1 else f'{r["id"]}-{seen[r["id"]]}'
    return rows


def _inline_md(s: str) -> str:
    s = _esc(s)
    s = re.sub(r"`([^`]*)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)


def status_lozenge(status: str) -> str:
    s = (status or "").lower()
    if not s:
        return ""
    return f'<span class="status-lozenge {"approved" if s == "approved" else "draft"}">{s.upper()}</span>'


def render_register(rows, cur: Page) -> str:
    by_level = {}
    for r in rows:
        by_level[r["level"] or "n/a"] = by_level.get(r["level"] or "n/a", 0) + 1
    dups = sorted({r["id"] for r in rows if r["dup"]})
    areas = sorted({r["area"] for r in rows})
    o = ['<p>Reviewer view, generated from the standard tables in every handbook page.</p>',
         f'<p><b>{len({r["id"] for r in rows})}</b> unique rules, <b>{len(rows)}</b> rows, <b>{by_level.get("Must", 0)}</b> Must, '
         f'<b>{by_level.get("Should", 0)}</b> Should, <b>{len(dups)}</b> rules defined more than once.</p>']
    if dups:
        o.append('<div class="macro warning"><span class="micon">!</span><div class="mbody"><p><strong>Duplicate IDs:</strong> '
                 + ", ".join(f'<a href="#{d}">{d}</a>' for d in dups[:60]) + "</p></div></div>")
    o.append('<div class="filters"><input id="rf" placeholder="Filter by ID, text or page" />'
             '<select id="rl"><option value="">All levels</option><option>Must</option><option>Should</option><option>May</option></select>'
             '<select id="ra"><option value="">All areas</option>' + "".join(f"<option>{a}</option>" for a in areas) +
             '</select><span id="rc"></span></div>')
    o.append('<div class="tw"><table class="confluenceTable filterable" data-filter="rf" data-level="rl" data-area="ra" data-count="rc">'
             '<thead><tr><th>#</th><th>Level</th><th>Statement</th><th>Verified or enforced by</th><th>Page</th></tr></thead><tbody>')
    for r in rows:
        flag = " <em>(duplicate)</em>" if r["dup"] else ""
        o.append(f'<tr data-level="{_esc(r["level"])}" data-area="{r["area"]}" id="{r["anchor"]}"><td><strong>{r["n"]}</strong>{flag}</td>'
                 f'<td>{_esc(r["level"])}</td><td>{_inline_md(r["statement"])}</td><td>{_inline_md(r["verifier"])}</td>'
                 f'<td><a href="{rel_link(cur, r["page"].out)}">{_esc(r["page"].title)}</a></td></tr>')
    o.append("</tbody></table></div>")
    return "\n".join(o)


def render_status(pages: list, cur: Page, rows) -> str:
    hb = [p for p in pages if p.kind == "handbook" and p.out != "index.html"]
    conv = [p for p in hb if p.meta.get("blueprint") == "intent-v1"]
    std_by = {}
    for r in rows:
        std_by[id(r["page"])] = std_by.get(id(r["page"]), 0) + 1
    o = [f'<p>Reviewer view. <b>{len(conv)}</b> of <b>{len(hb)}</b> handbook pages follow the intent blueprint; '
         f'<b>{sum(1 for p in hb if (p.meta.get("owner") or "TBD") == "TBD")}</b> still have no owner.</p>',
         '<div class="tw"><table class="confluenceTable"><thead><tr><th>Page</th><th>Status</th><th>Owner</th><th>Shape</th>'
         '<th>Standards rows</th><th>Words</th></tr></thead><tbody>']
    for p in hb:
        o.append(f'<tr><td><a href="{rel_link(cur, p.out)}">{_esc(p.title)}</a></td><td>{status_lozenge(p.meta.get("status", ""))}</td>'
                 f'<td>{_esc(p.meta.get("owner") or "TBD")}</td><td>{"intent-v1" if p.meta.get("blueprint") else "legacy"}</td>'
                 f'<td>{std_by.get(id(p), 0)}</td><td>{len(p.md.split())}</td></tr>')
    o.append("</tbody></table></div>")
    return "\n".join(o)


# --------------------------------------------------------------------------- page chrome
def breadcrumbs(pg: Page) -> str:
    chain, p = [], pg.parent
    while p is not None:
        chain.append(p)
        p = p.parent
    chain.reverse()
    return " / ".join(f'<a href="{rel_link(pg, c.out)}">{_esc(SPACE_NAME if c.parent is None and c.kind == "handbook" else c.title)}</a>'
                      for c in chain)


def toc_macro(tokens) -> str:
    def walk(items):
        if not items:
            return ""
        return "<ul>" + "".join(f'<li><a href="#{t["id"]}">{_esc(t["name"])}</a>{walk(t.get("children"))}</li>' for t in items) + "</ul>"
    return f'<div class="toc-macro">{walk(tokens)}</div>' if tokens else ""


def children_macro(pg: Page) -> str:
    items = "".join(f'<li><a href="{rel_link(pg, c.out)}">{_esc(c.title)}</a></li>' for c in pg.children)
    return f'<h2 id="in-this-section">In this section</h2><ul class="children-macro">{items}</ul>'


def tree_html(cur: Page, home: Page) -> str:
    open_ids, p = set(), cur
    while p is not None:
        open_ids.add(p.id)
        p = p.parent

    def item(n: Page) -> str:
        cls = ' class="cur"' if n is cur else ""
        link = f'<a href="{rel_link(cur, n.out)}"{cls}>{_esc(n.title)}</a>'
        if not n.children:
            return f'<li class="lf"><span class="leaf"></span>{link}</li>'
        return (f'<li><details{" open" if n.id in open_ids else ""}><summary><span class="chev"></span>{link}</summary>'
                f'<ul>{"".join(item(c) for c in n.children)}</ul></details></li>')

    return (f'<a class="ovw{" cur" if cur is home else ""}" href="{rel_link(cur, home.out)}"><span class="ovicon"></span>Overview</a>'
            f'<div class="nav-sep"></div><div class="grp">Pages</div><ul>{"".join(item(c) for c in home.children)}</ul>')


def review_tree(cur: Page, extras: dict) -> str:
    def link(p: Page) -> str:
        c = ' class="cur"' if p is cur else ""
        return f'<li class="lf"><span class="leaf"></span><a href="{rel_link(cur, p.out)}"{c}>{_esc(p.title)}</a></li>'
    items = [link(extras["rules"])] if extras.get("rules") else []
    items += [link(c) for c in extras["grp"].children]
    if extras.get("kit"):
        items.append(link(extras["kit"]))
    return '<div class="nav-sep"></div><div class="grp">Reviewer only</div><ul>' + "".join(items) + "</ul>"


THEME: dict = {}


def load_theme(name: str) -> dict:
    f = Path(__file__).resolve().parent / "themes" / f"{name}.json"
    if not f.exists():
        raise SystemExit(f"unknown theme '{name}' (see tools/themes/)")
    return json.loads(f.read_text(encoding="utf-8"))


def theme_css(t: dict) -> str:
    if not t:
        return ""
    return (":root{--navy:%(navy)s;--acc:%(accent)s;--hl:%(highlight)s;--bg:%(soft)s;--hero-a:%(hero_a)s;--hero-b:%(hero_b)s;--btn-r:%(button_radius)s}"
            "body{font-family:%(body_font)s}h1,h2,h3,h4,.appname,.ln-btn,.ln-tab{font-family:%(heading_font)s}"
            ".topnav{background:%(navy)s;border-bottom:3px solid %(highlight)s}.appname img{height:24px;margin-right:12px;vertical-align:middle;background:#fff;padding:5px 10px;border-radius:6px;box-sizing:content-box}") % t


def font_link() -> str:
    u = THEME.get("font_url") if THEME else ""
    return f'<link rel="stylesheet" href="{u}">' if u else ""


def logo_html(root: str) -> str:
    lp = THEME.get("logo_path") if THEME else ""
    return f'<img src="{root}assets/logo{Path(lp).suffix}" alt="">' if lp else ""


def page_shell(pg: Page, body: str, tree: str, review: bool, labels_footer: str = "", hero: str = "",
               rail: str = "", pager: str = "", wide: bool = False, stop: int = 0, topbar: str = "") -> str:
    root = pg.root_prefix()
    stop_html = ""
    if 0 < stop <= len(RM.STOPS):
        st = RM.STOPS[stop - 1]
        stop_html = (f'<a class="stopchip" style="--c:{st[5]}" href="{root}index.html#roadmap" title="Back to the roadmap">'
                     f'<i>{st[0]}</i>Roadmap stop {st[0]}: {_esc(st[1])}</a>')
    body_cls = "home learn" if pg.kind == "learn" else ("home" if pg.parent is None and pg.kind == "handbook" else "")
    crumbs = breadcrumbs(pg)
    crumb_html = stop_html + (f'<div class="breadcrumbs">{crumbs}</div>' if crumbs else "")
    head = hero if hero != "" else (f'<h1 class="title">{_esc(pg.title)}</h1>' if pg.kind != "handbook" or pg.parent else "")
    review_chip = '<span class="review-chip">Reviewer build</span>' if review else ""
    brand_line = " &middot; ".join(_esc(x) for x in (CD.BRAND.get("byline"), CD.BRAND.get("tagline"), CD.BRAND.get("disclaimer")) if x)
    footer = (f'<section class="page-footer">{labels_footer}<p class="brandline">{brand_line}</p>'
              '<div class="reactions"><button type="button" class="like">Like</button><span>Be the first to like this</span></div>'
              '<div class="comment-box"><span class="avatar">&nbsp;</span><span>Write a comment&hellip;</span></div></section>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(SPACE_NAME) if pg.parent is None and pg.kind == 'handbook' else _esc(pg.title) + ' - ' + _esc(SPACE_NAME)}</title>
{font_link()}<link rel="stylesheet" href="{root}assets/site.css"></head>
<body data-root="{root}"{f' data-stop="{stop}"' if stop else ''}{f' class="{body_cls}"' if body_cls else ''}>
<header class="topnav"><button id="navtoggle" aria-label="Toggle sidebar">&#9776;</button>
<a class="appname" href="{root}index.html">{logo_html(root)}{_esc(SPACE_NAME)}</a>
{topbar or '<nav class="toplinks"><span>Recent</span><span>Spaces</span></nav><span class="create">Create</span>'}
<div class="searchbox"><input id="q" type="search" placeholder="Search" autocomplete="off"><span class="kh">Ctrl K</span><div id="results"></div></div>
{review_chip}<span class="iconbtn" title="Help">?</span><span class="me">&nbsp;</span></header>
<div class="shell"><nav id="tree" aria-label="Space navigation">
<div class="spacehead"><span class="spaceicon">{_esc(SPACE_NAME[:1])}</span><div><b>{_esc(SPACE_NAME)}</b></div></div>{tree}</nav>
<main><div class="content{' wide' if wide else ''}">{crumb_html}{head}
<div class="cols{' has-rail' if rail else ''}"><article class="wiki">{body}</article>{rail}</div>{pager}{footer}</div></main></div>
<script src="{root}assets/index.js"></script><script src="{root}assets/site.js"></script></body></html>
"""


CSS = r"""
:root{--n900:#172b4d;--n500:#5e6c84;--n300:#7a869a;--n40:#dfe1e6;--n20:#f4f5f7;--sel:#e9f2ff}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:14px/1.714 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Noto Sans",Ubuntu,"Droid Sans","Helvetica Neue",sans-serif;color:var(--n900);background:#fff}
a{color:#0c66e4;text-decoration:none}a:hover{text-decoration:underline}
code{font:12px/1.5 "SFMono-Medium","SF Mono","Segoe UI Mono","Roboto Mono",Menlo,Consolas,monospace;background:rgba(9,30,66,.08);padding:2px 4px;border-radius:3px}
.topnav{position:sticky;top:0;z-index:30;height:56px;background:#fff;border-bottom:1px solid var(--n40);display:flex;align-items:center;gap:18px;padding:0 16px}
.appname{font-weight:700;font-size:18px;color:#0c66e4;letter-spacing:-.2px}
.toplinks{display:flex;gap:6px}.toplinks span{padding:6px 10px;border-radius:3px;color:#42526e;font-weight:500;cursor:default}.toplinks span:hover{background:var(--n20)}
.toplinks span::after{content:" \25BE";font-size:10px;color:var(--n300)}
.create{background:#0c66e4;color:#fff;padding:6px 14px;border-radius:3px;font-weight:500;cursor:default}
.searchbox{margin-left:auto;position:relative;width:380px;max-width:36vw}
.searchbox input{width:100%;height:36px;padding:0 12px 0 34px;border:2px solid var(--n40);border-radius:4px;background:#fafbfc url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 16 16'><circle cx='7' cy='7' r='5' fill='none' stroke='%237a869a' stroke-width='2'/><path d='M11 11l4 4' stroke='%237a869a' stroke-width='2'/></svg>") 10px 50% no-repeat;font-size:14px}
.searchbox input:focus{outline:0;border-color:#4c9aff;background-color:#fff}
#results{display:none;position:absolute;left:0;top:42px;width:560px;max-width:92vw;max-height:70vh;overflow:auto;background:#fff;border-radius:3px;box-shadow:0 4px 8px -2px rgba(9,30,66,.25),0 0 1px rgba(9,30,66,.31)}
#results a{display:block;padding:8px 14px;color:var(--n900)}#results a:hover{background:var(--n20);text-decoration:none}
#results b{display:block;color:#0c66e4;font-weight:500}#results small{color:var(--n500)}#results mark{background:#fff0b3}
.iconbtn{width:32px;height:32px;display:grid;place-items:center;border-radius:50%;color:#42526e;cursor:default}.iconbtn:hover{background:var(--n20)}
.me{width:28px;height:28px;border-radius:50%;background:#6554c0;display:inline-block}
.review-chip{background:#ffbdad;color:#bf2600;font-size:11px;font-weight:700;padding:2px 8px;border-radius:3px}
#navtoggle{display:none;background:none;border:0;font-size:20px;cursor:pointer;color:#42526e}
.shell{display:flex;align-items:flex-start}
#tree{width:280px;flex:none;position:sticky;top:56px;height:calc(100vh - 56px);overflow:auto;background:#fff;border-right:1px solid var(--n40);padding:16px 8px 40px;font-size:14px}
.spacehead{display:flex;gap:10px;align-items:center;padding:0 8px 14px}.spaceicon{width:32px;height:32px;border-radius:4px;background:#0c66e4;color:#fff;display:grid;place-items:center;font-weight:700}
.spacehead b{display:block;line-height:1.2}.spacehead small{color:var(--n500)}
#tree a.ovw{display:flex;align-items:center;gap:8px;padding:6px 8px;border-radius:3px;color:#42526e;font-weight:500}
#tree a.ovw:hover{background:var(--n20);text-decoration:none}#tree a.ovw.cur{background:var(--sel);color:#0c66e4;font-weight:600}
.ovicon{width:16px;height:16px;border-radius:3px;border:2px solid currentColor;display:inline-block;opacity:.7}
.nav-sep{height:1px;background:var(--n40);margin:10px 8px}.grp{font-size:11px;font-weight:700;text-transform:uppercase;color:var(--n500);padding:6px 8px;letter-spacing:.04em}
#tree ul{list-style:none;margin:0;padding-left:14px}#tree>ul{padding-left:0}#tree li{margin:1px 0}
#tree li>a,#tree summary a{display:block;padding:5px 8px;border-radius:3px;color:#42526e}
#tree li>a:hover,#tree summary:hover{background:var(--n20);text-decoration:none}
#tree a.cur{background:var(--sel);color:#0c66e4;font-weight:600}
#tree summary{display:flex;align-items:center;cursor:pointer;list-style:none;border-radius:3px}#tree summary::-webkit-details-marker{display:none}
#tree summary a{flex:1;padding-left:0}.chev{width:20px;flex:none;text-align:center;color:var(--n300)}
.chev::before{content:"\203A";display:inline-block;font-size:18px;line-height:1;transition:transform .12s}
details[open]>summary .chev::before{transform:rotate(90deg)}.leaf{display:inline-block;width:20px;flex:none}
#tree li.lf{display:flex;align-items:center}#tree li.lf>a{flex:1}
main{flex:1;min-width:0;padding:32px 40px 100px}
.content{max-width:820px;margin:0 auto}
.breadcrumbs{font-size:12px;color:var(--n500);margin-bottom:12px}.breadcrumbs a{color:var(--n500)}
h1.title{font-size:32px;line-height:1.25;font-weight:500;letter-spacing:-.01em;margin:0 0 10px}
.byline{display:flex;align-items:center;gap:8px;color:var(--n500);font-size:12px;margin-bottom:22px}
.avatar{width:24px;height:24px;border-radius:50%;background:#6554c0;color:#fff;display:inline-grid;place-items:center;font-size:11px;font-weight:600}.dot{color:var(--n300)}
.wiki h1{font-size:28px;font-weight:500;margin:36px 0 8px}
.wiki h2{font-size:24px;line-height:1.25;font-weight:500;margin:32px 0 8px;letter-spacing:-.005em}
.wiki h3{font-size:20px;line-height:1.3;font-weight:500;margin:26px 0 6px}.wiki h4{font-size:16px;font-weight:600;margin:20px 0 4px}
.wiki p{margin:10px 0}.wiki ul,.wiki ol{padding-left:28px;margin:8px 0}.wiki li{margin:3px 0}.wiki li>p{margin:3px 0}
.wiki hr{border:0;border-top:2px solid var(--n40);margin:24px 0}
.status-lozenge{display:inline-block;font-size:11px;font-weight:700;line-height:1;text-transform:uppercase;padding:3px 5px;border-radius:3px;vertical-align:middle;letter-spacing:.02em}
.status-lozenge.draft{background:#fff0b3;color:#172b4d}.status-lozenge.approved{background:#abf5d1;color:#064}
.toc-macro{margin:12px 0 18px}.toc-macro ul{list-style:none;padding-left:20px;margin:2px 0}.toc-macro>ul{padding-left:0}.toc-macro li{margin:1px 0}
.tw{overflow-x:auto;margin:14px 0}
table.confluenceTable{border-collapse:collapse;width:100%;font-size:14px}
table.confluenceTable th,table.confluenceTable td{border:1px solid #c1c7d0;padding:7px 10px;vertical-align:top;text-align:left;min-width:80px}
table.confluenceTable th{background:#f4f5f7;font-weight:600}
table.confluenceTable tr:target td{background:#fff0b3}
.macro{display:flex;gap:10px;border-radius:3px;padding:12px 14px;margin:14px 0}.macro .mbody{flex:1;min-width:0}.macro .mbody p{margin:4px 0}
.micon{flex:none;width:20px;height:20px;border-radius:50%;color:#fff;font:700 12px/20px sans-serif;text-align:center;margin-top:2px}
.macro.info{background:#deebff}.macro.info .micon{background:#0c66e4}
.macro.warning{background:#ffebe6}.macro.warning .micon{background:#de350b}
.code-macro{display:flex;border:1px solid var(--n40);border-radius:3px;background:#f4f5f7;margin:14px 0;position:relative;overflow:hidden}
.code-macro .gutter{white-space:pre;text-align:right;padding:10px;color:var(--n300);background:#ebecf0;font:12px/1.5 Menlo,Consolas,monospace;user-select:none}
.code-macro pre{margin:0;padding:10px 14px;overflow:auto;flex:1;font:12px/1.5 "SFMono-Medium","SF Mono",Menlo,Consolas,monospace}.code-macro pre code{background:none;padding:0;font:inherit}
.copy{position:absolute;top:6px;right:8px;font-size:11px;border:1px solid var(--n40);background:#fff;border-radius:3px;cursor:pointer;padding:2px 8px;opacity:0;transition:opacity .12s}.code-macro:hover .copy{opacity:1}
.wiki blockquote{border-left:4px solid var(--n40);margin:12px 0;padding:2px 16px;color:var(--n500)}
.children-macro{padding-left:24px}.children-macro li{margin:4px 0}
a.broken{color:#bf2600}a.std{white-space:nowrap}
.page-footer{margin-top:56px;padding-top:16px;border-top:1px solid var(--n40)}
.labels{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:16px;color:var(--n500);font-size:12px}
.labels .label{background:var(--n20);border-radius:3px;padding:2px 8px;color:#42526e}
.reactions{display:flex;gap:10px;align-items:center;color:var(--n500);font-size:12px;margin-bottom:14px}
.like{border:0;background:none;color:#42526e;font-weight:500;cursor:pointer;padding:4px 8px;border-radius:3px}.like:hover{background:var(--n20)}
.comment-box{display:flex;gap:10px;align-items:center;border:2px solid var(--n40);border-radius:4px;padding:8px 10px;color:var(--n300)}
.filters{display:flex;gap:8px;align-items:center;margin:10px 0;flex-wrap:wrap}.filters input,.filters select{padding:6px 8px;border:1px solid #c1c7d0;border-radius:3px;font-size:13px}.filters input{min-width:260px}
@media(max-width:1000px){.toplinks,.create{display:none}}
@media(max-width:860px){#navtoggle{display:block}#tree{position:fixed;left:0;top:56px;z-index:25;transform:translateX(-100%);transition:.2s;box-shadow:2px 0 8px rgba(9,30,66,.2)}body.navopen #tree{transform:none}main{padding:20px 16px}}
@media print{.topnav,#tree,.page-footer,.copy{display:none}main{padding:0}.content{max-width:none}}
"""

JS = r"""
(function(){
var S=window.SITE,IDX=window.INDEX,root=document.body.dataset.root,byId={};
S.nodes.forEach(function(n){byId[n.id]=n});
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var tree=document.getElementById('tree'),c=tree.querySelector('a.cur');if(c)tree.scrollTop=Math.max(0,c.offsetTop-140);
document.getElementById('navtoggle').onclick=function(){document.body.classList.toggle('navopen')};
var q=document.getElementById('q'),res=document.getElementById('results');
function search(t){var terms=t.toLowerCase().split(/\s+/).filter(Boolean),out=[];
 IDX.forEach(function(d){var tl=d.title.toLowerCase(),tx=d.text.toLowerCase(),s=0,ok=true;
  terms.forEach(function(w){var a=tl.indexOf(w)>=0,b=tx.indexOf(w);if(!a&&b<0)ok=false;if(a)s+=10;if(b>=0)s+=1+Math.min(5,(tx.split(w).length-1)/5)});
  if(ok)out.push([s,d])});out.sort(function(a,b){return b[0]-a[0]});return out.slice(0,15).map(function(x){return x[1]})}
function snip(d,t){var w=t.toLowerCase().split(/\s+/)[0],i=d.text.toLowerCase().indexOf(w);if(i<0)return esc(d.text.slice(0,120));
 var s=d.text.slice(Math.max(0,i-50),i+110);return esc(s).replace(new RegExp('('+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','ig'),'<mark>$1</mark>')}
q.oninput=function(){var t=q.value.trim();if(t.length<2){res.style.display='none';return}
 var r=search(t);res.innerHTML=r.length?r.map(function(d){return'<a href="'+root+byId[d.id].path+'"><b>'+esc(d.title)+'</b><small>'+snip(d,t)+'</small></a>'}).join(''):'<a><small>No results found</small></a>';res.style.display='block'};
document.addEventListener('click',function(e){if(!e.target.closest('.searchbox'))res.style.display='none'});
document.addEventListener('keydown',function(e){if(e.key==='/'&&document.activeElement.tagName!=='INPUT'){e.preventDefault();q.focus()}if(e.key==='Escape'){res.style.display='none';q.blur()}});
document.querySelectorAll('.code-macro .copy').forEach(function(b){b.onclick=function(){var t=b.parentNode.querySelector('pre').innerText;navigator.clipboard&&navigator.clipboard.writeText(t).then(function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1200)})}});
var t=document.querySelector('table.filterable');
if(t){var f=document.getElementById(t.dataset.filter),l=document.getElementById(t.dataset.level),a=document.getElementById(t.dataset.area),cnt=document.getElementById(t.dataset.count);
 function run(){var v=f.value.toLowerCase(),n=0;t.querySelectorAll('tbody tr').forEach(function(r){var ok=(!l.value||r.dataset.level===l.value)&&(!a.value||r.dataset.area===a.value)&&(!v||r.innerText.toLowerCase().indexOf(v)>=0);r.style.display=ok?'':'none';if(ok)n++});cnt.textContent=n+' rows'}
 f.oninput=l.onchange=a.onchange=run;run()}
})();
"""


# --------------------------------------------------------------------------- build
def build(out_dir: Path, review: bool = False) -> dict:
    pages: list = []
    home = collect_handbook(pages)
    rows = parse_register(pages)
    extras: dict = {}
    if review:
        grp = Page(id="g:", title="Generated views", kind="group", out=f"{REVIEW_DIR}/generated/index.html", is_index=True)
        reg = Page(id="g:standards", title="Standards Register", kind="generated",
                   out=f"{REVIEW_DIR}/generated/standards.html", parent=grp)
        sta = Page(id="g:status", title="Conversion Status", kind="generated",
                   out=f"{REVIEW_DIR}/generated/status.html", parent=grp)
        grp.children = [reg, sta]
        extras = {"kit": collect_kit(pages), "rules": collect_rules(pages), "grp": grp, "reg": reg}
        pages += [grp, reg, sta]
        reg.html_body = render_register(rows, reg)
        sta.html_body = render_status(pages, sta, rows)
        grp.html_body = "<p>Reviewer-only views, generated from the pages.</p>"

    srcmap = {}
    for p in pages:
        if p.src is not None:
            srcmap[p.src.resolve()] = p
            if p.is_index and p.kind == "handbook":
                srcmap[p.src.resolve().parent] = p
    known = {r["id"] for r in rows}
    broken: list = []

    D.compute_facts(pages, rows, ROOT / "pages")
    nav = N.Nav(pages, home, rel_link, Page)
    by_rel_all = {p.id[2:]: p for p in pages if p.kind == "handbook"}
    n_content = sum(1 for p in pages if p.kind == "handbook" and not p.is_index)
    n_rules = len({r["id"] for r in rows})
    learn_rest = ("", "")
    index, nodes = [], []
    for p in pages:
        toc_tokens = []
        hero, rail, pager, wide, labels_footer = "", "", "", False, ""
        if p.src is not None and p.md:
            md_text = p.md
            tenet_html = rest_html = ""
            if p.kind == "handbook" and p.parent is None:               # home: tiles replace the organising tables
                parts = ("\n" + md_text).split("\n## ")
                keep = [x for x in parts[1:] if x.split("\n", 1)[0].strip() not in ("How the handbook is organized", "Reading paths")]
                m = re.search(r"^>\s*\*\*Tenet:\*\*\s*(.+)$", parts[0], re.M)
                if m:
                    tenet_html = md_to_html("**Tenet:** " + m.group(1))[0]
                md_text = ("## " + "\n## ".join(keep)) if keep else ""
            body, toc_tokens = md_to_html(md_text) if md_text.strip() else ("", [])
            body = A.resolve_links(rewrite_links(post_process(body), p, srcmap, broken), p, nav.by_rel, rel_link)
            if p.kind == "handbook":
                body = D.decorate_tables(body)
            if review and p.kind == "handbook":
                body = link_std_ids(body, p, extras["reg"].out, known)
        else:
            body = p.html_body
        if p.kind == "handbook":
            sec_title = (p.parent.title if p.parent and p.parent.parent else
                         (p.title if p.parent else SPACE_NAME))
            if p.parent is None:
                learn_rest = (tenet_html, body)
                body = RM.render_home(p, home, by_rel_all, rel_link, {"pages": n_content, "rules": n_rules}, nav.fit(p) + nav.picker(p))
                wide = True
            elif p.is_index:
                body = D.render_section(p, rel_link, body)
                hero = D.render_hero(p, p.title, status_lozenge(p.meta.get("status", "")))
                wide = True
            else:
                hero = D.render_hero(p, sec_title if p.parent.parent else SPACE_NAME, status_lozenge(p.meta.get("status", "")))
                if p.meta.get("toc", True):
                    rail = D.render_rail(toc_tokens)
                pager = D.render_pager(p, rel_link)
                body = D.rules_short(p) + body
                wide = bool(rail)
            labels = [P.GLOBAL_LABEL] + [l for l in p.meta.get("labels", []) if l and l != P.GLOBAL_LABEL]
            labels_footer = ('<div class="labels"><span>Labels</span>'
                             + "".join(f'<span class="label">{_esc(l)}</span>' for l in labels) + "</div>")
        elif p.kind == "group" and p.children:
            body += children_macro(p)
        if p.kind == "generated" and p.meta.get("wide"):
            wide = True
        if p.kind == "handbook" and p.parent is not None:
            body = nav.ribbon(p) + nav.prepare_body(p, body) + nav.whatnext(p)
        tree = nav.menu(p) + (review_tree(p, extras) if review else "")
        out_file = out_dir / p.out
        out_file.parent.mkdir(parents=True, exist_ok=True)
        stop = RM.stop_of(D.facts(p)["section"]) if p.kind == "handbook" and p.parent is not None else 0
        out_file.write_text(page_shell(p, body, tree, review, labels_footer, hero, rail, pager, wide, stop, nav.topbar(p, p.root_prefix())), encoding="utf-8")
        text = plain_text(p.md) if p.md else plain_text(re.sub(r"<[^>]+>", " ", p.html_body))
        index.append({"id": p.id, "title": p.title, "text": text[:8000]})
        nodes.append({"id": p.id, "title": p.title, "path": p.out})

    # Learning hub: the explainers, role paths, pillars and quiz, kept off the light home page
    learn = Page(id="g:learn", title="Learning hub", kind="learn", out="learn/index.html")
    def from_root(h: str) -> str:
        """HTML written for the site root, reused one folder down: prefix its relative links with ../"""
        return re.sub(r'(href|src)="(?!https?:|mailto:|#|\.\./|/|data:)([^"]+)"', r'\1="../\2"', h)

    lbody = L.render_landing(home, pages, rows, lambda _frm, to: rel_link(learn, to), from_root(learn_rest[0]), from_root(learn_rest[1]), SPACE_NAME, learn=True)
    lfile = out_dir / learn.out
    lfile.parent.mkdir(parents=True, exist_ok=True)
    lfile.write_text(page_shell(learn, lbody, nav.menu(learn), review, "", " ", "", "", True, 0, nav.topbar(learn, learn.root_prefix())), encoding="utf-8")
    index.append({"id": learn.id, "title": learn.title, "text": "learning hub role paths how work flows pillars quiz anatomy of a standard"})
    nodes.append({"id": learn.id, "title": learn.title, "path": learn.out})

    assets = out_dir / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (assets / "site.css").write_text(D.CSS + L.CSS + JR.CSS + RM.CSS + N.CSS + A.CSS + theme_css(THEME), encoding="utf-8")
    (assets / "site.js").write_text(JS + D.JS + L.JS + JR.JS + RM.JS + N.JS + A.JS, encoding="utf-8")
    (assets / "index.js").write_text("window.SITE=" + json.dumps({"nodes": nodes}, ensure_ascii=False) + ";\n"
                                     "window.INDEX=" + json.dumps(index, ensure_ascii=False) + ";\n"
                                     + RM.roadmap_json({r: pg.out for r, pg in by_rel_all.items()}), encoding="utf-8")
    lp = THEME.get("logo_path") if THEME else ""
    if lp and (ROOT / lp).exists():
        import shutil
        shutil.copy(ROOT / lp, assets / f"logo{Path(lp).suffix}")
    return {"pages": len(pages), "std_rows": len(rows), "std_unique": len(known), "broken": broken,
            "converted": sum(1 for p in pages if p.meta.get("blueprint") == "intent-v1")}


def main(argv=None) -> int:
    global SPACE_NAME
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--review", action="store_true", help="add reviewer-only extras (writes to site-review/ unless --out is given)")
    ap.add_argument("--out", help="output directory")
    ap.add_argument("--theme", default="neutral", help="tools/themes/<name>.json (default: neutral)")
    ap.add_argument("--name", help="label for the space in this preview (default: %s)" % SPACE_NAME)
    args = ap.parse_args(argv)
    if args.name:
        SPACE_NAME = args.name
    global THEME
    THEME = load_theme(args.theme)
    out = Path(args.out).resolve() if args.out else (ROOT / ("site-review" if args.review else "site"))
    stats = build(out, review=args.review)
    print(f"Built {stats['pages']} pages -> {out / 'index.html'}")
    if stats["broken"]:
        print(f"  {len(stats['broken'])} link(s) point outside this site:")
        for where, href in stats["broken"][:20]:
            print(f"    {where}: {href}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
