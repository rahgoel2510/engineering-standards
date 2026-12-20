"""Animated landing page and learning layer for the local site.

Copy here is written from the handbook's own tenets (pages/engineering-tenets.md and the section indexes).
Numbers (pages, rules) are computed from the pages, never typed in. Progress is kept in the reader's browser only.
"""
from __future__ import annotations

import html
import json

import site_design as D

esc = html.escape

BENEFITS = [
    ("Decide once, move faster", "Every team re-debates the same questions: how to review, how to deploy, how to tag.",
     "Shared defaults settle them once. Teams spend their time on the customer problem."),
    ("Safer change", "Launches rely on whoever remembers the rollback plan.",
     "Readiness reviews, deployment gates and rollback standards catch problems before customers do."),
    ("Consistent quality as we grow", "Quality depends on which team you land on and who reviews.",
     "Independent Bar Raisers apply the same bar to every high-impact design, whoever owns it."),
    ("Guardrails, not reminders", "\"Please remember to tag resources\" is an intention, and intentions fade.",
     "A tag policy plus a deny rule is a mechanism. The secure path becomes the easy path."),
    ("Decisions that last", "The reason behind a choice leaves with the person who made it.",
     "Door classification and ADRs keep the reasoning, so decisions are revisited on evidence, not preference."),
    ("Progress you can see", "Reporting is opinion, collected late.",
     "Scorecards, DORA and SPACE give teams and leaders the same numbers, with definitions that do not drift."),
]

ROLE_GAIN = {
    "SDE": "A clear definition of done, and fewer surprises at review and in production.",
    "SA": "A reference bar for designs, with worked examples to measure against.",
    "PE": "A way to spend senior attention on the decisions that are hard to reverse.",
    "SRE": "Reliability targets, readiness gates and incident practice everyone shares.",
    "EM": "Numbers and a weekly rhythm that replace status theatre and heroics.",
    "TPM": "Reports and reviews with one format, so risk is visible early.",
}

# pillar key -> (short title, why, what you will learn)
PILLARS = [
    (["01-engineering-practices"], "Engineering Practices",
     "A feature is not done until it can be operated.",
     ["Code review and testing", "CI/CD deployment safety", "SLOs and on-call"]),
    (["02-system-design"], "System Design",
     "The costliest mistakes are made in the first design, and are paid for later.",
     ["Estimation and architecture styles", "APIs, data and consistency", "Multi-tenancy and zero trust"]),
    (["03-scaling-and-reliability"], "Scaling and Reliability",
     "Everything fails. We design so failure is contained, detected and recovered.",
     ["Load balancing and caching", "Resilience patterns", "Availability and DR"]),
    (["04-aws-cloud-enforcement", "10-azure-cloud-enforcement"], "Cloud Enforcement",
     "Asking people to remember is not a control. A guardrail is.",
     ["Accounts and subscriptions", "Preventive and detective guardrails", "Tagging and cost"]),
    (["05-reference-architectures"], "Reference Architectures",
     "A worked design teaches the bar faster than a rule does.",
     ["Payments ledger, feed, search", "Notifications and rate limiting", "Used as the design review benchmark"]),
    (["06-architecture-governance"], "Architecture Governance",
     "Decide reversible things fast and irreversible things carefully.",
     ["One-way and two-way doors", "Design review and Bar Raising", "ADRs, tech radar, migrations"]),
    (["07-ai-engineering"], "AI Engineering",
     "AI speeds delivery only when it runs inside the same guardrails as everything else.",
     ["AI-SDLC and adoption policy", "LLM application engineering", "Agent guardrails and pilots"]),
    (["08-operating-rhythm-and-metrics"], "Metrics and Rhythm",
     "We measure what we claim, so the numbers must mean the same thing everywhere.",
     ["Weekly and bi-weekly reporting", "DORA, SPACE, DevEx, GQM", "Scorecards and the ARC"]),
]

QUIZ = [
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
     "STD-GOV-005 says to reclassify as one-way above 8 engineer-weeks or coordinated change in more than two other teams."),
    ("What decides when to slow feature work for reliability?",
     ["The most senior opinion in the room", "The error budget", "The release calendar"], 1,
     "The observability tenet: let the error budget, not opinion, decide."),
    ("What makes a Bar Raiser effective?",
     ["Being the manager of the team under review", "Being an independent, trained reviewer applying the same bar to everyone",
      "Blocking launches that are late"], 1,
     "Independence from the team's reporting line and project is a Must (STD-GOV-023)."),
]

