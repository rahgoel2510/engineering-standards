"""Animated landing page and learning layer for the local site.

Copy is written from the handbook's own tenets (pages/engineering-tenets.md) and section indexes. Numbers and the
example rules shown on the page are read from the pages, never typed in. Progress is kept in the reader's browser only.
"""
from __future__ import annotations

import html
import math
import re

import site_design as D
import site_journey as J

esc = html.escape

ICONS = {
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "shield": '<path d="M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5z"/><path d="M9 12l2 2 4-4"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/><path d="M3 17.5l9 5 9-5"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>',
    "book": '<path d="M4 4h10a4 4 0 014 4v12H8a4 4 0 01-4-4z"/><path d="M8 8h6M8 12h6"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>',
}

BENEFITS = [
    ("bolt", "Decide once, move faster", "Every team re-debates the same questions: how to review, how to deploy, how to tag.",
     "Shared defaults settle them once. Teams spend their time on the customer problem."),
    ("shield", "Safer change", "Launches rely on whoever remembers the rollback plan.",
     "Readiness reviews, deployment gates and rollback standards catch problems before customers do."),
    ("layers", "Consistent quality as we grow", "Quality depends on which team you land on and who reviews.",
     "Independent Bar Raisers apply the same bar to every high-impact design, whoever owns it."),
    ("lock", "Checked by tools, not by memory", "\"Please remember to tag resources\" is an intention, and intentions fade.",
     "A rule the cloud account enforces automatically, such as refusing to create an untagged resource, does not depend on anyone remembering it."),
    ("book", "Decisions that last", "The reason behind a choice leaves with the person who made it.",
     "Door classification and ADRs keep the reasoning, so decisions are revisited on evidence, not preference."),
    ("chart", "Progress you can see", "Reporting is opinion, collected late.",
     "Scorecards, DORA and SPACE give teams and leaders the same numbers, with definitions that do not drift."),
]

STRIP = [
    ("One handbook", "Practices, design, reliability, cloud, governance, AI and metrics in a single place."),
    ("Every rule is checkable", "Each standard says how it is verified, by a person or by a machine."),
    ("Learn as you go", "Role paths, progress ticks and a short quiz turn reading into practice."),
]

ROLE_GAIN = {
    "SDE": "A clear definition of done, and fewer surprises at review and in production.",
    "SA": "A reference bar for designs, with worked examples to measure against.",
    "PE": "A way to spend senior attention on the decisions that are hard to reverse.",
    "SRE": "Reliability targets, readiness gates and incident practice everyone shares.",
    "EM": "Numbers and a weekly rhythm that replace status theatre and heroics.",
    "TPM": "Reports and reviews with one format, so risk is visible early.",
}

# section keys, title, hero-map label, why, what you will learn
PILLARS = [
    (["00-delivery-workflow"], "Delivery Workflow", "Workflow",
     "One clear flow from quarterly planning to a safe launch, the same in every team.",
     ["PI planning and EWRs", "EWP, design and ROM estimates", "Validation and safe launch"]),
    (["01-engineering-practices"], "Engineering Practices", "Practices",
     "A feature is not done until it can be operated.",
     ["Code review and testing", "CI/CD deployment safety", "SLOs and on-call"]),
    (["02-system-design"], "System Design", "Design",
     "The costliest mistakes are made in the first design, and paid for later.",
     ["Estimation and architecture styles", "APIs, data and consistency", "Multi-tenancy and zero trust"]),
    (["03-scaling-and-reliability"], "Scaling and Reliability", "Reliability",
     "Everything fails. We design so failure is contained, detected and recovered.",
     ["Load balancing and caching", "Resilience patterns", "Availability and disaster recovery"]),
    (["04-aws-cloud-enforcement", "10-azure-cloud-enforcement"], "AWS Cloud Enforcement", "AWS",
     "Asking people to remember is not a control. An automatic check that blocks or flags a mistake is.",
     ["Accounts and landing zone", "Preventive and detective guardrails", "Tagging and cost"]),
    (["11-azure-to-aws-migration"], "Azure to AWS", "Migration",
     "Moving clouds is a one-way door. We move in waves, with proof at every step.",
     ["Waves and service mapping", "Data, identity and cutover", "The AWS learning path"]),
    (["05-reference-architectures"], "Reference Architectures", "Examples",
     "A worked design teaches the bar faster than a rule does.",
     ["Payments ledger, feed and search", "Notifications and rate limiting", "The design review benchmark"]),
    (["06-architecture-governance"], "Architecture Governance", "Governance",
     "Decide reversible things fast and irreversible things carefully.",
     ["One-way and two-way doors", "Design review and Bar Raising", "ADRs, tech radar and migrations"]),
    (["07-ai-engineering"], "AI-First Engineering", "AI",
     "AI speeds delivery only when it follows the same rules and checks as everything else.",
     ["AI-SDLC and Kiro specs", "Steering, hooks and Copilot", "Agent guardrails and pilots"]),
    (["08-operating-rhythm-and-metrics"], "Metrics and Rhythm", "Metrics",
     "We measure what we claim, so the numbers must mean the same thing everywhere.",
     ["Weekly and bi-weekly reporting", "DORA, SPACE, DevEx and GQM", "Scorecards and the ARC"]),
]
MAP_PILLARS = (0, 4, 5, 7, 8, 1)

