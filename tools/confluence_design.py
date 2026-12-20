"""Enterprise visual layer for Confluence storage format.

Pure functions: strings in, strings out. Nothing here talks to Confluence or reads the repo.
It uses only features Confluence storage supports natively (layout sections, panel/info/note/tip/warning,
status lozenges, expand, toc, code theme, table cell colours), so it works in any Cloud space with no apps.

publish.py calls: style_code(), style_callout(), style_tables(), assemble().
Pass design=False to publish.py (--plain) to get the plain rendering back.
"""
from __future__ import annotations

import html
import json
import re
import urllib.parse
from pathlib import Path

try:
    BRAND = json.loads((Path(__file__).resolve().parent / "brand.json").read_text(encoding="utf-8"))
except (OSError, ValueError):  # pragma: no cover
    BRAND = {}

NAVY = "#172B4D"
INK = "#172B4D"
MUTED = "#6B778C"
LINE = "#DFE1E6"
SOFT = "#F4F5F7"
WHITE = "#FFFFFF"

# top-level folder -> (label, accent colour)
SECTIONS = {
    "01-engineering-practices": ("Engineering practices", "#0052CC"),
    "02-system-design": ("System design", "#00758F"),
    "03-scaling-and-reliability": ("Scaling and reliability", "#00875A"),
    "04-aws-cloud-enforcement": ("AWS cloud enforcement", "#C25100"),
    "05-reference-architectures": ("Reference architectures", "#6554C0"),
    "06-architecture-governance": ("Architecture governance", "#172B4D"),
    "07-ai-engineering": ("AI engineering", "#AE2A6A"),
    "08-operating-rhythm-and-metrics": ("Operating rhythm and metrics", "#42526E"),
    "09-templates": ("Templates", "#5E6C84"),
    "00-delivery-workflow": ("Delivery workflow", "#0C66E4"),
    "11-azure-to-aws-migration": ("Azure to AWS migration", "#B65C02"),
    "10-azure-cloud-enforcement": ("Azure cloud enforcement", "#0078D4"),
    "root": ("Engineering standards", "#0747A6"),
}

LEVEL_COLOUR = {"must": "Red", "should": "Yellow", "may": "Grey"}
EXPAND_HEADINGS = {
    "review questions a bar raiser will ask": "Show the questions",
    "anti-patterns": "Show anti-patterns",
    "worked example": "Show the worked example",
}
CALLOUTS = {  # keyword -> (macro, title)
    "tenet": ("info", "Tenet"), "principle": ("info", "Principle"), "note": ("note", "Note"),
    "tip": ("tip", "Tip"), "warning": ("warning", "Warning"), "caution": ("warning", "Caution"),
    "anti-pattern": ("warning", "Anti-pattern"), "antipattern": ("warning", "Anti-pattern"),
    "risk": ("warning", "Risk"),
}
STD_ROW = re.compile(r"^\|\s*(STD-[A-Z]+-\d+\s*\|\s*)?(Must|Should|May)\s*\|", re.M)


# --------------------------------------------------------------------------- primitives
def esc(s: str) -> str:
    return html.escape(s, quote=True)


def cdata(s: str) -> str:
    return "<![CDATA[" + s.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def param(name: str, value: str) -> str:
    return f'<ac:parameter ac:name="{name}">{esc(value)}</ac:parameter>'


def macro(name: str, params: dict | None = None, body: str | None = None) -> str:
    p = "".join(param(k, v) for k, v in (params or {}).items())
    b = f"<ac:rich-text-body>{body}</ac:rich-text-body>" if body is not None else ""
    return f'<ac:structured-macro ac:name="{name}">{p}{b}</ac:structured-macro>'


def status(title: str, colour: str, subtle: bool = False) -> str:
    params = {"colour": colour, "title": title}
    if subtle:
        params["subtle"] = "true"
    return macro("status", params)


def panel(title: str, body: str, accent: str = LINE, title_bg: str = SOFT, title_fg: str = INK,
          bg: str = WHITE, border: str = LINE) -> str:
    return macro("panel", {"title": title, "borderStyle": "solid", "borderColor": border or accent,
                           "borderWidth": "1", "bgColor": bg, "titleBGColor": title_bg,
                           "titleColor": title_fg}, body)


def page_link(title: str, text: str | None = None) -> str:
    return (f'<ac:link><ri:page ri:content-title="{esc(title)}" />'
            f"<ac:plain-text-link-body>{cdata(text or title)}</ac:plain-text-link-body></ac:link>")


def muted(text: str) -> str:
    return f'<span style="color: rgb(107,119,140);">{esc(text)}</span>'


