"""Docs-style layer for the local site (calm, text-first, in the spirit of the AWS Well-Architected docs).

Everything is derived from the pages: first sentence, lifecycle stage and roles (tools/lenses.json), and the
Must rules pulled from each page's standards table. No new prose is written here.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

LENSES = json.loads((Path(__file__).resolve().parent / "lenses.json").read_text(encoding="utf-8"))
ROLE_ORDER = list(LENSES["roles"])


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def inline_md(s: str) -> str:
    s = esc(s)
    s = re.sub(r"`([^`]*)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)


# --------------------------------------------------------------------------- facts
def section_key(rel: str) -> str:
    first = rel.split("/")[0]
    return first if re.match(r"^\d\d-", first) and "/" in rel else "root"


def first_sentence(md: str, limit: int = 170) -> str:
    for block in re.split(r"\n\s*\n", md.strip()):
        b = block.strip()
        if not b or b[0] in "#>|-`*" or b.startswith(("```", "1.", "!")):
            continue
        t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", b)
        t = re.sub(r"[`*_]", "", t)
        t = re.sub(r"\s+", " ", t).strip()
        m = re.match(r"(.+?[.!?])(\s|$)", t)
        s = m.group(1) if m else t
        if len(s) > limit:
            s = s[:limit].rsplit(" ", 1)[0] + "..."
        return s
    return ""


def compute_facts(pages, rows, pages_root: Path) -> None:
    by_page = {}
    for r in rows:
        by_page.setdefault(id(r["page"]), []).append(r)
    for p in pages:
        if p.kind != "handbook":
            continue
        rel = p.src.relative_to(pages_root).as_posix()
        sec = section_key(rel)
        sinfo = LENSES["sections"].get(sec, LENSES["sections"]["root"])
        rs = by_page.get(id(p), [])
        p.meta["facts"] = {
            "rel": rel, "section": sec,
            "roles": LENSES["page_roles"].get(rel, sinfo["roles"]),
            "stage": LENSES["stages"].get(rel, "") if not p.is_index else "",
            "musts": [(r["id"], r["statement"]) for r in rs if r["level"] == "Must"],
            "n_rules": len(rs),
            "blurb": first_sentence(p.md),
        }


def facts(p) -> dict:
    return p.meta["facts"]


# --------------------------------------------------------------------------- home
def render_home(home, pages, rows, rel_link, tenet_html: str, rest_html: str, space_name: str = "") -> str:
    content = [p for p in pages if p.kind == "handbook" and not p.is_index]
    by_rel = {facts(p)["rel"]: p for p in content}
    sections = [c for c in home.children if c.is_index]
    others = [c for c in home.children if not c.is_index]
    out = [f'<header class="home-head"><h1>{esc(space_name or home.title)}</h1><p class="lede">{esc(facts(home)["blurb"])}</p></header>']
    if tenet_html:
        out.append(f'<blockquote class="principle">{tenet_html}</blockquote>')

    items = []
    for i, s in enumerate(sections, 1):
        items.append(f'<li><a href="{rel_link(home, s.out)}"><span class="n">{i}</span><span><b>{esc(s.title)}</b>'
                     f'<small>{esc(facts(s)["blurb"])}</small></span></a></li>')
    out.append(f'<h2 id="areas">Areas</h2><ol class="areas">{"".join(items)}</ol>')
    if others:
        out.append('<p class="also">Also start here: ' + ", ".join(
            f'<a href="{rel_link(home, p.out)}">{esc(p.title)}</a>' for p in others) + ".</p>")

    rows_html = []
    for code in ROLE_ORDER:
        r = LENSES["roles"][code]
        path = [by_rel[x] for x in r["path"] if x in by_rel][:4]
        links = "<br>".join(f'<a href="{rel_link(home, p.out)}">{esc(p.title)}</a>' for p in path)
        rows_html.append(f'<tr><td><b>{esc(r["name"])}</b></td><td>{esc(r["mission"])}</td><td>{links}</td></tr>')
    out.append('<h2 id="by-role">Where to start, by role</h2><div class="tw"><table class="confluenceTable">'
               '<thead><tr><th>Role</th><th>What you are here to do</th><th>Read first</th></tr></thead>'
               f'<tbody>{"".join(rows_html)}</tbody></table></div>')
    if rest_html:
        out.append(rest_html)
    return "\n".join(out)


# --------------------------------------------------------------------------- section index
def render_section(sec, rel_link, body_html: str) -> str:
    rows = "".join(f'<li><a href="{rel_link(sec, c.out)}"><b>{esc(c.title)}</b><small>{esc(facts(c)["blurb"])}</small></a></li>'
                   for c in sec.children)
    return f'<ul class="pagelist">{rows}</ul><h2 id="about-this-section">About this section</h2>{body_html}'


# --------------------------------------------------------------------------- page header, summary, rail, pager
def render_hero(p, sec_title: str, status_html: str, home_hero: bool = False) -> str:
    f = facts(p)
    meta = []
    if f["stage"]:
        meta.append(f'<span><b>Stage</b> {esc(f["stage"])}</span>')
    meta.append(f'<span><b>For</b> {esc(", ".join(f["roles"]))}</span>')
    if status_html:
        meta.append(status_html)
    return (f'<header class="doc-head"><div class="kicker">{esc(sec_title)}</div><h1 class="title">{esc(p.title)}</h1>'
            + (f'<p class="lede">{esc(f["blurb"])}</p>' if f["blurb"] and p.is_index else "")
            + f'<div class="docmeta">{"".join(meta)}</div></header>')


def rules_short(p, limit: int = 8) -> str:
    """The Must rules of the page as a short, scannable list, pulled from the standards table."""
    ms = facts(p)["musts"]
    if not ms or p.is_index:
        return ""
    more = f'<p class="more">{len(ms) - limit} more Must rules in the full table below.</p>' if len(ms) > limit else ""
    li = "".join(f'<li><code>{esc(i)}</code><span>{inline_md(t)}</span></li>' for i, t in ms[:limit])
    return f'<aside class="short"><div class="short-t">The rules in short</div><ol>{li}</ol>{more}</aside>'


def render_rail(tokens) -> str:
    if not tokens:
        return ""
    items = "".join(f'<li><a href="#{t["id"]}">{esc(t["name"])}</a></li>' for t in tokens)
    return f'<aside class="rail"><div class="rail-title">On this page</div><ul>{items}</ul></aside>'


def render_pager(p, rel_link) -> str:
    sibs = p.parent.children if p.parent else []
    if p not in sibs or len(sibs) < 2:
        return ""
    i = sibs.index(p)
    prev_p = sibs[i - 1] if i > 0 else None
    next_p = sibs[i + 1] if i < len(sibs) - 1 else None

    def card(q, label, cls):
        if not q:
            return "<span></span>"
        return f'<a class="pg {cls}" href="{rel_link(p, q.out)}"><small>{label}</small><b>{esc(q.title)}</b></a>'
    return f'<nav class="pager">{card(prev_p, "Previous", "prev")}{card(next_p, "Next", "next")}</nav>'


def decorate_tables(h: str) -> str:
    h = re.sub(r"<td>(Must|Should|May)</td>", lambda m: f'<td class="lvl {m.group(1).lower()}">{m.group(1)}</td>', h)
    h = re.sub(r"<td>(STD-[A-Z]+-\d+)</td>", r'<td class="sid"><code>\1</code></td>', h)
    return h


# --------------------------------------------------------------------------- css / js
CSS = r"""
:root{--ink:#16191f;--mut:#5f6b7a;--line:#e3e6ea;--bg:#f7f8f9;--acc:#0972d3;--navy:#232f3e}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:72px}
body{margin:0;font:16px/1.7 "Amazon Ember","Segoe UI",-apple-system,BlinkMacSystemFont,Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);background:#fff}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
code{font:13.5px/1.5 "SFMono-Regular",Consolas,Menlo,monospace;background:var(--bg);border:1px solid var(--line);padding:1px 5px;border-radius:3px}
.brandline{color:#6b778c;font-size:12px;margin:0 0 10px}
.topnav{position:sticky;top:0;z-index:30;height:52px;background:var(--navy);color:#fff;display:flex;align-items:center;gap:20px;padding:0 20px}
.appname{font-weight:600;font-size:16px;color:#fff}
.toplinks,.create,.iconbtn,.me,.spaceicon,.page-footer,.ovicon{display:none}
.searchbox{margin-left:auto;position:relative;width:360px;max-width:42vw}
.searchbox input{width:100%;height:34px;padding:0 12px;border:1px solid #5f6b7a;border-radius:4px;background:#2f3b4b;color:#fff;font-size:14px}
.searchbox input::placeholder{color:#aab4c0}.searchbox input:focus{outline:2px solid #539fe5;background:#fff;color:var(--ink)}
#results{display:none;position:absolute;right:0;top:40px;width:560px;max-width:92vw;max-height:70vh;overflow:auto;background:#fff;color:var(--ink);border:1px solid var(--line);border-radius:4px;box-shadow:0 8px 24px rgba(0,0,0,.18)}
#results a{display:block;padding:10px 14px;color:var(--ink);border-bottom:1px solid var(--line)}#results a:hover{background:var(--bg);text-decoration:none}
#results b{display:block;color:var(--acc)}#results small{color:var(--mut)}#results mark{background:#fff0b3}
.review-chip{background:#d91515;color:#fff;font-size:11px;font-weight:700;padding:2px 8px;border-radius:3px}
#navtoggle{display:none;background:none;border:0;font-size:20px;cursor:pointer;color:#fff}
.shell{display:flex;align-items:flex-start}
#tree{width:300px;flex:none;position:sticky;top:52px;height:calc(100vh - 52px);overflow:auto;background:#fff;border-right:1px solid var(--line);padding:20px 12px 48px;font-size:14px;line-height:1.4}
.spacehead{padding:0 10px 14px;border-bottom:1px solid var(--line);margin-bottom:10px}.spacehead b{font-size:15px}.spacehead small{display:block;color:var(--mut)}
#tree a.ovw{display:block;padding:7px 10px;color:var(--ink);font-weight:600;border-left:3px solid transparent}#tree a.ovw.cur{border-left-color:var(--acc);color:var(--acc);background:#f2f8fd}
.nav-sep{height:1px;background:var(--line);margin:12px 10px}.grp{font-size:12px;font-weight:700;color:var(--mut);padding:6px 10px;text-transform:uppercase;letter-spacing:.04em}
#tree ul{list-style:none;margin:0;padding-left:0}#tree ul ul{padding-left:12px}
#tree li>a,#tree summary a{display:block;padding:6px 10px;color:#414d5c;border-left:3px solid transparent}
#tree li>a:hover,#tree summary a:hover{color:var(--ink);background:var(--bg);text-decoration:none}
#tree a.cur{border-left-color:var(--acc);color:var(--acc);font-weight:600;background:#f2f8fd}
#tree summary{display:flex;align-items:center;cursor:pointer;list-style:none}#tree summary::-webkit-details-marker{display:none}
#tree summary a{flex:1;padding-left:4px;font-weight:600;color:var(--ink)}.chev{width:20px;color:var(--mut);text-align:center}
.chev::before{content:"\25B8";font-size:12px}details[open]>summary .chev::before{content:"\25BE"}.leaf{display:none}
#tree li.lf>a{padding-left:24px}
main{flex:1;min-width:0;padding:36px 48px 100px}
.content{max-width:1000px;margin:0 auto}
.breadcrumbs{font-size:13px;color:var(--mut);margin-bottom:18px}.breadcrumbs a{color:var(--mut)}.breadcrumbs a:hover{color:var(--acc)}
.doc-head{margin-bottom:26px;padding-bottom:18px;border-bottom:1px solid var(--line)}
.kicker{font-size:13px;font-weight:600;color:var(--mut);text-transform:uppercase;letter-spacing:.06em;margin-bottom:4px}
h1.title,.home-head h1{font-size:38px;line-height:1.2;font-weight:700;margin:0 0 10px;letter-spacing:-.02em}
.lede{font-size:19px;line-height:1.55;color:#414d5c;margin:0;max-width:62ch}
.docmeta{display:flex;flex-wrap:wrap;gap:6px 22px;margin-top:14px;font-size:13.5px;color:var(--mut)}.docmeta b{color:var(--ink);font-weight:600;margin-right:4px}
.status-lozenge{font-size:12px;font-weight:600;color:var(--mut);border:1px solid var(--line);border-radius:3px;padding:0 7px;text-transform:uppercase}
.home-head{margin:6px 0 22px}
blockquote.principle{margin:0 0 30px;padding:2px 0 2px 22px;border-left:4px solid var(--navy);font-size:20px;line-height:1.5;color:var(--ink);max-width:64ch}blockquote.principle p{margin:0}
.areas{list-style:none;margin:8px 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:0 40px}
.areas li{border-top:1px solid var(--line)}.areas a{display:flex;gap:14px;padding:14px 4px;color:var(--ink)}.areas a:hover{background:var(--bg);text-decoration:none}
.areas .n{flex:none;font-weight:700;color:var(--mut);width:22px;text-align:right}.areas b{display:block;color:var(--acc);font-size:17px}.areas small{display:block;color:var(--mut);font-size:14px;line-height:1.5}
.also{margin:16px 0 0;color:var(--mut)}
.pagelist{list-style:none;margin:0;padding:0}.pagelist li{border-top:1px solid var(--line)}.pagelist li:last-child{border-bottom:1px solid var(--line)}
.pagelist a{display:block;padding:14px 6px;color:var(--ink)}.pagelist a:hover{background:var(--bg);text-decoration:none}.pagelist b{display:block;color:var(--acc);font-size:17px}.pagelist small{color:var(--mut);font-size:14px}
.cols{display:grid;grid-template-columns:minmax(0,1fr);gap:48px}.cols.has-rail{grid-template-columns:minmax(0,760px) 220px}
.wiki{max-width:760px}
.wiki h1{font-size:30px;margin:40px 0 8px}
.wiki h2{font-size:26px;line-height:1.3;font-weight:700;margin:48px 0 10px;letter-spacing:-.01em}
.wiki h3{font-size:20px;line-height:1.35;font-weight:700;margin:32px 0 6px}.wiki h4{font-size:16px;font-weight:700;margin:22px 0 4px}
.wiki p{margin:12px 0}.wiki ul,.wiki ol{padding-left:26px;margin:10px 0}.wiki li{margin:5px 0}.wiki li>p{margin:4px 0}
.wiki hr{border:0;border-top:1px solid var(--line);margin:30px 0}
.wiki blockquote{border-left:3px solid var(--line);margin:14px 0;padding:2px 16px;color:var(--mut)}
.short{background:var(--bg);border:1px solid var(--line);border-top:3px solid var(--navy);border-radius:0 0 6px 6px;padding:16px 22px 12px;margin:0 0 8px;max-width:760px}
.short-t{font-weight:700;font-size:15px;margin-bottom:6px}
.short ol{list-style:none;margin:0;padding:0}.short li{display:flex;gap:14px;align-items:baseline;padding:7px 0;border-top:1px solid var(--line);margin:0;font-size:15px;line-height:1.5}.short li:first-child{border-top:0}
.short code{flex:none;font-size:12px;color:var(--mut);background:#fff;width:112px;text-align:center}.short .more{margin:6px 0 4px;font-size:13.5px;color:var(--mut)}
.tw{overflow-x:auto;margin:16px 0}
table.confluenceTable{border-collapse:collapse;width:100%;font-size:14.5px;line-height:1.55}
table.confluenceTable th{text-align:left;font-weight:700;padding:9px 12px;border-bottom:2px solid var(--ink);background:#fff;white-space:nowrap}
table.confluenceTable td{padding:10px 12px;vertical-align:top;border-bottom:1px solid var(--line)}
table.confluenceTable tr:target td{background:#fff8e1}
td.lvl{font-weight:700;white-space:nowrap}td.lvl.must{color:#b42318}td.lvl.should{color:#8a5a00}td.lvl.may{color:var(--mut);font-weight:600}
td.sid code{font-size:12px;background:none;border:0;color:var(--mut);padding:0;white-space:nowrap}
.macro{display:block;background:var(--bg);border-left:4px solid #539fe5;padding:12px 18px;margin:20px 0;border-radius:0 4px 4px 0}
.macro.warning{border-left-color:#e07b00;background:#fff8f0}.micon{display:none}.macro .mbody p{margin:4px 0}
.code-macro{position:relative;margin:16px 0;background:#0f1b2a;border-radius:6px;overflow:hidden}
.code-macro .gutter{display:none}.code-macro pre{margin:0;padding:16px 18px;overflow:auto;color:#e6edf5;font:13px/1.6 "SFMono-Regular",Consolas,Menlo,monospace}
.code-macro pre code{background:none;border:0;padding:0;color:inherit;font:inherit}
.copy{position:absolute;top:8px;right:10px;font-size:12px;border:1px solid #5f6b7a;background:#1b2a3d;color:#e6edf5;border-radius:3px;cursor:pointer;padding:2px 9px;opacity:0;transition:opacity .12s}.code-macro:hover .copy{opacity:1}
.toc-macro,.children-macro{display:none}
.wiki h2#worked-example{border-top:1px solid var(--line);padding-top:36px}
.wiki h2[id^="review-questions"]+ul{padding-left:22px}.wiki h2[id^="review-questions"]+ul li{margin:10px 0}
.rail{position:sticky;top:76px;align-self:start;font-size:14px;max-height:calc(100vh - 100px);overflow:auto}
.rail-title{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);margin-bottom:8px}
.rail ul{list-style:none;margin:0;padding:0;border-left:1px solid var(--line)}.rail a{display:block;padding:5px 14px;color:var(--mut);margin-left:-1px;border-left:2px solid transparent;line-height:1.4}
.rail a:hover{color:var(--ink);text-decoration:none}.rail a.on{color:var(--acc);border-left-color:var(--acc);font-weight:600}
.pager{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:56px 0 0;padding-top:20px;border-top:1px solid var(--line);max-width:760px}
.pg{display:block;color:var(--ink)}.pg small{display:block;color:var(--mut);font-size:13px}.pg b{color:var(--acc);font-size:16px}.pg:hover{text-decoration:none}.pg:hover b{text-decoration:underline}.pg.next{text-align:right}
.filters{display:flex;gap:8px;align-items:center;margin:10px 0;flex-wrap:wrap}.filters input,.filters select{padding:6px 8px;border:1px solid #c1c7d0;border-radius:3px;font-size:14px}.filters input{min-width:260px}
a.broken{color:#b42318}a.std{white-space:nowrap}
@media(max-width:1180px){.cols.has-rail{grid-template-columns:minmax(0,1fr)}.rail{display:none}}
@media(max-width:860px){#navtoggle{display:block}#tree{position:fixed;left:0;top:52px;z-index:25;transform:translateX(-100%);transition:.2s;box-shadow:2px 0 8px rgba(0,0,0,.2)}body.navopen #tree{transform:none}main{padding:22px 18px}.areas{grid-template-columns:1fr}h1.title,.home-head h1{font-size:30px}}
@media print{.topnav,#tree,.rail,.copy,.pager{display:none}main{padding:0}}
"""

JS = r"""
(function(){
var links=[].slice.call(document.querySelectorAll('.rail a'));
if(links.length&&'IntersectionObserver' in window){var map={};links.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(a){a.classList.remove('on')});var a=map[e.target.id];if(a)a.classList.add('on')}})},{rootMargin:'-80px 0px -70% 0px'});
 Object.keys(map).forEach(function(id){var el=document.getElementById(id);if(el)io.observe(el)})}
})();
"""
