"""Animated infographic blocks, rendered from fenced blocks in Markdown: flow, timeline, gates, compare.

Syntax: docs/animated-blocks.md. Content stays as plain `key: value` lines in the page, so the GitHub export still reads as text.
Everything is SVG, CSS and a small script. There is no third-party library. Reduced motion, keyboard use, print and no-script
are all handled: the same data is always present as a plain list that shows when the animation cannot run.
"""
from __future__ import annotations

import html
import re

esc = html.escape
KINDS = ("flow", "timeline", "gates", "compare")
ENTRY_KEYS = {"stage", "quarter", "marker", "gate", "item", "option"}

ICONS = {
    "inbox": "M3 13h5l1 3h6l1-3h5 M3 13l3-8h12l3 8v6H3z",
    "plan": "M5 4h14v16H5z M8 9h8 M8 13h8 M8 17h5",
    "design": "M4 20l4-1 11-11-3-3L5 16z M14 7l3 3",
    "estimate": "M4 20V10 M10 20V4 M16 20v-8 M22 20H2",
    "tasks": "M9 6h11 M9 12h11 M9 18h11 M4 6l1.5 1.5L7.5 5 M4 12l1.5 1.5L7.5 11 M4 18l1.5 1.5L7.5 17",
    "build": "M14 6l4 4-9 9H5v-4z M13 7l4 4",
    "test": "M9 3h6 M10 3v6L5 19a1 1 0 001 1h12a1 1 0 001-1l-5-10V3",
    "launch": "M5 19c0-6 4-11 11-14 0 7-3 11-9 11 M9 15l-4 4",
    "run": "M3 12h4l2-6 4 12 2-6h6",
    "learn": "M12 4l9 4-9 4-9-4z M7 10v5c0 1.5 2.5 3 5 3s5-1.5 5-3v-5",
    "review": "M2 12s4-7 10-7 10 7 10 7-4 7-10 7-10-7-10-7z M12 9a3 3 0 100 6 3 3 0 000-6",
    "people": "M9 11a3 3 0 100-6 3 3 0 000 6 M3 20c0-3 3-5 6-5s6 2 6 5 M17 11a2.5 2.5 0 100-5 M16 15c3 0 5 1.5 5 4",
    "cloud": "M7 18a4 4 0 010-8 5 5 0 019.6-1.2A4.5 4.5 0 0117 18z",
    "ai": "M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z",
    "shield": "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z M9 12l2 2 4-4",
    "chart": "M3 3v18h18 M7 15l4-5 3 3 5-7",
    "doc": "M7 3h8l4 4v14H7z M15 3v4h4 M10 12h6 M10 16h6",
    "check": "M5 12l5 5 9-10",
    "flag": "M5 21V4 M5 4h11l-2 4 2 4H5",
    "code": "M8 8l-5 4 5 4 M16 8l5 4-5 4 M14 5l-4 14",
}


def icon(name: str, cls: str = "an-svg") -> str:
    d = ICONS.get((name or "").strip().lower(), ICONS["flag"])
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>')


def parse(spec: str):
    """Split a block into top-level fields and ordered entries (stage, quarter, ...). Indented lines belong to the last entry."""
    top, entries, cur = {}, [], None
    for raw in spec.replace("\r\n", "\n").split("\n"):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indented = raw.startswith(("  ", "\t"))
        k, sep, v = raw.strip().partition(":")
        if not sep:
            continue
        k, v = k.strip().lower(), v.strip()
        if indented and cur is not None:
            cur["f"][k] = v
        elif k in ENTRY_KEYS:
            cur = {"k": k, "v": v, "f": {}}
            entries.append(cur)
        else:
            top[k] = v
            cur = None
    return top, entries


def _pipe(v: str):
    return [x.strip() for x in v.split("|")]


def _head(top: dict) -> str:
    t, c = top.get("title", ""), top.get("caption", "")
    return (f'<figcaption><b>{esc(t)}</b>' + (f"<span>{esc(c)}</span>" if c else "") + "</figcaption>") if t or c else ""