# --------------------------------------------------------------------------- layout
def layout(sections: list) -> str:
    """sections: list of (type, [cell_html, ...]). type: single, two_equal, three_equal, ..."""
    out = ["<ac:layout>"]
    for kind, cells in sections:
        out.append(f'<ac:layout-section ac:type="{kind}">')
        for c in cells:
            out.append(f"<ac:layout-cell>{c or '<p />'}</ac:layout-cell>")
        out.append("</ac:layout-section>")
    out.append("</ac:layout>")
    return "".join(out)


# --------------------------------------------------------------------------- facts
def section_of(rel: str) -> str:
    first = rel.split("/")[0]
    return first if "/" in rel and first in SECTIONS else "root"


def theme_of(node):
    return SECTIONS[section_of(node.rel)]


def standards_counts(md: str):
    rows = STD_ROW.findall(md)
    must = sum(1 for _, lv in rows if lv == "Must")
    should = sum(1 for _, lv in rows if lv == "Should")
    return len(rows), must, should


def read_minutes(md: str) -> int:
    return max(1, round(len(re.findall(r"\w+", md)) / 200))


def lead_text(md: str, limit: int = 170) -> str:
    """First plain sentence of the first real paragraph of a Markdown body."""
    for block in re.split(r"\n\s*\n", md.strip()):
        b = block.strip()
        if not b or b[0] in "#>|-`*" or b.startswith(("```", "~~~", "1.", "!")):
            continue
        t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", b)
        t = re.sub(r"[`*_]", "", t)
        t = re.sub(r"\s+", " ", t).strip()
        m = re.match(r"(.+?[.!?])(\s|$)", t)
        s = m.group(1) if m else t
        if m and len(s) < 45:
            m2 = re.match(r"(.+?[.!?])(\s|$)", t[len(s):].strip())
            if m2:
                s = s + " " + m2.group(1)
        if len(s) > limit:
            s = s[:limit].rsplit(" ", 1)[0] + "..."
        return s
    return ""


def descendants(node) -> list:
    out = []
    for c in node.children:
        out.append(c)
        out.extend(descendants(c))
    return out


# --------------------------------------------------------------------------- diagrams
STAGE_COLOURS = ["#0052CC", "#00758F", "#00875A", "#C25100", "#6554C0", "#AE2A6A"]


def _cell(text, bg, fg, span=1, bold=True, align="center", small=""):
    attrs = f' colspan="{span}"' if span > 1 else ""
    inner = esc(text)
    if bold:
        inner = f"<strong>{inner}</strong>"
    if small:
        inner += f'<br /><span style="color: {fg};">{esc(small)}</span>'
    return (f'<td{attrs} data-highlight-colour="{bg}" style="text-align: {align};">'
            f'<span style="color: {fg};">{inner}</span></td>')


def parse_diagram(spec: str):
    rows = []
    for line in spec.strip().splitlines():
        if not line.strip() or ":" not in line:
            continue
        kind, rest = line.split(":", 1)
        kind = kind.strip().lower()
        if kind not in ("stages", "caption", "band", "cols", "title"):
            raise ValueError(f"unknown diagram row kind: {kind!r}")
        items = [x.strip() for x in rest.split("|") if x.strip()]
        rows.append((kind, items))
    return rows


def render_diagram(spec: str) -> str:
    """Native Confluence infographic: coloured stage tiles with arrows, captions, bands, grey rows.

    Grammar, one row per line:  stages: A ~ detail | B ~ detail   caption: a | b   band: text   cols: a | b | c   title: text
    Arrows are drawn inside each tile (no spacer columns) so tiles stay wide enough for long words.
    """
    rows = parse_diagram(spec)
    width = max([len(i) for k, i in rows if k in ("stages", "caption", "cols")] or [1])
    width = max(width, 1)
    out = []
    for kind, items in rows:
        if kind == "title":
            out.append(f'<tr><td colspan="{width}"><strong>{esc(items[0] if items else "")}</strong></td></tr>')
        elif kind in ("stages", "caption"):
            cells = []
            for i, item in enumerate(items):
                title, _, detail = item.partition("~")
                last = i == len(items) - 1
                if kind == "stages":
                    label = title.strip() + ("" if last else "  \u2192")
                    cells.append(_cell(label, STAGE_COLOURS[i % len(STAGE_COLOURS)], "rgb(255,255,255)",
                                       small=detail.strip()))
                else:
                    cells.append(_cell(title.strip(), "#FFFFFF", "rgb(107,119,140)", bold=False))
            if len(items) < width:
                cells.append(f'<td colspan="{width - len(items)}"></td>')
            out.append("<tr>" + "".join(cells) + "</tr>")
        else:  # band / cols: spread across the full width
            m = max(1, len(items))
            base, extra = divmod(width, m)
            cells = []
            for i, item in enumerate(items or [""]):
                span = max(1, base + (1 if i < extra else 0))
                if kind == "band":
                    cells.append(_cell(item, NAVY, "rgb(255,255,255)", span=span))
                else:
                    cells.append(_cell(item, SOFT, "rgb(23,43,77)", span=span))
            out.append("<tr>" + "".join(cells) + "</tr>")
    return '<table data-layout="full-width"><tbody>' + "".join(out) + "</tbody></table>"