LOOP = [
    ("Write it down", "A standard states what, why, and how it is checked."),
    ("Automate the check", "Pipeline gate, cloud policy or a review step."),
    ("Review the big ones", "Bar Raisers and the ARC look at one-way doors."),
    ("Measure", "Adoption and delivery metrics, defined once."),
    ("Improve", "Retire what does not earn its place. Raise the bar."),
]


def _section_stats(s):
    pages = [c for c in s.children]
    rules = sum(D.facts(c)["n_rules"] for c in pages)
    return len(pages), rules


def render_landing(home, pages, rows, rel_link, tenet_html: str, rest_html: str, space_name: str = "") -> str:
    content = [p for p in pages if p.kind == "handbook" and not p.is_index]
    by_rel = {D.facts(p)["rel"]: p for p in content}
    sections = {D.facts(s)["section"]: s for s in home.children if s.is_index}
    others = [c for c in home.children if not c.is_index]
    n_pages = len(content)
    n_rules = len({r["id"] for r in rows})
    n_must = len({r["id"] for r in rows if r["level"] == "Must"})
    n_sections = len(sections)
    o = []

    # ---- hero
    o.append(f'''<section class="ln-hero"><div class="ln-blob b1"></div><div class="ln-blob b2"></div>
<div class="ln-hero-in"><div class="ln-eyebrow">Engineering standards and governance</div>
<h1>Build it right. <span>Run it well.</span> Learn it once.</h1>
<p class="ln-sub">{esc(D.facts(home)["blurb"])}</p>
<div class="ln-cta"><a class="ln-btn pri" href="#why">Take the 5-minute tour</a><a class="ln-btn" href="#audience">Find your path</a>
<span class="ln-resume" id="ln-resume" hidden></span></div>
<div class="ln-stats"><div><b data-count="{n_pages}">0</b><span>pages</span></div><div><b data-count="{n_rules}">0</b><span>standards</span></div>
<div><b data-count="{n_must}">0</b><span>Must rules</span></div><div><b data-count="{n_sections}">0</b><span>areas</span></div></div></div></section>''')

    # ---- why
    cards = []
    for i, (t, bef, aft) in enumerate(BENEFITS, 1):
        cards.append(f'''<div class="ln-card rv" style="--d:{i * 70}ms"><div class="ln-flip" tabindex="0" role="button" aria-label="{esc(t)}: show before and after">
<div class="face front"><span class="ln-num">{i}</span><h3>{esc(t)}</h3><p class="bef"><i>Without it</i>{esc(bef)}</p><span class="hint">Hover or tap to see the difference</span></div>
<div class="face back"><span class="ln-num">{i}</span><h3>{esc(t)}</h3><p class="aft"><i>With it</i>{esc(aft)}</p></div></div></div>''')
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
        panels.append(f'''<div class="ln-panel{on}" data-t="{code}" style="--c:{r["color"]}"><div class="l"><h3>{esc(r["name"])}</h3>
<p class="m">{esc(r["mission"])}</p><p class="g"><b>What is in it for you</b>{esc(ROLE_GAIN.get(code, ""))}</p>
<div class="ln-bar"><i data-bar="{code}"></i></div><small class="ln-pc" data-pc="{code}">0 of {len(steps)} read</small></div>
<ol class="steps">{"".join(steps)}</ol></div>''')
    o.append('<section id="audience" class="ln-sec alt"><div class="ln-h rv"><span>Who it is for</span><h2>One handbook, six ways in</h2>'
             '<p>Pick your role for a reading path. Pages you open are ticked off, so you can see how far you have come.</p></div>'
             f'<div class="ln-tabs rv" role="tablist">{"".join(tabs)}</div><div class="ln-panels rv">{"".join(panels)}</div></section>')

    # ---- pillars
    cols, dets = [], []
    for i, (keys, title, why, learn) in enumerate(PILLARS):
        secs = [sections[k] for k in keys if k in sections]
        if not secs:
            continue
        color = D.LENSES["sections"].get(keys[0], {}).get("color", "#0c66e4")
        pg = sum(_section_stats(s)[0] for s in secs)
        rl = sum(_section_stats(s)[1] for s in secs)
        links = " ".join(f'<a class="ln-go" href="{rel_link(home, s.out)}">Open {esc(s.title)} &rarr;</a>' for s in secs)
        on = " on" if i == 0 else ""
        cols.append(f'<button type="button" class="ln-pillar{on}" data-i="{i}" style="--c:{color};--d:{i * 90}ms" aria-label="{esc(title)}">'
                    f'<span class="cap"></span><span class="shaft"><b>{i + 1}</b><em>{esc(title)}</em></span></button>')
        dets.append(f'<div class="ln-det{on}" data-i="{i}" style="--c:{color}"><div><h3>{i + 1}. {esc(title)}</h3>'
                    f'<p class="why"><i>Why this pillar</i>{esc(why)}</p><div class="chips"><span>{pg} pages</span><span>{rl} standards</span></div></div>'
                    f'<div><i>You will learn</i><ul>{"".join(f"<li>{esc(x)}</li>" for x in learn)}</ul>{links}</div></div>')
    tenets = by_rel.get("engineering-tenets.md")
    tlink = f'<a href="{rel_link(home, tenets.out)}">Engineering Tenets</a>' if tenets else "Engineering Tenets"
    tmpl = sections.get("09-templates")
    mlink = f'<a href="{rel_link(home, tmpl.out)}">Templates</a>' if tmpl else "Templates"
    o.append('<section id="pillars" class="ln-sec"><div class="ln-h rv"><span>What it covers</span><h2>Eight pillars, one roof</h2>'
             '<p>Select a pillar to see why it exists and what you will learn from it.</p></div>'
             f'<div class="ln-temple rv"><div class="roof">Engineering excellence</div><div class="ln-pillars">{"".join(cols)}</div>'
             f'<div class="base"><span>Foundation: {tlink}</span><span>Toolkit: {mlink}</span></div></div>'
             f'<div class="ln-dets rv">{"".join(dets)}</div></section>')

    # ---- loop
    steps = "".join(f'<div class="ln-step rv" style="--d:{i * 120}ms"><span>{i + 1}</span><b>{esc(t)}</b><small>{esc(d)}</small></div>'
                    for i, (t, d) in enumerate(LOOP))
    o.append(f'<section id="how" class="ln-sec alt"><div class="ln-h rv"><span>How it works</span><h2>A loop, not a binder</h2>'
             '<p>Every standard carries its own way of being checked, and the loop keeps the set honest.</p></div>'
             f'<div class="ln-loop">{steps}<div class="ln-flow" aria-hidden="true"></div></div></section>')

    # ---- quiz
    qs = []
    for qi, (q, opts, ans, why) in enumerate(QUIZ):
        ob = "".join(f'<button type="button" data-o="{oi}">{esc(o_)}</button>' for oi, o_ in enumerate(opts))
        qs.append(f'<div class="ln-q" data-a="{ans}"{" hidden" if qi else ""}><small>Question {qi + 1} of {len(QUIZ)}</small><h3>{esc(q)}</h3>'
                  f'<div class="opts">{ob}</div><p class="fb" hidden>{esc(why)}</p><button type="button" class="ln-btn nx" hidden>'
                  f'{"Next question" if qi < len(QUIZ) - 1 else "See my score"}</button></div>')
    o.append('<section id="quiz" class="ln-sec"><div class="ln-h rv"><span>Test yourself</span><h2>Six questions, two minutes</h2>'
             '<p>Answers come straight from the handbook. Your score stays in your browser.</p></div>'
             f'<div class="ln-quiz rv">{"".join(qs)}<div class="ln-score" hidden><h3></h3><p></p><button type="button" class="ln-btn pri again">Try again</button></div></div></section>')

    # ---- areas (kept for orientation) + remaining handbook text
    items = "".join(f'<li><a href="{rel_link(home, s.out)}"><span class="n">{i}</span><span><b>{esc(s.title)}</b>'
                    f'<small>{esc(D.facts(s)["blurb"])}</small></span></a></li>' for i, s in enumerate(sections.values(), 1))
    also = ""
    if others:
        also = '<p class="also">Also start here: ' + ", ".join(f'<a href="{rel_link(home, p.out)}">{esc(p.title)}</a>' for p in others) + ".</p>"
    o.append(f'<section id="areas" class="ln-sec alt"><div class="ln-h"><span>Browse</span><h2>All areas</h2></div><ol class="areas">{items}</ol>{also}</section>')
    if rest_html:
        o.append(f'<section class="ln-sec"><div class="wiki">{rest_html}</div></section>')
    return f'<div class="landing" data-total="{n_pages}">' + "\n".join(o) + "</div>"