def _link(path: str) -> str:
    # Resolved to a real address after all pages are known (see resolve_links); dropped when the page does not exist.
    return f'<a class="an-more" href="@@PAGE:{esc(path.strip())}@@">Read more</a>' if path and path.strip() else ""


# --------------------------------------------------------------------------- flow
def render_flow(top, entries) -> str:
    stages = [e for e in entries if e["k"] == "stage"]
    if not stages:
        return ""
    lanes = [x for x in _pipe(top.get("lanes", "")) if x]
    lane_of = {n.lower(): i for i, n in enumerate(lanes)}
    cards, details, text = [], [], []
    for i, e in enumerate(stages):
        f = e["f"]
        li = lane_of.get(f.get("lane", "").lower(), -1)
        owner = f.get("owner", "")
        tag = f' data-lane="{li % 6}"' if li >= 0 else ""
        cards.append(
            f'<button type="button" class="an-st" style="--i:{i}"{tag} data-i="{i}" aria-expanded="false" aria-controls="an-d">'
            f'<span class="an-n">{i + 1}</span><span class="an-ic">{icon(f.get("icon", ""))}</span><b>{esc(e["v"])}</b></button>')
        facts = "".join(f"<li><b>{lbl}</b> {esc(f[k])}</li>" for k, lbl in (("lane", "Lane:"), ("owner", "Owner:"), ("artifact", "Produces:"), ("gate", "Gate:")) if f.get(k))
        more = f.get("detail", "")
        details.append(f'<div class="an-d" data-i="{i}" hidden><h4>{i + 1}. {esc(e["v"])}</h4><p>{esc(f.get("purpose", ""))}</p>'
                       + (f"<ul>{facts}</ul>" if facts else "") + (f"<p>{esc(more)}</p>" if more else "") + _link(f.get("link", "")) + "</div>")
        text.append(f'<li><b>{esc(e["v"])}</b>' + (f" ({esc(f['lane'])})" if f.get("lane") else "") + f": {esc(f.get('purpose', ''))}"
                    + (f" Owner: {esc(owner)}." if owner else "") + (f" Produces: {esc(f['artifact'])}." if f.get("artifact") else "")
                    + (f" Gate: {esc(f['gate'])}." if f.get("gate") else "") + "</li>")
    legend = ("<ul class=\"an-leg\">" + "".join(f'<li data-lane="{i % 6}">{esc(n)}</li>' for i, n in enumerate(lanes)) + "</ul>") if lanes else ""
    return (f'<figure class="an an-flow" data-an="flow" data-n="{len(stages)}">{_head(top)}{legend}'
            '<div class="an-ctl"><button type="button" class="an-play" aria-pressed="false">Play</button>'
            '<span class="an-hint">Click a stage, or use the arrow keys, to see its details.</span></div>'
            f'<div class="an-track"><svg class="an-path" aria-hidden="true"><path d=""/></svg>{"".join(cards)}<i class="an-marker" aria-hidden="true"></i></div>'
            f'<div class="an-detail" id="an-d" aria-live="polite"></div><div class="an-store">{"".join(details)}</div>'
            f'<ol class="an-text">{"".join(text)}</ol></figure>')


# --------------------------------------------------------------------------- timeline
def render_timeline(top, entries) -> str:
    qs = [e for e in entries if e["k"] == "quarter"]
    if not qs:
        return ""
    now = top.get("now", "").strip().lower()
    marks = [e for e in entries if e["k"] == "marker"]
    segs, text = [], []
    for i, e in enumerate(qs):
        label, role, desc = (_pipe(e["v"]) + ["", "", ""])[:3]
        is_now = label.lower() == now
        flags = "".join(f'<span class="an-flag" tabindex="0" title="{esc(m_desc)}"><i></i>{esc(m_name)}</span>'
                        for m in marks for (m_q, m_name, m_desc) in [(_pipe(m["v"]) + ["", "", ""])[:3]] if m_q.lower() == label.lower())
        segs.append(f'<div class="an-q{" now" if is_now else ""}" style="--i:{i}"><div class="an-flags">{flags}</div>'
                    f'<div class="an-qb"><small>{esc(role)}</small><b>{esc(label)}</b>' + ('<em>You are here</em>' if is_now else "") + f'</div><p>{esc(desc)}</p></div>')
        text.append(f"<li><b>{esc(label)}</b> ({esc(role)})" + (" - now" if is_now else "") + f": {esc(desc)}</li>")
    note = "".join(f"<li>{esc((_pipe(m['v']) + ['', '', ''])[0])}: {esc((_pipe(m['v']) + ['', '', ''])[1])}. {esc((_pipe(m['v']) + ['', '', ''])[2])}</li>" for m in marks)
    return (f'<figure class="an an-tl" data-an="timeline" style="--n:{len(qs)}">{_head(top)}<div class="an-band">{"".join(segs)}</div>'
            f'<ol class="an-text">{"".join(text)}{note}</ol></figure>')