# --------------------------------------------------------------------------- content styling
def style_code(lang: str, code: str) -> str:
    lines = code.count("\n") + 1
    params = {"language": lang, "theme": "Midnight" if lang != "none" else "Confluence"}
    if lang != "none" and lines > 8:
        params["linenumbers"] = "true"
    if lines > 40:
        params["collapse"] = "true"
        params["title"] = f"{lang if lang != 'none' else 'text'} ({lines} lines)"
    p = "".join(param(k, v) for k, v in params.items())
    return (f'<ac:structured-macro ac:name="code">{p}<ac:plain-text-body>{cdata(code)}'
            "</ac:plain-text-body></ac:structured-macro>")


def style_callout(word: str, segment: str):
    """Return a titled info/note/tip/warning macro for a keyword, or None if the word is not a callout."""
    spec = CALLOUTS.get(word.strip().lower())
    if not spec:
        return None
    name, title = spec
    inner = re.sub(r"^\s*<p><strong>[A-Za-z -]+?[:.]?</strong>\s*", "<p>", segment, count=1)
    return macro(name, {"title": title}, inner)


def style_tables(rendered: str) -> str:
    def table_sub(m):
        t = m.group(0)
        standards = bool(re.search(r"<th(?:\s[^>]*)?>\s*Level\s*</th>", t)) and bool(
            re.search(r"<th(?:\s[^>]*)?>\s*ID\s*</th>", t))
        bg = NAVY if standards else "#DEEBFF"
        fg = "rgb(255,255,255)" if standards else "rgb(23,43,77)"
        t = re.sub(r"<th(\s[^>]*)?>(.*?)</th>",
                   lambda h: f'<th{h.group(1) or ""} data-highlight-colour="{bg}">'
                             f'<span style="color: {fg};"><strong>{h.group(2)}</strong></span></th>',
                   t, flags=re.S)
        t = re.sub(r"<td>\s*(Must|Should|May)\s*</td>",
                   lambda c: "<td>" + status(c.group(1).upper(), LEVEL_COLOUR[c.group(1).lower()]) + "</td>", t)
        t = re.sub(r"<td>\s*(STD-[A-Z]+-\d+)\s*</td>", r"<td><strong>\1</strong></td>", t)
        return t

    return re.sub(r"<table>.*?</table>", table_sub, rendered, flags=re.S)


def split_sections(rendered: str):
    """Split rendered HTML into (heading_text, h2_html, body_html) groups; the first group has no heading."""
    parts = re.split(r"(?=<h2>)", rendered)
    out = []
    for p in parts:
        m = re.match(r"<h2>(.*?)</h2>", p, re.S)
        if m:
            out.append((re.sub(r"<[^>]+>", "", m.group(1)).strip(), m.group(0), p[m.end():]))
        else:
            out.append(("", "", p))
    return out


def collapse_sections(groups):
    out = []
    for heading, h2, body in groups:
        key = heading.lower()
        if key in EXPAND_HEADINGS and body.strip():
            out.append(h2 + macro("expand", {"title": EXPAND_HEADINGS[key]}, body))
        else:
            out.append(h2 + body)
    return "".join(out)


# --------------------------------------------------------------------------- page chrome
def hero(node, lead_html: str) -> str:
    label, accent = theme_of(node)
    chips = [status("APPROVED" if node.status == "approved" else "DRAFT",
                    "Green" if node.status == "approved" else "Yellow")]
    if node.labels:
        chips += [status(x.upper(), "Grey", subtle=True) for x in node.labels[:4]]
    owner = getattr(node, "owner", "") or "TBD"
    chips_html = "<p>" + " ".join(chips) + "&#160;&#160;" + muted(f"Owner: {owner}") + "</p>"
    return panel(label.upper(), (lead_html or "") + chips_html, title_bg=accent, title_fg=WHITE,
                 border=accent, bg=WHITE)