QUIZ = [
    ("Each quarter, engineering builds the next quarter's work. What else does it do?",
     ["Nothing, it only builds", "Validates the previous quarter's work and gets it ready to launch", "Launches everything straight away"], 1,
     "Build one quarter, validate the next, then launch. That is the safe agile flow."),
    ("Who breaks an EWR down into an EWP and writes the design document?",
     ["The Program team alone", "SAs and SEs", "Nobody, engineers just start coding"], 1,
     "In the EWP, SAs and SEs decompose the requirement, write the design document and give ROM estimates."),
    ("A Kiro spec produces three files before code. Which set is right?",
     ["requirements.md, design.md, tasks.md", "plan.md, notes.md, done.md", "readme.md, setup.md, test.md"], 0,
     "Requirements, design and tasks. People review each one before the next step."),
    ("A standard is labelled Must. What does that mean?",
     ["It is a recommended practice", "It is required, checked where possible, and deviations need a time-boxed exception",
      "Teams may skip it if they write an ADR"], 1,
     "Must is required. Should needs an ADR to deviate. May is recommended."),
    ("Which of these is a mechanism rather than an intention?",
     ["Please remember to tag resources", "A tag policy plus a rule that denies untagged creation",
      "A reminder in the team wiki"], 1,
     "A mechanism has an input, an output and an inspection step, ideally automated."),
    ("A decision is costly to reverse, like a core datastore. How is it handled?",
     ["Decided quickly by the team lead", "Treated as a one-way door: written narrative and senior review",
      "Postponed until the next quarter"], 1,
     "One-way doors get written narratives and senior review. Two-way doors are made fast."),
    ("A change is classed two-way, but reversing it would take more than 8 engineer-weeks. What now?",
     ["Nothing, the class stands", "It is reclassified as one-way", "It is cancelled"], 1,
     "The governance standard on doors says to reclassify as one-way above 8 engineer-weeks or coordinated change in more than two other teams. That figure is a proposal until Cubic approves it."),
    ("What decides when to slow feature work for reliability?",
     ["The most senior opinion in the room", "The error budget", "The release calendar"], 1,
     "The observability tenet: let the error budget, not opinion, decide."),
    ("What makes a Bar Raiser effective?",
     ["Being the manager of the team under review", "Being an independent, trained reviewer applying the same bar to everyone",
      "Blocking launches that are late"], 1,
     "Independence from the team's reporting line and project is a Must in the governance standards."),
]

LOOP = [
    ("Write it down", "A standard states what, why, and how it is checked."),
    ("Automate the check", "Pipeline gate, cloud policy or a review step."),
    ("Review the big ones", "Bar Raisers and the ARC look at one-way doors."),
    ("Measure", "Adoption and delivery metrics, defined once."),
    ("Improve", "Retire what does not earn its place. Raise the bar."),
]

ANATOMY = [
    ("Page", "The page the rule lives on, so you can read the reasoning behind it."),
    ("Level", "Must, Should or May: how strict the rule is."),
    ("Statement", "What we do, in one testable sentence."),
    ("Verified by", "How it is checked: a mechanism, not a reminder."),
]