# --------------------------------------------------------------------------- gates
GLYPH = {"pass": "\u2713", "fail": "\u2717", "pending": "\u2026", "skip": "\u2013"}


def render_gates(top, entries) -> str:
    gs = [e for e in entries if e["k"] == "gate"]
    if not gs:
        return ""
    items, text = [], []
    for i, e in enumerate(gs):
        name, state, desc = (_pipe(e["v"]) + ["", "", ""])[:3]
        state = state.lower() if state.lower() in GLYPH else "pending"
        items.append(f'<li class="an-g" data-state="{state}" style="--i:{i}"><span class="an-gn"><i>{GLYPH[state]}</i></span>'
                     f'<b>{esc(name)}</b><span class="an-gs">{state}</span><p>{esc(desc)}</p></li>')
        text.append(f"<li><b>{esc(name)}</b> ({state}): {esc(desc)}</li>")
    out = top.get("outcome", "")
    return (f'<figure class="an an-gates" data-an="gates">{_head(top)}<div class="an-ctl"><button type="button" class="an-replay">Replay</button></div>'
            f'<ol class="an-gl">{"".join(items)}</ol>' + (f'<p class="an-out" hidden>{esc(out)}</p>' if out else "")
            + f'<ol class="an-text">{"".join(text)}' + (f"<li>{esc(out)}</li>" if out else "") + "</ol></figure>")


# --------------------------------------------------------------------------- compare
def _num(s: str):
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


def render_compare(top, entries) -> str:
    items = [e for e in entries if e["k"] == "item"]
    opts = [e for e in entries if e["k"] == "option"]
    left, right = top.get("left", "Before"), top.get("right", "After")
    body, text = "", []
    if items:
        rows = ""
        for e in items:
            label, b, a, unit = (_pipe(e["v"]) + ["", "", "", ""])[:4]
            bn, an = _num(b), _num(a)
            if bn is None or an is None:
                continue
            mx = max(bn, an) or 1
            rows += (f'<div class="an-row"><div class="an-lbl">{esc(label)}</div>'
                     f'<div class="an-bar b"><i style="--w:{bn / mx * 100:.1f}%"></i><span><u data-to="{bn:g}">{bn:g}</u> {esc(unit)}</span></div>'
                     f'<div class="an-bar a"><i style="--w:{an / mx * 100:.1f}%"></i><span><u data-to="{an:g}">{an:g}</u> {esc(unit)}</span></div></div>')
            text.append(f"<li><b>{esc(label)}</b>: {esc(left)} {bn:g} {esc(unit)}, {esc(right)} {an:g} {esc(unit)}.</li>")
        body += f'<div class="an-keys"><span class="b">{esc(left)}</span><span class="a">{esc(right)}</span></div>{rows}'
    if opts:
        cards = ""
        for i, e in enumerate(opts):
            name, summary, pros, cons = (_pipe(e["v"]) + ["", "", "", ""])[:4]
            li = lambda s, c: "".join(f'<li class="{c}">{esc(x.strip())}</li>' for x in s.split(";") if x.strip())
            cards += (f'<div class="an-opt" style="--i:{i}"><h4>{esc(name)}</h4><p>{esc(summary)}</p><ul>{li(pros, "pro")}{li(cons, "con")}</ul></div>')
            text.append(f"<li><b>{esc(name)}</b>: {esc(summary)} Strengths: {esc(pros)}. Limits: {esc(cons)}.</li>")
        body += f'<div class="an-opts">{cards}</div>'
    if not body:
        return ""
    return f'<figure class="an an-cmp" data-an="compare">{_head(top)}{body}<ol class="an-text">{"".join(text)}</ol></figure>'