def glance(node) -> str:
    total, must, should = standards_counts(node.body)
    rows = [("Read time", f"{read_minutes(node.body)} min"),
            ("Status", node.status.capitalize()),
            ("Owner", getattr(node, "owner", "") or "TBD")]
    if total:
        rows.insert(1, ("Standards", f"{total} ({must} Must, {should} Should)"))
    body = "<table><tbody>" + "".join(
        f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in rows) + "</tbody></table>"
    return panel("At a glance", body)


def related_links(groups) -> str:
    for heading, _, body in groups:
        if heading.lower().startswith("related"):
            links = re.findall(r"<ac:link>.*?</ac:link>", body, flags=re.S)
            if links:
                return "<ul>" + "".join(f"<li>{x}</li>" for x in links[:6]) + "</ul>"
    return ""


def info_strip(node, groups) -> str | None:
    if node.is_index:
        return None
    cells = []
    h2s = [h for h, _, _ in groups if h]
    if node.toc and len(h2s) >= 3:
        cells.append(panel("On this page", macro("toc", {"minLevel": "2", "maxLevel": "2"})))
    cells.append(glance(node))
    rel = related_links(groups)
    if rel:
        cells.append(panel("Related", rel))
    kind = {1: "single", 2: "two_equal", 3: "three_equal"}[len(cells)]
    return (kind, cells)


def tile(k, accent: str, number: str) -> str:
    """One coloured card: header band (table cell colour is reliably rendered), title link, summary, count."""
    if k.children:
        meta = status(f"{len(descendants(k)) + 1} PAGES", "Blue")
    else:
        total, _, _ = standards_counts(k.body)
        meta = status(f"{read_minutes(k.body)} MIN READ", "Grey") + (
            " " + status(f"{total} STANDARDS", "Purple") if total else "")
    head = (f'<th data-highlight-colour="{accent}"><span style="color: rgb(255,255,255);">'
            f"<strong>{esc(number)}</strong></span></th>")
    return ("<table><tbody>"
            f"<tr>{head}</tr>"
            f'<tr><td><h3>{page_link(k.title)}</h3><p>{esc(lead_text(k.body, 95))}</p><p>{meta}</p></td></tr>'
            "</tbody></table>")


def cards(node, accent: str):
    kids = node.children
    if not kids:
        return []
    sections = []
    for i in range(0, len(kids), 3):
        cells = []
        for j, k in enumerate(kids[i:i + 3], start=i):
            m = re.match(r"(\d+)-", k.rel.split("/")[-2] if "/" in k.rel and k.is_index else k.rel.split("/")[0])
            number = (f"{m.group(1)}  \u00b7  " if m else "") + (
                SECTIONS.get(section_of(k.rel), ("", accent))[0].upper() if node.rel == "_index.md" else
                "PAGE")
            col = SECTIONS.get(section_of(k.rel), ("", accent))[1] if node.rel == "_index.md" else accent
            if not m:
                number = "START HERE" if node.rel == "_index.md" else "PAGE"
                col = "#0747A6" if node.rel == "_index.md" else accent
            cells.append(tile(k, col, number))
        while len(cells) < 3:
            cells.append("")
        sections.append(("three_equal", cells))
    return sections


def footer(node) -> str:
    return ('<p>' + muted("Source: handbook-as-code, pages/" + node.rel +
                          ". Edit the source file; changes made here are overwritten on the next publish.") + "</p>"
            + muted(" \u00b7 ".join(x for x in (BRAND.get("byline"), BRAND.get("disclaimer")) if x)).join(("<p>", "</p>")))


def assemble(node, rendered: str, banner: bool = True) -> str:
    """rendered: body HTML after code/callout/link/table styling. Returns the final storage body."""
    _, accent = theme_of(node)
    lead = ""
    m = re.match(r"\s*(<p>(?!<ac:).*?</p>)\s*", rendered, flags=re.S)
    if m:
        lead, rendered = m.group(1), rendered[m.end():]
    groups = split_sections(rendered)
    strip = info_strip(node, groups)
    body = collapse_sections(groups)
    sections = [("single", [hero(node, lead)])]
    if strip:
        sections.append(strip)
    if node.children and node.rel == "_index.md":      # home: the visual index leads the page
        sections.append(("single", ["<h2>Explore the handbook</h2>"]))
        sections.extend(cards(node, accent))
        sections.append(("single", [body]))
    else:
        sections.append(("single", [body]))
        if node.children:
            sections.append(("single", ["<h2>In this section</h2>"]))
            sections.extend(cards(node, accent))
    if banner:
        sections.append(("single", [footer(node)]))
    return layout(sections)