CSS = r"""
body.home main{padding:0}body.home .content{max-width:none;margin:0}body.home .breadcrumbs{display:none}body.home .cols{display:block}body.home .wiki{max-width:none}body.home .landing{width:100%}
.landing{color:var(--ink)}
.ln-sec{padding:72px max(28px,6vw);max-width:1240px;margin:0 auto}.ln-sec.alt{background:#f6f8fb;max-width:none}
.ln-sec.alt>*{max-width:1240px;margin-left:auto;margin-right:auto}
.ln-h{text-align:center;max-width:680px;margin:0 auto 38px}.ln-h span{font-size:13px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--acc)}
.ln-h h2{font-size:34px;line-height:1.2;margin:8px 0 10px;letter-spacing:-.02em}.ln-h p{color:var(--mut);margin:0;font-size:17px}
.ln-hero{position:relative;overflow:hidden;background:linear-gradient(135deg,var(--hero-a),var(--hero-b));color:#fff;padding:84px max(28px,6vw) 64px}
.ln-hero-in{position:relative;max-width:1100px;margin:0 auto;z-index:1}
.ln-blob{position:absolute;border-radius:50%;filter:blur(60px);opacity:.35;animation:float 14s ease-in-out infinite}
.ln-blob.b1{width:420px;height:420px;background:#4c9aff;right:-80px;top:-120px}.ln-blob.b2{width:340px;height:340px;background:#6554c0;left:-60px;bottom:-140px;animation-delay:-6s}
@keyframes float{50%{transform:translate(30px,24px) scale(1.08)}}
.ln-eyebrow{font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#b3d4ff}
.ln-hero h1{font-size:52px;line-height:1.1;letter-spacing:-.03em;margin:12px 0 16px;max-width:19em}.ln-hero h1 span{color:var(--hl)}
.ln-sub{font-size:20px;line-height:1.55;color:#dbe7fb;max-width:46em;margin:0 0 26px}
.ln-cta{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.ln-btn{display:inline-block;border:1.5px solid rgba(255,255,255,.55);color:#fff;border-radius:var(--btn-r);padding:11px 20px;font-weight:600;font-size:15px;background:transparent;cursor:pointer;transition:transform .15s,background .15s}
.ln-btn:hover{text-decoration:none;transform:translateY(-2px);background:rgba(255,255,255,.12)}.ln-btn.pri{background:var(--hl);color:var(--navy);border-color:var(--hl)}.ln-btn.pri:hover{filter:brightness(1.07)}
.ln-resume a{color:#fff;text-decoration:underline}.ln-resume{font-size:14px;color:#cfe1ff}
.ln-stats{display:flex;flex-wrap:wrap;gap:12px 44px;margin-top:40px}.ln-stats b{display:block;font-size:40px;line-height:1;font-variant-numeric:tabular-nums}.ln-stats span{font-size:13px;color:#b3d4ff;text-transform:uppercase;letter-spacing:.08em}
.rv{opacity:0;transform:translateY(22px);transition:opacity .6s ease var(--d,0s),transform .6s ease var(--d,0s)}.rv.in{opacity:1;transform:none}
.ln-grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.ln-flip{perspective:900px;position:relative;height:270px;cursor:pointer;outline-offset:4px}
.ln-flip .face{position:absolute;inset:0;border:1px solid var(--line);border-radius:12px;padding:20px 22px;background:#fff;backface-visibility:hidden;transition:transform .6s cubic-bezier(.2,.7,.2,1),box-shadow .2s;box-shadow:0 1px 2px rgba(9,30,66,.06)}
.ln-flip .back{transform:rotateY(180deg);background:linear-gradient(160deg,#eaf3ff,#f4fbf7);border-color:#b3d4ff}
.ln-flip:hover .front,.ln-flip:focus .front,.ln-flip.flipped .front{transform:rotateY(-180deg)}.ln-flip:hover .back,.ln-flip:focus .back,.ln-flip.flipped .back{transform:rotateY(0)}
.ln-flip:hover .face{box-shadow:0 10px 28px rgba(9,30,66,.14)}
.ln-num{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--navy);color:#fff;font-weight:700;font-size:14px}
.ln-flip h3{font-size:19px;margin:10px 0 6px;line-height:1.25}.ln-flip p{margin:0;font-size:15px;line-height:1.55;color:#414d5c}.ln-flip i{display:block;font-style:normal;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;margin-bottom:3px}
.ln-flip .bef i{color:#b42318}.ln-flip .aft i{color:#067647}.ln-flip .hint{position:absolute;left:22px;bottom:14px;pointer-events:none;font-size:12px;color:var(--mut)}
.ln-quote{border:0!important;padding:0!important;margin:44px auto 0;max-width:720px;text-align:center;font-size:24px;line-height:1.4;font-weight:600;color:var(--navy)}.ln-quote cite{display:block;font-size:13px;font-weight:500;color:var(--mut);font-style:normal;margin-top:6px}
.ln-tabs{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-bottom:22px}
.ln-tab{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 18px;font-weight:600;font-size:15px;cursor:pointer;color:#414d5c;transition:all .2s}
.ln-tab:hover{border-color:var(--c);color:var(--c)}.ln-tab.on{background:var(--c);border-color:var(--c);color:#fff;transform:translateY(-2px);box-shadow:0 6px 16px rgba(9,30,66,.18)}
.ln-panel{display:none;grid-template-columns:1fr 1.3fr;gap:36px;background:#fff;border:1px solid var(--line);border-top:4px solid var(--c);border-radius:12px;padding:28px 32px}
.ln-panel.on{display:grid;animation:pop .35s ease}@keyframes pop{from{opacity:0;transform:translateY(10px)}}
.ln-panel h3{font-size:24px;margin:0 0 4px;color:var(--c)}.ln-panel .m{font-size:17px;margin:0 0 14px}.ln-panel .g b{display:block;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--mut)}
.ln-bar{height:8px;background:#e8ecf2;border-radius:99px;overflow:hidden;margin:18px 0 4px}.ln-bar i{display:block;height:100%;width:0;background:var(--c);border-radius:99px;transition:width .8s ease}.ln-pc{color:var(--mut)}
.steps{margin:0;padding:0;counter-reset:s;list-style:none}.steps li{counter-increment:s;display:flex;gap:12px;align-items:center;padding:9px 0;border-bottom:1px solid var(--line)}
.steps li::before{content:counter(s);flex:none;display:grid;place-items:center;width:26px;height:26px;border-radius:50%;border:2px solid var(--c);color:var(--c);font-weight:700;font-size:13px}
.steps li.done::before{content:"\2713";background:var(--c);color:#fff}.steps li.done a{color:var(--mut)}
.ln-temple{max-width:1000px;margin:0 auto}.roof{background:var(--navy);color:#fff;text-align:center;padding:14px;font-weight:700;letter-spacing:.06em;clip-path:polygon(4% 0,96% 0,100% 100%,0 100%)}
.ln-pillars{display:grid;grid-template-columns:repeat(8,1fr);gap:8px;padding:0 10px;align-items:end;height:250px}
.ln-pillar{position:relative;border:0;background:none;padding:0;cursor:pointer;height:100%;display:flex;flex-direction:column;justify-content:flex-end;transform-origin:bottom;transform:scaleY(0);transition:transform .8s cubic-bezier(.2,.8,.2,1) var(--d)}
.ln-temple.in .ln-pillar{transform:scaleY(1)}
.ln-pillar .cap{height:10px;background:var(--c);border-radius:3px 3px 0 0;margin:0 -4px}
.ln-pillar .shaft{flex:1;background:linear-gradient(90deg,color-mix(in srgb,var(--c) 85%,#fff),var(--c) 50%,color-mix(in srgb,var(--c) 85%,#000));color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:6px 2px;opacity:.55;transition:opacity .2s,filter .2s}
.ln-pillar.on .shaft,.ln-pillar:hover .shaft{opacity:1}.ln-pillar b{font-size:22px}.ln-pillar em{font-style:normal;font-size:12px;font-weight:600;line-height:1.2;text-align:center;writing-mode:vertical-rl;transform:rotate(180deg);max-height:150px}
.ln-pillar.on{filter:drop-shadow(0 6px 10px rgba(9,30,66,.3))}
.base{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;background:#dfe4ec;padding:12px 22px;font-weight:600;border-radius:0 0 8px 8px;font-size:14px}
.ln-dets{max-width:1000px;margin:26px auto 0}.ln-det{display:none;grid-template-columns:1.2fr 1fr;gap:32px;background:#fff;border:1px solid var(--line);border-left:6px solid var(--c);border-radius:10px;padding:24px 28px}
.ln-det.on{display:grid;animation:pop .35s ease}.ln-det h3{margin:0 0 8px;font-size:24px;color:var(--c)}.ln-det i{display:block;font-style:normal;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--mut);margin-bottom:4px}
.ln-det .why{font-size:19px;line-height:1.45;margin:0 0 12px}.ln-det .chips span{display:inline-block;background:#eef2f7;border-radius:99px;padding:2px 12px;font-size:13px;margin-right:6px}
.ln-det ul{margin:0 0 12px;padding-left:20px}.ln-go{display:block;font-weight:600;margin-top:4px}
.ln-loop{display:grid;grid-template-columns:repeat(5,1fr);gap:18px;position:relative}
.ln-step{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px;position:relative;z-index:1;text-align:center}
.ln-step span{display:grid;place-items:center;width:40px;height:40px;margin:0 auto 10px;border-radius:50%;background:var(--acc);color:#fff;font-weight:700;font-size:17px}
.ln-step b{display:block;font-size:16px}.ln-step small{display:block;color:var(--mut);margin-top:4px;line-height:1.45;font-size:13.5px}
.ln-flow{position:absolute;left:8%;right:8%;top:38px;height:0;border-top:3px dashed #8fb8f0;z-index:0;animation:dash 1.2s linear infinite;background:none}
@keyframes dash{to{background-position:24px 0}}
.ln-flow{background-image:linear-gradient(90deg,#fff 50%,transparent 50%);background-size:24px 3px;background-repeat:repeat-x;border:0;height:3px;top:58px;opacity:.0}
.ln-loop::before{content:"";position:absolute;left:8%;right:8%;top:58px;height:3px;background:repeating-linear-gradient(90deg,#8fb8f0 0 12px,transparent 12px 24px);background-size:24px 3px;animation:dash 1s linear infinite;z-index:0}
.ln-quiz{max-width:720px;margin:0 auto;background:#fff;border:1px solid var(--line);border-radius:12px;padding:28px 32px;box-shadow:0 8px 24px rgba(9,30,66,.08)}
.ln-q small{color:var(--mut);font-weight:600}.ln-q h3{font-size:21px;margin:6px 0 14px}.ln-q .opts{display:grid;gap:10px}
.ln-q .opts button{text-align:left;border:1.5px solid var(--line);background:#fff;border-radius:8px;padding:12px 16px;font-size:16px;cursor:pointer;transition:all .15s}
.ln-q .opts button:hover:not(:disabled){border-color:var(--acc);background:#f2f8ff}.ln-q .opts button.ok{border-color:#067647;background:#e7f6ee;color:#05603a;font-weight:600}
.ln-q .opts button.no{border-color:#b42318;background:#fdecea;color:#912018}.ln-q .fb{background:#f6f8fb;border-left:4px solid var(--acc);padding:10px 14px;margin:14px 0 0;border-radius:0 6px 6px 0}
.ln-q .nx,.ln-score .again{margin-top:14px;color:#fff;background:var(--acc);border-color:var(--acc)}.ln-score .again:hover,.ln-q .nx:hover{background:var(--acc)}.ln-score{text-align:center}.ln-score h3{font-size:30px;margin:0}.ln-score .again{border-color:var(--acc)}
body.home .areas{max-width:1240px;margin:0 auto}body.home .also{max-width:1240px;margin:18px auto 0}body.home .ln-sec .wiki{max-width:820px;margin:0 auto}
#tree a.read::after{content:"\2713";color:#067647;font-weight:700;float:right;margin-left:6px}
@media(max-width:980px){.ln-flip{height:250px}.ln-grid3{grid-template-columns:1fr 1fr}.ln-panel,.ln-det{grid-template-columns:1fr}.ln-loop{grid-template-columns:1fr}.ln-loop::before{display:none}.ln-hero h1{font-size:38px}.ln-pillars{height:210px}}
@media(max-width:640px){.ln-grid3{grid-template-columns:1fr}.ln-pillar em{font-size:10px}.ln-sec{padding:48px 18px}}
@media(prefers-reduced-motion:reduce){.rv{opacity:1;transform:none;transition:none}.ln-pillar{transform:none;transition:none}.ln-blob,.ln-loop::before{animation:none}.ln-flip .face{transition:none}}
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
document.querySelectorAll('#tree a').forEach(function(a){var h=a.getAttribute('href')||'';S&&S.nodes.forEach(function(n){if(read[n.path]&&a.href.slice(-n.path.length)===n.path)a.classList.add('read')})});
var L=document.querySelector('.landing');if(!L)return;
document.querySelectorAll('.ln-panel').forEach(function(p){var code=p.dataset.t,lis=p.querySelectorAll('.steps li'),d=0;
 lis.forEach(function(li){var a=li.querySelector('a');if(a&&read[a.dataset.p]){li.classList.add('done');d++}});
 p.querySelector('[data-pc]').textContent=d+' of '+lis.length+' read';p.querySelector('[data-bar]').style.width=(lis.length?d/lis.length*100:0)+'%'});
try{var last=JSON.parse(store.getItem(LAST)||'null'),r=document.getElementById('ln-resume');
 if(last){r.hidden=false;r.innerHTML='Continue where you left off: <a href="'+root+last.p+'">'+last.t.replace(/[<&]/g,'')+'</a>'}}catch(e){}
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function count(el){var n=+el.dataset.count;if(reduce){el.textContent=n;return}var t0=null;(function f(t){t0=t0||t;var k=Math.min(1,(t-t0)/1200);el.textContent=Math.round(n*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(f)})(performance.now())}
var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.15}):null;
document.querySelectorAll('.rv').forEach(function(el){io?io.observe(el):el.classList.add('in')});
document.querySelectorAll('[data-count]').forEach(count);
document.querySelectorAll('.ln-flip').forEach(function(f){f.onclick=function(){f.classList.toggle('flipped')};f.onkeydown=function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();f.classList.toggle('flipped')}}});
document.querySelectorAll('.ln-tab').forEach(function(t){t.onclick=function(){document.querySelectorAll('.ln-tab,.ln-panel').forEach(function(x){x.classList.toggle('on',x.dataset.t===t.dataset.t)})}});
document.querySelectorAll('.ln-pillar').forEach(function(p){function go(){document.querySelectorAll('.ln-pillar,.ln-det').forEach(function(x){x.classList.toggle('on',x.dataset.i===p.dataset.i)})}p.onclick=go;p.onmouseenter=go;p.onfocus=go});
var qs=[].slice.call(document.querySelectorAll('.ln-q')),qi=0,score=0,sc=document.querySelector('.ln-score');
qs.forEach(function(q,i){var ans=+q.dataset.a,fb=q.querySelector('.fb'),nx=q.querySelector('.nx');
 q.querySelectorAll('.opts button').forEach(function(b){b.onclick=function(){if(q.dataset.done)return;q.dataset.done=1;var ok=+b.dataset.o===ans;if(ok)score++;
  q.querySelectorAll('.opts button').forEach(function(x){x.disabled=true;if(+x.dataset.o===ans)x.classList.add('ok')});if(!ok)b.classList.add('no');fb.hidden=false;nx.hidden=false}});
 nx.onclick=function(){q.hidden=true;if(i<qs.length-1){qs[i+1].hidden=false}else{sc.hidden=false;sc.querySelector('h3').textContent=score+' of '+qs.length;
  sc.querySelector('p').textContent=score===qs.length?'Full marks. You are ready to review designs.':score>=4?'Solid. Revisit the Engineering Tenets for the rest.':'Start with Engineering Tenets, then take the quiz again.'}}});
sc.querySelector('.again').onclick=function(){score=0;sc.hidden=true;qs.forEach(function(q,i){delete q.dataset.done;q.hidden=i>0;q.querySelector('.fb').hidden=true;q.querySelector('.nx').hidden=true;
 q.querySelectorAll('.opts button').forEach(function(b){b.disabled=false;b.className=''})})};
})();
"""