def render(kind: str, spec: str) -> str:
    top, entries = parse(spec)
    fn = {"flow": render_flow, "timeline": render_timeline, "gates": render_gates, "compare": render_compare}[kind]
    out = fn(top, entries)
    return out or f'<pre class="an-bad">{esc(spec)}</pre>'


def resolve_links(h: str, cur, by_rel, rel_link) -> str:
    """Turn @@PAGE:path@@ into a real address relative to the current page. A missing page hides the link."""
    def sub(m):
        q = by_rel.get(m.group(1).strip())
        return f'<a class="an-more" href="{rel_link(cur, q.out)}">' if q else '<a class="an-more" hidden>'
    return re.sub(r'<a class="an-more" href="@@PAGE:([^@]*)@@">', sub, h)


# Examples for the author gallery page. They are illustrations of the syntax, not statements about Cubic.
SAMPLES = [
    ("flow", "Example of a flow with swimlanes", """title: Example: a request from start to finish
caption: This is an illustration of the syntax. Click a stage, or press Play.
lanes: Program team | Systems engineering and architects | Engineering
stage: Receive the request
  lane: Program team
  icon: inbox
  purpose: The program team sends the request to engineering.
  owner: Program team
  artifact: The request
  gate: Engineering accepts it for planning
stage: Plan the work
  lane: Systems engineering and architects
  icon: plan
  purpose: Break the request into smaller, testable parts.
  owner: Systems engineering team
  artifact: A work plan
stage: Design and estimate
  lane: Systems engineering and architects
  icon: design
  purpose: Write the design and give a rough size as a range.
  artifact: A design document
  gate: Design review
stage: Build
  lane: Engineering
  icon: build
  purpose: Write the code and the tests.
  owner: Engineering team
stage: Validate and launch
  lane: Engineering
  icon: launch
  purpose: Check the work, then release it in small steps.
  gate: Ready for production"""),
    ("timeline", "Example of a quarter timeline", """title: Example: three quarters side by side
caption: The marker shows which quarter is running now.
now: CY26 Q4
quarter: CY26 Q3 | Validate | Work from this quarter is made ready for launch.
quarter: CY26 Q4 | Now | Engineering validates CY26 Q3 and works on CY27 Q1.
quarter: CY27 Q1 | Prepare | The scope is worked on now so teams are ready when it starts.
marker: CY26 Q4 | Planning event | An example flag at the start of a quarter."""),
    ("gates", "Example of quality gates", """title: Example: a change on its way to production
caption: A gate must pass before the change moves on. A failure stops it.
gate: Review | pass | A reviewer who is not the author approves.
gate: Tests | pass | The automated tests pass.
gate: Security scan | fail | An example finding stops the change here.
gate: Release | pending | The change would go out in small steps.
outcome: Stopped. Fix the finding and run the pipeline again."""),
    ("compare", "Example of a before and after comparison", """title: Example: review time
caption: Illustrative numbers only. Real pages must use sourced numbers.
left: Before
right: After
item: Time to first review | 72 | 4 | hours
item: Changes waiting | 18 | 5 | changes"""),
    ("compare", "Example of option cards", """title: Example: choosing between two tools
caption: Cards compare options without numbers.
option: Tool A | Works from a written specification. | Keeps requirements and tasks together; Easy to review | Needs a specification first
option: Tool B | Suggests code while you type. | Fast for small edits | No written specification by default"""),
]