def _icon(name: str) -> str:
    return (f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def _clip(s: str, n: int = 190) -> str:
    s = re.sub(r"[`*]", "", s)
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "..."


def _section_stats(s):
    return len(s.children), sum(D.facts(c)["n_rules"] for c in s.children)


def hero_map(colors: list) -> str:
    cx, cy, r = 240, 215, 150
    parts = ['<svg class="ln-map" viewBox="0 0 480 430" role="img" '
             'aria-label="Standards connect practices, design, reliability, cloud, governance and AI">']
    nodes = []
    for i, pi in enumerate(MAP_PILLARS):
        a = -math.pi / 2 + i * 2 * math.pi / len(MAP_PILLARS)
        nodes.append((cx + r * math.cos(a), cy + r * math.sin(a), PILLARS[pi][2], colors[i]))
    for i, (x, y, _, c) in enumerate(nodes):
        parts.append(f'<path id="lk{i}" d="M{cx},{cy} L{x:.1f},{y:.1f}" stroke="{c}" stroke-opacity=".55" stroke-width="2" fill="none"/>')
        parts.append(f'<circle r="4.5" fill="#fff"><animateMotion dur="3.2s" begin="{i * 0.5}s" repeatCount="indefinite">'
                     f'<mpath href="#lk{i}"/></animateMotion></circle>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="52" class="core"/><circle cx="{cx}" cy="{cy}" r="52" class="ring"/>'
                 f'<text x="{cx}" y="{cy - 2}" text-anchor="middle" class="ct">Standards</text>'
                 f'<text x="{cx}" y="{cy + 16}" text-anchor="middle" class="cs">and governance</text>')
    for i, (x, y, label, c) in enumerate(nodes):
        parts.append(f'<g class="nd" style="animation-delay:{-i * 0.9}s"><circle cx="{x:.1f}" cy="{y:.1f}" r="35" fill="{c}"/>'
                     f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle">{esc(label)}</text></g>')
    parts.append("</svg>")
    return "".join(parts)


def render_landing(home, pages, rows, rel_link, tenet_html: str, rest_html: str, space_name: str = "", learn: bool = False) -> str:
    content = [p for p in pages if p.kind == "handbook" and not p.is_index]
    by_rel = {D.facts(p)["rel"]: p for p in content}
    sections = {D.facts(s)["section"]: s for s in home.children if s.is_index}
    others = [c for c in home.children if not c.is_index]
    n_pages = len(content)
    n_rules = len({r["id"] for r in rows})
    n_must = len({r["id"] for r in rows if r["level"] == "Must"})
    o = []

    def sec_color(key):
        return D.LENSES["sections"].get(key, {}).get("color", "#0c66e4")

    # ---- hero
    mapcolors = [sec_color(PILLARS[i][0][0]) for i in MAP_PILLARS]
    hero_html = (f'''<section class="ln-hero"><div class="ln-blob b1"></div><div class="ln-blob b2"></div>
<div class="ln-hero-in"><div class="ln-hero-l"><div class="ln-eyebrow">Enterprise engineering standards &middot; Governance &middot; AWS &middot; AI-first</div>
<h1>Plan it. Build it. <span>Ship it safely.</span></h1>
<p class="ln-sub">How engineering plans, builds, validates and launches software, with the move to AWS and an AI-first way of working built in.</p>
<div class="ln-cta"><a class="ln-btn pri" href="#flow">See how work flows</a><a class="ln-btn" href="#audience">Find your path</a></div>
<p class="ln-resume" id="ln-resume" hidden></p>
<div class="ln-stats"><div><b data-count="{n_pages}">0</b><span>pages</span></div><div><b data-count="{n_rules}">0</b><span>standards</span></div>
<div><b data-count="{n_must}">0</b><span>Must rules</span></div><div><b data-count="{len(sections)}">0</b><span>areas</span></div></div></div>
<div class="ln-hero-r">{hero_map(mapcolors)}</div></div></section>''')
    learn_head = ('<section class="ln-hero lh"><div class="ln-hero-in"><div class="ln-hero-l"><div class="ln-eyebrow">Learning hub</div>'
                  '<h1>Learn it in ten minutes</h1><p class="ln-sub">See how work flows, how AI fits in, pick your role path, and test what you learned.</p></div></div></section>')
    o.append(learn_head if learn else hero_html)

    # ---- sticky nav + strip
    nav = [("vision", "Vision")] * (not learn) + [("flow", "How work flows"), ("ai", "AI-first"), ("aws", "Azure to AWS"), ("why", "Why it matters"),
           ("audience", "Who it is for"), ("pillars", "Pillars"), ("quiz", "Quiz"), ("areas", "Browse")]
    o.append('<nav class="ln-nav" aria-label="On this page">' + "".join(f'<a href="#{i}">{esc(t)}</a>' for i, t in nav) + "</nav>")
    if not learn:
      o.append('<div class="ln-strip">' + "".join(f'<div class="rv" style="--d:{i * 90}ms"><b>{esc(t)}</b><span>{esc(d)}</span></div>'
                                                  for i, (t, d) in enumerate(STRIP)) + "</div>")

    jr = J.render_journey(home, by_rel, sections, rel_link)
    flow_ptr = ('<section id="flow" class="ln-sec"><div class="ln-h rv"><span>How work flows</span><h2>One journey, ten steps</h2>'
                '<p>Work moves from the quarterly plan to learning from what happened. The journey pages show each step, who does it, and how AI could take part.</p>'
                f'<p><a class="ln-btn pri" href="{rel_link(home, "journey/index.html")}">Open the journey</a></p></div></section>')
    o.extend([flow_ptr, jr["ai"], jr["aws"]] if learn else [jr["vision"], jr["flow"], jr["ai"], jr["aws"]])

    # ---- why
    cards = []
    for i, (ic, t, bef, aft) in enumerate(BENEFITS, 1):
        cards.append(f'''<div class="ln-card rv" style="--d:{i * 70}ms"><div class="ln-flip" tabindex="0" role="button" aria-label="{esc(t)}: show the difference">
<div class="face front"><span class="ln-ico">{_icon(ic)}</span><h3>{esc(t)}</h3><p class="bef"><i>Without it</i>{esc(bef)}</p><span class="hint">Hover or tap to flip</span></div>
<div class="face back"><span class="ln-ico on">{_icon(ic)}</span><h3>{esc(t)}</h3><p class="aft"><i>With it</i>{esc(aft)}</p></div></div></div>''')
    o.append(f'<section id="why" class="ln-sec"><div class="ln-h rv"><span>Why it matters</span><h2>What standards and governance give you</h2>'
             '<p>Not paperwork. A small set of shared decisions that remove repeat debates and make good work the default.</p></div>'
             f'<div class="ln-grid3">{"".join(cards)}</div>'
             '<blockquote class="ln-quote rv">Good intentions do not scale. Mechanisms do.<cite>Engineering Tenet 3</cite></blockquote></section>')

    # ---- audience
    tabs, panels = [], []
    for i, code in enumerate(D.ROLE_ORDER):
        r = D.LENSES["roles"][code]
        steps = []
        for x in r["path"]:
            p = by_rel.get(x)
            if p:
                steps.append(f'<li><a href="{rel_link(home, p.out)}" data-p="{esc(p.out)}">{esc(p.title)}</a></li>')
        on = " on" if i == 0 else ""
        tabs.append(f'<button type="button" class="ln-tab{on}" data-t="{code}" style="--c:{r["color"]}">{esc(r["name"])}</button>')
        panels.append(f'''<div class="ln-panel{on}" data-t="{code}" style="--c:{r["color"]}"><div class="l"><span class="role-dot">{esc(code)}</span><h3>{esc(r["name"])}</h3>
<p class="m">{esc(r["mission"])}</p><p class="g"><b>What is in it for you</b>{esc(ROLE_GAIN.get(code, ""))}</p>
<div class="ln-bar"><i data-bar="{code}"></i></div><small class="ln-pc" data-pc="{code}">0 of {len(steps)} read</small></div>
<ol class="steps">{"".join(steps)}</ol></div>''')
    o.append('<section id="audience" class="ln-sec alt"><div class="ln-h rv"><span>Who it is for</span><h2>One handbook, six ways in</h2>'
             '<p>Pick your role for a reading path. Pages you open are ticked off, so you can see how far you have come.</p></div>'
             f'<div class="ln-tabs rv" role="tablist">{"".join(tabs)}</div><div class="ln-panels rv">{"".join(panels)}</div></section>')

    # ---- pillars
    first_must = {}
    for r in rows:
        if r["level"] == "Must":
            first_must.setdefault(D.facts(r["page"])["section"], r)
    cols, dets = [], []
    for i, (keys, title, _short, why, learn) in enumerate(PILLARS):
        secs = [sections[k] for k in keys if k in sections]
        if not secs:
            continue
        color = sec_color(keys[0])
        pg = sum(_section_stats(s)[0] for s in secs)
        rl = sum(_section_stats(s)[1] for s in secs)
        links = " ".join(f'<a class="ln-go" href="{rel_link(home, s.out)}">Open {esc(s.title)} &rarr;</a>' for s in secs)
        ex = next((first_must[k] for k in keys if k in first_must), None)
        exhtml = (f'<div class="ex"><i>A rule from this pillar</i><code>{esc(ex["page"].title)}</code> {esc(_clip(ex["statement"]))}</div>' if ex else "")
        on = " on" if i == 0 else ""
        cols.append(f'<button type="button" class="ln-pillar{on}" data-i="{i}" style="--c:{color};--d:{i * 90}ms" aria-label="{esc(title)}">'
                    f'<span class="cap"></span><span class="shaft"><b>{i + 1}</b><em>{esc(title)}</em></span></button>')
        dets.append(f'<div class="ln-det{on}" data-i="{i}" style="--c:{color}"><div><h3>{i + 1}. {esc(title)}</h3>'
                    f'<p class="why"><i>Why this pillar</i>{esc(why)}</p><div class="chips"><span>{pg} pages</span><span>{rl} standards</span></div>{exhtml}</div>'
                    f'<div><i>You will learn</i><ul>{"".join(f"<li>{esc(x)}</li>" for x in learn)}</ul>{links}</div></div>')
    tenets = by_rel.get("engineering-tenets.md")
    tlink = f'<a href="{rel_link(home, tenets.out)}">Engineering Tenets</a>' if tenets else "Engineering Tenets"
    tmpl = sections.get("09-templates")
    mlink = f'<a href="{rel_link(home, tmpl.out)}">Templates</a>' if tmpl else "Templates"
    o.append(f'<section id="pillars" class="ln-sec"><div class="ln-h rv"><span>What it covers</span><h2>{len(cols)} pillars, one roof</h2>'
             '<p>Select a pillar to see why it exists, what you will learn, and one of its real rules.</p></div>'
             f'<div class="ln-temple rv"><div class="roof">Engineering excellence</div><div class="ln-pillars" style="--np:{len(cols)}">{"".join(cols)}</div>'
             f'<div class="base"><span>Foundation: {tlink}</span><span>Toolkit: {mlink}</span></div></div>'
             f'<div class="ln-dets rv">{"".join(dets)}</div></section>')

    # ---- anatomy of a standard (a real row)
    sample = next((r for r in rows if r["level"] == "Must" and r["area"] == "architecture-governance"), next((r for r in rows if r["level"] == "Must"), None))
    if sample:
        legend = "".join(f'<li class="lg" style="--i:{i}"><span>{i + 1}</span><div><b>{esc(t)}</b>{esc(d)}</div></li>'
                         for i, (t, d) in enumerate(ANATOMY))
        o.append(f'''<section id="anatomy" class="ln-sec alt"><div class="ln-h rv"><span>Inside a standard</span><h2>Every rule has the same parts</h2>
<p>This is a real rule from the handbook. Watch each part light up.</p></div>
<div class="ln-anat rv"><div class="row"><span class="part" style="--i:0"><em>1</em><code>{esc(sample["page"].title)}</code></span>
<span class="part" style="--i:1"><em>2</em><b class="lv {esc(sample["level"].lower())}">{esc(sample["level"])}</b></span>
<span class="part wide" style="--i:2"><em>3</em>{esc(_clip(sample["statement"], 260))}</span>
<span class="part wide" style="--i:3"><em>4</em><small>Verified by</small>{esc(_clip(sample["verifier"], 200))}</span></div>
<ol class="legend">{legend}</ol></div></section>''')

    # ---- loop
    steps = "".join(f'<div class="ln-step rv" style="--d:{i * 120}ms"><span>{i + 1}</span><b>{esc(t)}</b><small>{esc(d)}</small></div>'
                    for i, (t, d) in enumerate(LOOP))
    o.append(f'<section id="how" class="ln-sec"><div class="ln-h rv"><span>How it works</span><h2>A loop, not a binder</h2>'
             '<p>Every standard carries its own way of being checked, and the loop keeps the set honest.</p></div>'
             f'<div class="ln-loop">{steps}</div></section>')

    # ---- quiz
    qs = []
    for qi, (q, opts, ans, why) in enumerate(QUIZ):
        ob = "".join(f'<button type="button" data-o="{oi}">{esc(o_)}</button>' for oi, o_ in enumerate(opts))
        qs.append(f'<div class="ln-q" data-a="{ans}"{" hidden" if qi else ""}><small>Question {qi + 1} of {len(QUIZ)}</small><h3>{esc(q)}</h3>'
                  f'<div class="opts">{ob}</div><p class="fb" hidden>{esc(why)}</p><button type="button" class="ln-btn nx" hidden>'
                  f'{"Next question" if qi < len(QUIZ) - 1 else "See my score"}</button></div>')
    o.append(f'<section id="quiz" class="ln-sec alt"><div class="ln-h rv"><span>Test yourself</span><h2>{len(QUIZ)} questions, a few minutes</h2>'
             '<p>Answers come straight from the handbook. Your score stays in your browser.</p></div>'
             f'<div class="ln-quiz rv">{"".join(qs)}<div class="ln-score" hidden><h3></h3><p></p><button type="button" class="ln-btn pri again">Try again</button></div></div></section>')

    # ---- CTA band, areas, remaining handbook text
    tt = f'<a class="ln-btn pri" href="{rel_link(home, tenets.out)}">Read the Engineering Tenets</a>' if tenets else ""
    prop = next((c for c in others if "propose" in c.title.lower()), None)
    pl = f'<a class="ln-btn" href="{rel_link(home, prop.out)}">How to propose a change</a>' if prop else ""
    o.append('<section class="ln-cta-band"><div><h2>Start with the thinking behind the rules</h2>'
             '<p>Thirteen tenets explain every standard here. Ten minutes of reading saves hours of debate.</p>'
             f'<div class="ln-cta">{tt}{pl}</div></div></section>')
    items = "".join(f'<li><a href="{rel_link(home, s.out)}"><span class="n">{i}</span><span><b>{esc(s.title)}</b>'
                    f'<small>{esc(D.facts(s)["blurb"])}</small></span></a></li>' for i, s in enumerate(sections.values(), 1))
    also = ""
    if others:
        also = '<p class="also">Also start here: ' + ", ".join(f'<a href="{rel_link(home, p.out)}">{esc(p.title)}</a>' for p in others) + ".</p>"
    o.append(f'<section id="areas" class="ln-sec"><div class="ln-h"><span>Browse</span><h2>All areas</h2></div><ol class="areas">{items}</ol>{also}</section>')
    if rest_html:
        o.append(f'<section class="ln-sec alt"><div class="wiki">{rest_html}</div></section>')
    return f'<div class="landing" data-total="{n_pages}">' + "\n".join(o) + "</div>"


CSS = r"""
body.home main{padding:0}body.home .content{max-width:none;margin:0}body.home .breadcrumbs{display:none}body.home .cols{display:block}body.home .wiki{max-width:none}body.home .landing{width:100%}
.landing{color:var(--ink)}
.ln-sec{padding:84px max(28px,6vw);max-width:1280px;margin:0 auto}.ln-sec.alt{background:var(--bg);max-width:none}
.ln-sec.alt>*{max-width:1280px;margin-left:auto;margin-right:auto}
.ln-h{text-align:center;max-width:720px;margin:0 auto 44px}.ln-h span{font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--acc)}
.ln-h h2{font-size:38px;line-height:1.15;margin:10px 0 12px;letter-spacing:-.02em;color:var(--navy)}.ln-h p{color:var(--mut);margin:0;font-size:18px}
.ln-hero{position:relative;overflow:hidden;background:linear-gradient(135deg,var(--hero-a),var(--hero-b));color:#fff;padding:72px max(28px,6vw) 72px}
.ln-hero-in{position:relative;max-width:1280px;margin:0 auto;z-index:1;display:grid;grid-template-columns:1.15fr .85fr;gap:30px;align-items:center}
.ln-blob{position:absolute;border-radius:50%;filter:blur(70px);opacity:.3;animation:float 14s ease-in-out infinite}
.ln-blob.b1{width:460px;height:460px;background:var(--acc);right:-100px;top:-140px}.ln-blob.b2{width:360px;height:360px;background:var(--hl);opacity:.14;left:-80px;bottom:-160px;animation-delay:-6s}
@keyframes float{50%{transform:translate(30px,24px) scale(1.08)}}
.ln-eyebrow{font-size:13px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--hl)}
.ln-hero h1{font-size:56px;line-height:1.08;letter-spacing:-.03em;margin:14px 0 18px}.ln-hero h1 span{color:var(--hl)}
.ln-sub{font-size:20px;line-height:1.55;color:#dbe7fb;max-width:36em;margin:0 0 28px}
.ln-cta{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.ln-btn{display:inline-block;border:1.5px solid rgba(255,255,255,.6);color:#fff;border-radius:var(--btn-r);padding:12px 24px;font-weight:700;font-size:15px;background:transparent;cursor:pointer;transition:transform .15s,background .15s,filter .15s}
.ln-btn:hover{text-decoration:none;transform:translateY(-2px);background:rgba(255,255,255,.14)}.ln-btn.pri{background:var(--hl);color:var(--navy);border-color:var(--hl)}.ln-btn.pri:hover{filter:brightness(1.07);background:var(--hl)}
.ln-resume{font-size:14px;color:#cfe1ff;margin:14px 0 0}.ln-resume a{color:#fff;text-decoration:underline}
.ln-stats{display:flex;flex-wrap:wrap;gap:12px 48px;margin-top:40px;padding-top:26px;border-top:1px solid rgba(255,255,255,.18)}
.ln-stats b{display:block;font-size:42px;line-height:1;font-variant-numeric:tabular-nums}.ln-stats span{font-size:12px;color:#b3d4ff;text-transform:uppercase;letter-spacing:.1em}
.ln-map{width:100%;height:auto;max-height:470px;overflow:visible}
.ln-map .core{fill:#fff}.ln-map .ring{fill:none;stroke:var(--hl);stroke-width:3;transform-origin:240px 215px;animation:ping 2.8s ease-out infinite}
@keyframes ping{from{transform:scale(1);opacity:.9}to{transform:scale(1.6);opacity:0}}
.ln-map .ct{font:700 17px sans-serif;fill:var(--navy)}.ln-map .cs{font:500 11px sans-serif;fill:#5f6b7a}
.ln-map .nd{animation:bob 5s ease-in-out infinite}.ln-map .nd text{font:700 11.5px sans-serif;fill:#fff}
@keyframes bob{50%{transform:translateY(-7px)}}
.ln-nav{position:sticky;top:52px;z-index:20;display:flex;gap:4px;justify-content:center;flex-wrap:wrap;background:rgba(255,255,255,.94);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);padding:8px 16px}
.ln-nav a{padding:7px 14px;border-radius:99px;color:#414d5c;font-weight:600;font-size:14px}.ln-nav a:hover{background:var(--bg);text-decoration:none}.ln-nav a.on{background:var(--navy);color:#fff}
.ln-strip{display:grid;grid-template-columns:repeat(3,1fr);gap:0;max-width:1280px;margin:0 auto;padding:44px max(28px,6vw) 0}
.ln-strip div{padding:6px 28px;border-left:3px solid var(--hl)}.ln-strip b{display:block;font-size:19px;color:var(--navy)}.ln-strip span{color:var(--mut);font-size:15px}
.rv{opacity:0;transform:translateY(24px);transition:opacity .6s ease var(--d,0s),transform .6s ease var(--d,0s)}.rv.in{opacity:1;transform:none}
.ln-grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.ln-flip{perspective:1000px;position:relative;height:290px;cursor:pointer;outline-offset:4px}
.ln-flip .face{position:absolute;inset:0;border:1px solid var(--line);border-radius:16px;padding:26px 28px;background:#fff;backface-visibility:hidden;transition:transform .65s cubic-bezier(.2,.7,.2,1),box-shadow .2s;box-shadow:0 2px 6px rgba(9,30,66,.06)}
.ln-flip .back{transform:rotateY(180deg);background:linear-gradient(160deg,color-mix(in srgb,var(--acc) 8%,#fff),color-mix(in srgb,var(--hl) 14%,#fff));border-color:color-mix(in srgb,var(--acc) 35%,#fff)}
.ln-flip:hover .front,.ln-flip:focus .front,.ln-flip.flipped .front{transform:rotateY(-180deg)}.ln-flip:hover .back,.ln-flip:focus .back,.ln-flip.flipped .back{transform:rotateY(0)}
.ln-flip:hover .face{box-shadow:0 14px 34px rgba(9,30,66,.16)}
.ln-ico{display:grid;place-items:center;width:52px;height:52px;border-radius:14px;background:color-mix(in srgb,var(--acc) 12%,#fff);color:var(--acc)}.ln-ico.on{background:var(--hl);color:var(--navy)}
.ln-ico .ic{width:26px;height:26px}.ln-card:hover .ic{animation:wig .6s ease}@keyframes wig{30%{transform:scale(1.18) rotate(-6deg)}60%{transform:scale(1.08) rotate(5deg)}}
.ln-flip h3{font-size:21px;margin:16px 0 8px;line-height:1.25;color:var(--navy)}.ln-flip p{margin:0;font-size:15.5px;line-height:1.55;color:#414d5c}
.ln-flip i{display:block;font-style:normal;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;margin-bottom:4px}
.ln-flip .bef i{color:#b42318}.ln-flip .aft i{color:#067647}.ln-flip .hint{position:absolute;left:28px;bottom:16px;font-size:12px;color:var(--mut);pointer-events:none}
.ln-quote{margin:52px auto 0;max-width:760px;text-align:center;font-size:28px;line-height:1.35;font-weight:700;color:var(--navy);border:0!important;padding:0!important}
.ln-quote cite{display:block;font-size:13px;font-weight:500;color:var(--mut);font-style:normal;margin-top:8px}
.ln-tabs{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-bottom:26px}
.ln-tab{border:1.5px solid var(--line);background:#fff;border-radius:99px;padding:10px 20px;font-weight:700;font-size:15px;cursor:pointer;color:#414d5c;transition:all .2s}
.ln-tab:hover{border-color:var(--c);color:var(--c)}.ln-tab.on{background:var(--c);border-color:var(--c);color:#fff;transform:translateY(-2px);box-shadow:0 8px 18px rgba(9,30,66,.2)}
.ln-panel{display:none;grid-template-columns:1fr 1.3fr;gap:44px;background:#fff;border:1px solid var(--line);border-top:5px solid var(--c);border-radius:16px;padding:34px 38px;box-shadow:0 2px 8px rgba(9,30,66,.05)}
.ln-panel.on{display:grid;animation:pop .35s ease}@keyframes pop{from{opacity:0;transform:translateY(10px)}}
.role-dot{display:inline-grid;place-items:center;min-width:44px;height:44px;border-radius:12px;background:var(--c);color:#fff;font-weight:700;font-size:14px;padding:0 8px;margin-bottom:10px}
.ln-panel h3{font-size:27px;margin:0 0 4px;color:var(--c)}.ln-panel .m{font-size:18px;margin:0 0 16px}.ln-panel .g b{display:block;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--mut)}
.ln-bar{height:9px;background:#e8ecf2;border-radius:99px;overflow:hidden;margin:22px 0 6px}.ln-bar i{display:block;height:100%;width:0;background:var(--c);border-radius:99px;transition:width .8s ease}.ln-pc{color:var(--mut)}
.steps{margin:0;padding:0;counter-reset:s;list-style:none}.steps li{counter-increment:s;display:flex;gap:14px;align-items:center;padding:11px 0;border-bottom:1px solid var(--line)}
.steps li::before{content:counter(s);flex:none;display:grid;place-items:center;width:28px;height:28px;border-radius:50%;border:2px solid var(--c);color:var(--c);font-weight:700;font-size:13px}
.steps li.done::before{content:"\2713";background:var(--c);color:#fff}.steps li.done a{color:var(--mut)}
.ln-temple{max-width:1080px;margin:0 auto}.roof{background:var(--navy);color:#fff;text-align:center;padding:16px;font-weight:700;letter-spacing:.08em;font-size:17px;clip-path:polygon(3% 0,97% 0,100% 100%,0 100%)}
.ln-pillars{display:grid;grid-template-columns:repeat(var(--np,8),1fr);gap:10px;padding:0 12px;align-items:end;height:290px}
.ln-pillar{position:relative;border:0;background:none;padding:0;cursor:pointer;height:100%;display:flex;flex-direction:column;justify-content:flex-end;transform-origin:bottom;transform:scaleY(0);transition:transform .9s cubic-bezier(.2,.8,.2,1) var(--d)}
.ln-temple.in .ln-pillar{transform:scaleY(1)}.ln-pillar .cap{height:12px;background:var(--c);border-radius:4px 4px 0 0;margin:0 -5px}
.ln-pillar .shaft{flex:1;background:linear-gradient(90deg,color-mix(in srgb,var(--c) 82%,#fff),var(--c) 50%,color-mix(in srgb,var(--c) 82%,#000));color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:8px 2px;opacity:.5;transition:opacity .2s,filter .2s}
.ln-pillar.on .shaft,.ln-pillar:hover .shaft{opacity:1}.ln-pillar b{font-size:24px}.ln-pillar em{font-style:normal;font-size:12.5px;font-weight:700;line-height:1.2;writing-mode:vertical-rl;transform:rotate(180deg);max-height:170px}
.ln-pillar.on{filter:drop-shadow(0 8px 12px rgba(9,30,66,.32))}
.base{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;background:#dfe4ec;padding:14px 24px;font-weight:700;border-radius:0 0 10px 10px;font-size:14px}
.ln-dets{max-width:1080px;margin:28px auto 0}.ln-det{display:none;grid-template-columns:1.25fr 1fr;gap:40px;background:#fff;border:1px solid var(--line);border-left:7px solid var(--c);border-radius:12px;padding:28px 32px;box-shadow:0 2px 8px rgba(9,30,66,.05)}
.ln-det.on{display:grid;animation:pop .35s ease}.ln-det h3{margin:0 0 10px;font-size:27px;color:var(--c)}.ln-det i{display:block;font-style:normal;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mut);margin-bottom:4px}
.ln-det .why{font-size:20px;line-height:1.45;margin:0 0 14px}.ln-det .chips span{display:inline-block;background:#eef2f7;border-radius:99px;padding:3px 14px;font-size:13px;font-weight:600;margin-right:6px}
.ln-det .ex{margin-top:18px;background:var(--bg);border-left:3px solid var(--c);padding:10px 14px;border-radius:0 8px 8px 0;font-size:14.5px;line-height:1.5}.ln-det .ex code{margin-right:4px}
.ln-det ul{margin:0 0 14px;padding-left:20px}.ln-go{display:block;font-weight:700;margin-top:6px}
.ln-anat{max-width:1100px;background:#fff;border:1px solid var(--line);border-radius:16px;padding:32px 36px;box-shadow:0 8px 28px rgba(9,30,66,.08)}
.ln-anat .row{display:flex;flex-wrap:wrap;gap:12px;align-items:stretch}.part{position:relative;display:flex;align-items:center;gap:8px;border:2px solid var(--line);border-radius:12px;padding:14px 16px 14px 36px;font-size:15px;line-height:1.5;animation:spot 8s infinite;animation-delay:calc(var(--i)*2s)}
.part.wide{flex:1 1 340px;flex-wrap:wrap}.part small{width:100%;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--mut)}
.part em{position:absolute;left:-2px;top:-2px;font-style:normal;display:grid;place-items:center;width:24px;height:24px;border-radius:10px 0 10px 0;background:var(--navy);color:#fff;font-size:12px;font-weight:700}
@keyframes spot{0%,24%{border-color:var(--acc);background:color-mix(in srgb,var(--acc) 9%,#fff);box-shadow:0 0 0 5px color-mix(in srgb,var(--acc) 18%,transparent)}30%,100%{border-color:var(--line);background:#fff;box-shadow:none}}
.lv.must{color:#b42318}.lv.should{color:#8a5a00}.lv.may{color:var(--mut)}
.legend{list-style:none;margin:26px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.lg{display:flex;gap:12px;font-size:14.5px;line-height:1.5;color:#414d5c;animation:lgs 8s infinite;animation-delay:calc(var(--i)*2s);padding:6px;border-radius:10px}.lg b{display:block;color:var(--navy);font-size:16px}
.lg>span{flex:none;display:grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--navy);color:#fff;font-weight:700;font-size:13px}
@keyframes lgs{0%,24%{background:color-mix(in srgb,var(--acc) 9%,#fff)}30%,100%{background:transparent}}
.ln-loop{display:grid;grid-template-columns:repeat(5,1fr);gap:20px;position:relative;padding-top:10px}
.ln-loop::before{content:"";position:absolute;left:10%;right:10%;top:52px;height:3px;background:repeating-linear-gradient(90deg,color-mix(in srgb,var(--acc) 45%,#fff) 0 12px,transparent 12px 24px);z-index:0}
.ln-loop::after{content:"";position:absolute;top:46px;left:10%;width:15px;height:15px;border-radius:50%;background:var(--hl);box-shadow:0 0 0 4px color-mix(in srgb,var(--hl) 30%,transparent);animation:run 5s ease-in-out infinite;z-index:1}
@keyframes run{0%{left:10%}100%{left:calc(90% - 15px)}}
.ln-step{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px 16px;position:relative;z-index:1;text-align:center;box-shadow:0 2px 8px rgba(9,30,66,.05)}
.ln-step span{display:grid;place-items:center;width:44px;height:44px;margin:0 auto 12px;border-radius:50%;background:var(--navy);color:#fff;font-weight:700;font-size:18px}
.ln-step b{display:block;font-size:17px;color:var(--navy)}.ln-step small{display:block;color:var(--mut);margin-top:6px;line-height:1.5;font-size:14px}
.ln-quiz{max-width:760px;margin:0 auto;background:#fff;border:1px solid var(--line);border-radius:16px;padding:32px 36px;box-shadow:0 10px 30px rgba(9,30,66,.09)}
.ln-q small{color:var(--mut);font-weight:600}.ln-q h3{font-size:22px;margin:8px 0 16px;color:var(--navy)}.ln-q .opts{display:grid;gap:10px}
.ln-q .opts button{text-align:left;border:1.5px solid var(--line);background:#fff;border-radius:10px;padding:13px 18px;font-size:16px;cursor:pointer;transition:all .15s;color:var(--ink)}
.ln-q .opts button:hover:not(:disabled){border-color:var(--acc);background:color-mix(in srgb,var(--acc) 7%,#fff)}.ln-q .opts button.ok{border-color:#067647;background:#e7f6ee;color:#05603a;font-weight:700}
.ln-q .opts button.no{border-color:#b42318;background:#fdecea;color:#912018}.ln-q .fb{background:var(--bg);border-left:4px solid var(--acc);padding:12px 16px;margin:16px 0 0;border-radius:0 8px 8px 0}
.ln-q .nx,.ln-score .again{margin-top:16px;color:#fff;background:var(--acc);border-color:var(--acc)}.ln-q .nx:hover,.ln-score .again:hover{background:var(--acc);filter:brightness(1.1)}
.ln-score{text-align:center}.ln-score h3{font-size:34px;margin:0;color:var(--navy)}.ln-score .again{color:var(--navy);background:var(--hl);border-color:var(--hl)}
.ln-cta-band{background:linear-gradient(135deg,var(--hero-a),var(--hero-b));color:#fff;text-align:center;padding:64px 28px}.ln-cta-band h2{font-size:34px;margin:0 0 10px}.ln-cta-band p{font-size:18px;color:#dbe7fb;margin:0 0 24px}.ln-cta-band .ln-cta{justify-content:center}
body.home .areas{max-width:1280px;margin:0 auto}body.home .also{max-width:1280px;margin:18px auto 0}body.home .ln-sec .wiki{max-width:860px;margin:0 auto}
#tree a.read::after{content:"\2713";color:#067647;font-weight:700;float:right;margin-left:6px}
@media(max-width:1100px){.ln-hero-in{grid-template-columns:1fr}.ln-hero-r{max-width:420px;margin:0 auto}.legend{grid-template-columns:1fr 1fr}}
@media(max-width:980px){.ln-flip{height:270px}.ln-grid3{grid-template-columns:1fr 1fr}.ln-panel,.ln-det{grid-template-columns:1fr}.ln-loop{grid-template-columns:1fr}.ln-loop::before,.ln-loop::after{display:none}.ln-hero h1{font-size:40px}.ln-pillars{height:230px}.ln-strip{grid-template-columns:1fr;gap:14px}}
@media(max-width:640px){.ln-grid3{grid-template-columns:1fr}.ln-pillar em{font-size:10px}.ln-sec{padding:52px 18px}.legend{grid-template-columns:1fr}.ln-h h2{font-size:30px}}
@media(prefers-reduced-motion:reduce){.rv{opacity:1;transform:none;transition:none}.ln-pillar{transform:none;transition:none}.ln-blob,.ln-loop::after,.ln-map .nd,.ln-map .ring,.part,.lg{animation:none}.ln-flip .face{transition:none}}
"""

JS = r"""
(function(){
var KEY='es-read',LAST='es-last',store=window.localStorage;
function get(){try{return JSON.parse(store.getItem(KEY)||'{}')}catch(e){return{}}}
function put(o){try{store.setItem(KEY,JSON.stringify(o))}catch(e){}}
var S=window.SITE,root=document.body.dataset.root,here=null;
if(S){S.nodes.forEach(function(n){if(location.pathname.slice(-n.path.length)===n.path&&(!here||n.path.length>here.path.length))here=n});}
var isHome=document.body.classList.contains('home'),read=get();
if(here&&!isHome){read[here.path]=1;put(read);try{store.setItem(LAST,JSON.stringify({p:here.path,t:here.title}))}catch(e){}}
document.querySelectorAll('#tree a').forEach(function(a){S&&S.nodes.forEach(function(n){if(read[n.path]&&a.href.slice(-n.path.length)===n.path)a.classList.add('read')})});
var L=document.querySelector('.landing');if(!L)return;
document.querySelectorAll('.ln-panel').forEach(function(p){var lis=p.querySelectorAll('.steps li'),d=0;
 lis.forEach(function(li){var a=li.querySelector('a');if(a&&read[a.dataset.p]){li.classList.add('done');d++}});
 p.querySelector('[data-pc]').textContent=d+' of '+lis.length+' read';p.querySelector('[data-bar]').style.width=(lis.length?d/lis.length*100:0)+'%'});
try{var last=JSON.parse(store.getItem(LAST)||'null'),r=document.getElementById('ln-resume');
 if(last){r.hidden=false;r.innerHTML='Continue where you left off: <a href="'+root+last.p+'">'+last.t.replace(/[<&]/g,'')+'</a>'}}catch(e){}
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function count(el){var n=+el.dataset.count;if(reduce){el.textContent=n;return}var t0=null;(function f(t){t0=t0||t;var k=Math.min(1,(t-t0)/1200);el.textContent=Math.round(n*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(f)})(performance.now())}
var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.15}):null;
document.querySelectorAll('.rv').forEach(function(el){io?io.observe(el):el.classList.add('in')});
document.querySelectorAll('[data-count]').forEach(count);
var navs=[].slice.call(document.querySelectorAll('.ln-nav a'));
if('IntersectionObserver' in window&&navs.length){var so=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){navs.forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id)})}})},{rootMargin:'-45% 0px -50% 0px'});
 navs.forEach(function(a){var el=document.getElementById(a.getAttribute('href').slice(1));if(el)so.observe(el)})}
document.querySelectorAll('.ln-flip').forEach(function(f){f.onclick=function(){f.classList.toggle('flipped')};f.onkeydown=function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();f.classList.toggle('flipped')}}});
document.querySelectorAll('.ln-tab').forEach(function(t){t.onclick=function(){document.querySelectorAll('.ln-tab,.ln-panel').forEach(function(x){x.classList.toggle('on',x.dataset.t===t.dataset.t)})}});
document.querySelectorAll('.ln-pillar').forEach(function(p){function go(){document.querySelectorAll('.ln-pillar,.ln-det').forEach(function(x){x.classList.toggle('on',x.dataset.i===p.dataset.i)})}p.onclick=go;p.onmouseenter=go;p.onfocus=go});
var qs=[].slice.call(document.querySelectorAll('.ln-q')),score=0,sc=document.querySelector('.ln-score');
qs.forEach(function(q,i){var ans=+q.dataset.a,fb=q.querySelector('.fb'),nx=q.querySelector('.nx');
 q.querySelectorAll('.opts button').forEach(function(b){b.onclick=function(){if(q.dataset.done)return;q.dataset.done=1;var ok=+b.dataset.o===ans;if(ok)score++;
  q.querySelectorAll('.opts button').forEach(function(x){x.disabled=true;if(+x.dataset.o===ans)x.classList.add('ok')});if(!ok)b.classList.add('no');fb.hidden=false;nx.hidden=false}});
 nx.onclick=function(){q.hidden=true;if(i<qs.length-1){qs[i+1].hidden=false}else{sc.hidden=false;sc.querySelector('h3').textContent=score+' of '+qs.length;
  sc.querySelector('p').textContent=score===qs.length?'Full marks. You are ready to review designs.':score>=4?'Solid. Revisit the Engineering Tenets for the rest.':'Start with Engineering Tenets, then take the quiz again.'}}});
sc.querySelector('.again').onclick=function(){score=0;sc.hidden=true;qs.forEach(function(q,i){delete q.dataset.done;q.hidden=i>0;q.querySelector('.fb').hidden=true;q.querySelector('.nx').hidden=true;
 q.querySelectorAll('.opts button').forEach(function(b){b.disabled=false;b.className=''})})};
})();
"""