CSS = r"""
.an{margin:22px 0;padding:18px 18px 14px;border:1px solid #dfe1e6;border-radius:16px;background:#fff;position:relative}
.an figcaption{display:flex;flex-direction:column;gap:2px;margin-bottom:12px}.an figcaption b{font-size:17px;color:var(--navy,#132b5a)}.an figcaption span{color:#5e6c84;font-size:14px}
.an-text{display:none;margin:12px 0 0;padding-left:20px;font-size:14px}
html:not(.js) .an-text{display:block}
.an-ctl{display:flex;gap:12px;align-items:center;margin-bottom:10px}.an-hint{font-size:12.5px;color:#6b778c}
.an-play,.an-replay{border:0;border-radius:999px;background:var(--navy,#132b5a);color:#fff;font:700 13px inherit;padding:6px 16px;cursor:pointer}
.an-play:hover,.an-replay:hover{background:#0c66e4}.an-play[aria-pressed=true]{background:#c9372c}
/* flow */
.an-flow{--l0:#2c6dd8;--l1:#7a4fd6;--l2:#e07b1f;--l3:#1f9d7a;--l4:#c9372c;--l5:#6b778c}
.an-leg{list-style:none;display:flex;flex-wrap:wrap;gap:8px 14px;margin:0 0 10px;padding:0;font-size:12.5px;font-weight:700;color:#42526e}
.an-leg li::before{content:"";display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-2px;background:var(--c)}
[data-lane="0"]{--c:var(--l0)}[data-lane="1"]{--c:var(--l1)}[data-lane="2"]{--c:var(--l2)}[data-lane="3"]{--c:var(--l3)}[data-lane="4"]{--c:var(--l4)}[data-lane="5"]{--c:var(--l5)}
.an-track{position:relative;display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:26px 18px;padding:12px 2px 6px}
.an-path{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;overflow:visible;z-index:0}
.an-path path{fill:none;stroke:var(--acc,#2c6dd8);stroke-width:3;stroke-linecap:round;opacity:.28}
.an-st{position:relative;z-index:1;text-align:center;background:#fff;border:2px solid #dfe1e6;border-top:5px solid var(--c,#c7d3ea);border-radius:12px;padding:14px 8px 10px;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:6px;font:inherit;color:inherit;opacity:0;transform:translateY(10px);transition:opacity .4s ease calc(var(--i)*70ms),transform .4s ease calc(var(--i)*70ms),border-color .2s,box-shadow .2s}
.in .an-st{opacity:1;transform:none}
.an-st:hover,.an-st:focus-visible{border-color:var(--c,var(--acc,#2c6dd8));box-shadow:0 8px 20px rgba(19,43,90,.14);outline:none}
.an-st.on{border-color:var(--navy,#132b5a);border-top-color:var(--c,#132b5a);box-shadow:0 10px 26px rgba(19,43,90,.24);background:#f4f8ff;transform:translateY(-3px)}
.an-st.done{background:#f7fbea}
.an-n{position:absolute;top:-13px;left:8px;width:22px;height:22px;border-radius:50%;background:var(--navy,#132b5a);color:#fff;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center}
.an-ic{color:var(--c,var(--acc,#2c6dd8))}.an-svg{width:24px;height:24px}
.an-st b{font-size:13.5px;color:var(--navy,#132b5a);line-height:1.25;overflow-wrap:anywhere}
.an-marker{position:absolute;left:0;top:0;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;background:var(--hl,#aadc24);border:3px solid var(--navy,#132b5a);z-index:2;transition:transform .7s cubic-bezier(.4,0,.2,1);box-shadow:0 0 0 6px rgba(170,220,36,.35);pointer-events:none;opacity:0}
.in .an-marker{opacity:1}
.an-detail{margin-top:10px;min-height:20px}.an-d h4{margin:0 0 4px;color:var(--navy,#132b5a);font-size:16px}.an-d p{margin:4px 0}.an-d ul{margin:6px 0;padding-left:18px}
.an-detail .an-d{display:block;border-left:4px solid var(--hl,#aadc24);background:#f7fbea;border-radius:10px;padding:12px 16px;animation:an-in .35s ease}
.an-store{display:none}.an-more{display:inline-block;margin-top:4px;font-weight:700}
@keyframes an-in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
/* timeline */
.an-band{display:grid;grid-template-columns:repeat(var(--n),1fr);gap:0;margin-top:6px}
.an-q{position:relative;padding:0 6px 8px;opacity:0;transform:translateY(8px);transition:opacity .5s ease calc(var(--i)*220ms),transform .5s ease calc(var(--i)*220ms)}
.in .an-q{opacity:1;transform:none}
.an-flags{min-height:30px;display:flex;gap:6px;flex-wrap:wrap}
.an-flag{display:inline-flex;align-items:center;gap:6px;background:var(--hl,#aadc24);color:#132b5a;font-weight:700;font-size:12px;padding:3px 10px;border-radius:4px 12px 12px 4px;cursor:help}
.an-flag i{width:2px;height:14px;background:#132b5a;display:inline-block}
.an-qb{position:relative;background:#eef2fa;border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:2px;border-bottom:5px solid #c7d3ea;transform-origin:left;transition:transform .7s ease calc(var(--i)*220ms + 150ms)}
.an-qb b{font-size:20px;color:#132b5a}.an-qb small{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#5e6c84}
.an-q.now .an-qb{background:var(--navy,#132b5a);border-bottom-color:var(--hl,#aadc24)}.an-q.now .an-qb b{color:#fff}.an-q.now .an-qb small{color:#cfe0ff}
.an-qb em{position:absolute;top:-12px;right:10px;background:var(--hl,#aadc24);color:#132b5a;font:700 11px inherit;padding:2px 8px;border-radius:10px;animation:an-pulse 1.8s infinite}
.an-q p{font-size:13px;color:#42526e;margin:8px 4px 0}
@keyframes an-pulse{0%,100%{box-shadow:0 0 0 0 rgba(170,220,36,.6)}50%{box-shadow:0 0 0 8px rgba(170,220,36,0)}}
@media(max-width:700px){.an-band{grid-template-columns:1fr;gap:10px}}
/* gates */
.an-gl{list-style:none;margin:6px 0 0;padding:0;display:flex;gap:0;flex-wrap:wrap}
.an-g{flex:1 1 150px;position:relative;text-align:center;padding:0 8px 8px;opacity:.4;transition:opacity .4s}
.an-g::before{content:"";position:absolute;left:-50%;right:50%;top:21px;height:4px;background:#dfe1e6;z-index:0}
.an-g:first-child::before{display:none}
.an-gn{position:relative;z-index:1;display:inline-flex;width:46px;height:46px;border-radius:50%;background:#fff;border:4px solid #c7d3ea;align-items:center;justify-content:center;font-size:20px;font-weight:700;color:#6b778c;transition:all .4s}
.an-g b{display:block;margin-top:6px;color:#132b5a;font-size:14px}.an-gs{font-size:11px;text-transform:uppercase;letter-spacing:.06em;font-weight:700;color:#6b778c}
.an-g p{font-size:12.5px;color:#42526e;margin:4px 0 0}
html:not(.js) .an-g,.an-g.go{opacity:1}
html:not(.js) .an-g[data-state=pass] .an-gn,.an-g.go[data-state=pass] .an-gn{background:#2e9d4a;border-color:#2e9d4a;color:#fff}
html:not(.js) .an-g[data-state=fail] .an-gn,.an-g.go[data-state=fail] .an-gn{background:#c9372c;border-color:#c9372c;color:#fff;animation:an-shake .5s}
html:not(.js) .an-g[data-state=pass]::before,.an-g.go[data-state=pass]::before{background:#2e9d4a}
.an-g.stop{opacity:.25}
.an-out{margin:10px 0 0;padding:8px 12px;border-left:4px solid #c9372c;background:#fdf1f0;border-radius:8px;font-weight:600;color:#7a1f17}
@keyframes an-shake{0%,100%{transform:none}25%{transform:translateX(-4px)}75%{transform:translateX(4px)}}
/* compare */
.an-keys{display:flex;gap:16px;font-size:12.5px;font-weight:700;margin-bottom:6px}.an-keys span::before{content:"";display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.an-keys .b::before{background:#c7d3ea}.an-keys .a::before{background:var(--hl,#aadc24)}
.an-row{display:grid;grid-template-columns:minmax(120px,200px) 1fr;gap:4px 14px;align-items:center;margin:12px 0}
.an-lbl{grid-row:span 2;font-weight:700;color:#132b5a;font-size:14px}
.an-bar{position:relative;height:26px;background:#f1f3f7;border-radius:6px;overflow:hidden}
.an-bar i{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:6px;transition:width 1.3s cubic-bezier(.2,.7,.2,1)}
.an-bar.b i{background:#c7d3ea}.an-bar.a i{background:var(--hl,#aadc24)}
.in .an-bar i{width:var(--w)}
.an-bar span{position:relative;z-index:1;display:block;line-height:26px;padding-left:10px;font-size:13px;font-weight:700;color:#132b5a}.an-bar u{text-decoration:none}
.an-opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}
.an-opt{border:1px solid #dfe1e6;border-radius:12px;padding:14px;background:#fafbfc;opacity:0;transform:translateY(10px);transition:all .5s ease calc(var(--i)*120ms)}
.in .an-opt{opacity:1;transform:none}.an-opt h4{margin:0 0 4px;color:#132b5a}.an-opt p{margin:0 0 6px;font-size:13.5px;color:#42526e}
.an-opt ul{list-style:none;margin:0;padding:0;font-size:13px}.an-opt li{padding:2px 0 2px 20px;position:relative}
.an-opt li.pro::before{content:"\2713";position:absolute;left:0;color:#2e9d4a;font-weight:700}.an-opt li.con::before{content:"\2717";position:absolute;left:0;color:#c9372c;font-weight:700}
@media(max-width:520px){.an-track{grid-template-columns:repeat(2,1fr)}}
/* motion and print */
@media(prefers-reduced-motion:reduce){.an *,.an-rail *,body{transition:none!important;animation:none!important}
 .an-st,.an-q,.an-opt{opacity:1;transform:none}.an-bar i{width:var(--w)!important}.an-g{opacity:1}.an-marker{opacity:1}}
@media print{.an{break-inside:avoid;border-color:#999}.an-ctl,.an-detail,.an-track,.an-band .an-flags,.an-rail,.an-map{display:none!important}
 .an-text{display:block!important}.an-gl,.an-opts,.an-keys,.an-row{display:none!important}.an-band{display:none!important}}
.an-bad{background:#fff4d6;padding:10px;border-radius:8px;white-space:pre-wrap}
"""

JS = r"""
(function(){var d=document,root=d.documentElement;root.classList.add("js");
var reduce=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
var figs=[].slice.call(d.querySelectorAll(".an"));if(!figs.length)return;
function count(fig){fig.querySelectorAll("u[data-to]").forEach(function(u){var to=parseFloat(u.dataset.to),t0=null,dec=(String(u.dataset.to).split(".")[1]||"").length;
 if(reduce){return}function step(t){if(!t0)t0=t;var k=Math.min(1,(t-t0)/1100);u.textContent=(to*k).toFixed(dec);if(k<1)requestAnimationFrame(step);else u.textContent=to.toFixed(dec)}requestAnimationFrame(step)})}
function flow(fig){var track=fig.querySelector(".an-track"),cards=[].slice.call(fig.querySelectorAll(".an-st")),svg=fig.querySelector(".an-path"),path=svg.querySelector("path"),
 mk=fig.querySelector(".an-marker"),det=fig.querySelector(".an-detail"),store=fig.querySelector(".an-store"),play=fig.querySelector(".an-play"),cur=-1,timer=null;
 function pts(){var t=track.getBoundingClientRect();return cards.map(function(c){var r=c.getBoundingClientRect();return{x:r.left-t.left+r.width/2,y:r.top-t.top+r.height/2}})}
 function draw(){var p=pts();if(p.length<2)return;var s="M"+p[0].x+" "+p[0].y;for(var i=1;i<p.length;i++){var a=p[i-1],b=p[i],dy=b.y-a.y,dx=(b.x-a.x)/2;
  s+=Math.abs(dy)>12?" C"+a.x+" "+(a.y+dy/2)+" "+b.x+" "+(b.y-dy/2)+" "+b.x+" "+b.y:" C"+(a.x+dx)+" "+a.y+" "+(b.x-dx)+" "+b.y+" "+b.x+" "+b.y}
  path.setAttribute("d",s);var w=track.clientWidth,h=track.clientHeight;svg.setAttribute("viewBox","0 0 "+w+" "+h);
  var L=path.getTotalLength();path.style.strokeDasharray=L;path.style.strokeDashoffset=reduce||fig.classList.contains("in")?0:L;if(!reduce)path.style.transition="stroke-dashoffset 2.2s ease"}
 function sel(i,fromUser){if(i<0||i>=cards.length)return;cur=i;cards.forEach(function(c,j){c.classList.toggle("on",j===i);c.classList.toggle("done",j<i);c.setAttribute("aria-expanded",j===i?"true":"false")});
  var c0=cards[i],t0=track.getBoundingClientRect(),r0=c0.getBoundingClientRect();mk.style.transform="translate("+(r0.right-t0.left-14)+"px,"+(r0.top-t0.top+4)+"px)";var s=store.querySelector('.an-d[data-i="'+i+'"]');det.innerHTML=s?s.outerHTML:"";var el=det.querySelector(".an-d");if(el)el.hidden=false;
  if(fromUser){var r=cards[i];if(r.scrollIntoView)r.scrollIntoView({block:"nearest",inline:"center",behavior:reduce?"auto":"smooth"})}}
 function stop(){clearInterval(timer);timer=null;play.textContent="Play";play.setAttribute("aria-pressed","false")}
 function go(){if(timer)return;play.textContent="Pause";play.setAttribute("aria-pressed","true");timer=setInterval(function(){sel((cur+1)%cards.length,true)},2600)}
 play.onclick=function(){timer?stop():go()};
 cards.forEach(function(c,i){c.onclick=function(){stop();sel(i,false)};c.onkeydown=function(e){if(e.key==="ArrowRight"||e.key==="ArrowDown"){e.preventDefault();stop();sel(Math.min(i+1,cards.length-1),true);cards[Math.min(i+1,cards.length-1)].focus()}
  if(e.key==="ArrowLeft"||e.key==="ArrowUp"){e.preventDefault();stop();sel(Math.max(i-1,0),true);cards[Math.max(i-1,0)].focus()}}});
 draw();window.addEventListener("resize",function(){draw();if(cur>=0)sel(cur,false)});
 return{start:function(){draw();path.style.strokeDashoffset=0;sel(0,false);if(!reduce&&cards.length<=8)setTimeout(go,900)}}}
function gates(fig){var items=[].slice.call(fig.querySelectorAll(".an-g")),out=fig.querySelector(".an-out"),rb=fig.querySelector(".an-replay"),t=[];
 function reset(){t.forEach(clearTimeout);t=[];items.forEach(function(g){g.classList.remove("go","stop")});if(out)out.hidden=true}
 function run(){reset();var halted=false;items.forEach(function(g,i){t.push(setTimeout(function(){if(halted){g.classList.add("stop");return}g.classList.add("go");
  if(g.dataset.state==="fail"){halted=true;if(out)out.hidden=false}},reduce?0:(i+1)*750))});if(reduce&&out&&items.some(function(g){return g.dataset.state==="fail"}))out.hidden=false}
 rb.onclick=run;return{start:run}}
var ctl=new WeakMap();
figs.forEach(function(f){var k=f.dataset.an;if(k==="flow")ctl.set(f,flow(f));if(k==="gates")ctl.set(f,gates(f))});
function reveal(f){if(f.classList.contains("in"))return;f.classList.add("in");var c=ctl.get(f);if(c)c.start();if(f.dataset.an==="compare")count(f)}
if("IntersectionObserver" in window&&!reduce){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){reveal(e.target);io.unobserve(e.target)}})},{threshold:.25});figs.forEach(function(f){io.observe(f)})}
else figs.forEach(reveal)})();
"""
