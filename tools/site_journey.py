"""Home page sections about how we work: the vision, the PI-to-production explorer, the AI-first loop, the AWS journey.

The quarter labels follow the calendar (CYyy Qn) and are refreshed in the browser, so the page stays correct.
Stage text is written in plain language from the way of working described by the engineering leader; anything not
stated there is left out. Links are added only when the target page exists.
"""
from __future__ import annotations

import datetime
import html

esc = html.escape


def quarter_labels(today=None) -> dict:
    d = today or datetime.date.today()
    y, q = d.year % 100, (d.month - 1) // 3 + 1

    def lab(i):
        return f"CY{(i // 4) % 100:02d} Q{i % 4 + 1}"
    i = y * 4 + (q - 1)
    return {"prev": lab(i - 1), "cur": lab(i), "next": lab(i + 1)}


WF = "00-delivery-workflow"
STAGES = [
    dict(n="PI planning", who="Program team, engineering leads, SAs, SEs",
         what="Once a quarter we agree what we will deliver, what it needs, and what could go wrong.",
         out="Agreed scope, capacity and known risks for the quarter.",
         gate="Capacity check: do not commit more than the teams can do.",
         ai="Kiro or Copilot can summarise last quarter's carry-over and draft a first risk list. People decide the commitments.",
         pages=[("quarterly-cadence-and-pi-planning.md", "Quarterly cadence and PI planning")]),
    dict(n="EWR arrives", who="Program team to Engineering",
         what="Work reaches engineering as an EWR: an engineering work item with an outcome and a way to check it.",
         out="An EWR that is ready: clear outcome, acceptance checks, owner.",
         gate="Definition of ready. If it is vague, it goes back, politely.",
         ai="AI reads the EWR and lists gaps and unclear words before triage. A person decides if it is ready.",
         pages=[("ewr-intake-and-triage.md", "EWR intake and triage")]),
    dict(n="EWP", who="SAs and SEs",
         what="Each EWR becomes an EWP, an engineering work plan. The SAs and SEs break the requirement into parts.",
         out="A work plan: parts, order, dependencies, risks.",
         gate="Plan review before design starts.",
         ai="A Kiro spec starts here: the EWR turns into requirements.md with user stories and acceptance criteria.",
         pages=[("ewp-engineering-work-plan.md", "Engineering work plan (EWP)")]),
    dict(n="Design and ROM", who="SAs and SEs",
         what="Write the design document. Give a ROM estimate as a range with a confidence level, not a single number.",
         out="Design document and ROM estimate.",
         gate="Design review. Hard-to-reverse choices go to the Architecture Committee and a Bar Raiser.",
         ai="Kiro drafts design.md from the approved requirements. People own every decision in it.",
         pages=[("design-documents-and-rom-estimates.md", "Design documents and ROM estimates")]),
    dict(n="Work items", who="Engineering leads, engineers",
         what="Engineering work starts under a capability such as UMB, or another capability, as work items and tasks.",
         out="Small, ready work items linked back to the EWR.",
         gate="Definition of ready for every work item.",
         ai="Kiro turns design.md into tasks.md, a list of ordered tasks linked to the requirements.",
         pages=[("capabilities-and-work-items.md", "Capabilities and work items")]),
    dict(n="Build", who="Engineers",
         what="Build in small steps with tests, reviews and automated checks. Standards run in the pipeline, not in memory.",
         out="Reviewed, tested, observable code.",
         gate="Pull request review and pipeline gates must pass.",
         ai="Kiro steering files carry our standards and hooks run checks on save. Copilot helps inside the editor.",
         pages=[("build-and-quality-gates.md", "Build and quality gates")]),
    dict(n="Validate", who="Engineering, with SRE",
         what="The quarter after the build, we validate the work and make it ready for launch. This is the safe part of safe agile.",
         out="Evidence it works, a readiness review, a rollback plan.",
         gate="Production readiness review.",
         ai="AI helps write test evidence and check runbooks for gaps. A named person signs off.",
         pages=[("validation-and-launch-readiness.md", "Validation and launch readiness")]),
    dict(n="Launch", who="Engineering, Program team",
         what="Go live in steps, watch the numbers, keep rollback ready, then review what we learned.",
         out="Live in production, plus a short post-launch review.",
         gate="Go or no-go decision by a named owner.",
         ai="AI summarises launch signals and drafts the review notes. People make the call.",
         pages=[("validation-and-launch-readiness.md", "Launch checklist")]),
]

PHASES = [
    ("Assess", "List every workload. Decide: move, rebuild, keep or retire."),
    ("Mobilise", "Accounts, landing zone and guardrails are ready before the first move."),
    ("Migrate in waves", "Small waves, each with entry and exit checks."),
    ("Cut over", "Rehearse, switch traffic, keep rollback ready."),
    ("Decommission", "Prove it is safe, then switch Azure off and keep the evidence."),
]

SPEC = [
    ("EWR", "The request and what done looks like."),
    ("requirements.md", "User stories and acceptance criteria."),
    ("design.md", "Architecture, interfaces and data flow."),
    ("tasks.md", "Ordered tasks linked to requirements."),
    ("Code and tests", "Built, reviewed and checked by a person."),
]


def render_journey(home, by_rel, sections, rel_link) -> dict:
    """Return html strings: vision, flow, ai, aws."""
    def href(folder, f):
        p = by_rel.get(f"{folder}/{f}")
        return rel_link(home, p.out) if p else None

    def sec(key):
        s = sections.get(key)
        return rel_link(home, s.out) if s else None

    def a(url, text, cls="jr-link"):
        return f'<a class="{cls}" href="{url}">{esc(text)} &rarr;</a>' if url else ""

    ql = quarter_labels()
    q = lambda k: f'<b data-q="{k}">{ql[k]}</b>'  # noqa: E731

    # ---- vision
    shifts = [
        ("Cloud", "Azure", "AWS", "One cloud, with guardrails from day one.", a(sec("11-azure-to-aws-migration"), "Azure to AWS migration")),
        ("AI", "Assisted", "AI-first", "Specs, steering and hooks in Kiro, with Copilot alongside.", a(href("07-ai-engineering", "kiro-spec-driven-development.md") or sec("07-ai-engineering"), "AI-first engineering")),
        ("Way of working", "Ad hoc", "One flow", "Plan, build, validate and launch the same way in every team.", a(sec(WF), "Delivery workflow")),
    ]
    cards = "".join(
        f'<div class="jr-shift rv" style="--d:{i * 110}ms"><small>{esc(k)}</small>'
        f'<div class="ft"><span class="from">{esc(fr)}</span><span class="arr" aria-hidden="true"><i></i></span><span class="to">{esc(to)}</span></div>'
        f'<p>{esc(t)}</p>{lk}</div>' for i, (k, fr, to, t, lk) in enumerate(shifts))
    vision = ('<section id="vision" class="ln-sec"><div class="ln-h rv"><span>Where we are going</span><h2>Three shifts, one way of working</h2>'
              '<p>The goal is simple: move to AWS, work AI-first, and run every team through the same clear flow.</p></div>'
              f'<div class="jr-shifts">{cards}</div></section>')

    # ---- flow explorer
    btns, panels = [], []
    for i, s in enumerate(STAGES):
        on = " on" if i == 0 else ""
        btns.append(f'<button type="button" class="jr-st{on}" data-i="{i}"><span>{i + 1}</span><em>{esc(s["n"])}</em></button>')
        links = " ".join(a(href(WF, f), t) for f, t in s["pages"] if href(WF, f))
        panels.append(
            f'<div class="jr-pn{on}" data-i="{i}"><div class="hd"><span class="no">{i + 1}</span><h3>{esc(s["n"])}</h3></div>'
            f'<p class="what">{esc(s["what"])}</p>'
            f'<dl><div><dt>Who</dt><dd>{esc(s["who"])}</dd></div><div><dt>You get</dt><dd>{esc(s["out"])}</dd></div>'
            f'<div><dt>Gate</dt><dd>{esc(s["gate"])}</dd></div></dl>'
            f'<div class="ai"><i>With AI</i>{esc(s["ai"])}</div>{links}</div>')
    flow = f'''<section id="flow" class="ln-sec alt"><div class="ln-h rv"><span>How work flows here</span><h2>From PI planning to production</h2>
<p>Every quarter we build the next quarter's work and validate the last quarter's. Click a step to see what happens.</p></div>
<div class="jr-q rv"><div class="qc"><small>Last quarter</small>{q("prev")}<span>Engineering built this work</span></div><span class="qa" aria-hidden="true"><i></i></span>
<div class="qc now"><em>You are here</em>{q("cur")}<span>Validate {q("prev")} work and make it ready to launch</span><span>Build {q("next")} work</span></div></div>
<div class="jr-bar rv"><button type="button" class="ln-btn pri jr-play">Play the journey</button><div class="jr-steps" role="tablist">{"".join(btns)}</div></div>
<div class="jr-panels rv">{"".join(panels)}</div></section>'''

    # ---- AI-first
    cards = "".join(f'<div class="sp" style="--i:{i}"><b>{esc(t)}</b><span>{esc(d)}</span></div>' for i, (t, d) in enumerate(SPEC))
    kiro = href("07-ai-engineering", "kiro-spec-driven-development.md")
    kiro2 = href("07-ai-engineering", "kiro-steering-hooks-and-mcp.md")
    kiro3 = href("07-ai-engineering", "kiro-and-copilot-operating-model.md")
    ai = f'''<section id="ai" class="ln-sec"><div class="ln-h rv"><span>AI-first with Kiro</span><h2>Write the spec first. Let AI do the typing.</h2>
<p>Kiro turns an idea into three plain files before any code is written. People review each one. Steering and hooks keep the work on our standards.</p></div>
<div class="jr-spec rv">{cards}</div>
<div class="jr-rails rv"><div><b>Steering</b><span>Markdown files that carry our coding standards and naming rules, so the AI follows them every time.</span></div>
<div><b>Hooks</b><span>Checks that run on events such as saving a file, for example updating tests or docs.</span></div>
<div><b>A named human</b><span>AI drafts. A person decides at every gate (STD-AI-002).</span></div></div>
<div class="jr-tools rv"><div class="tl kiro"><h3>Kiro</h3><p>Our main tool. Use it for spec-driven features and bug fixes, multi-file changes, and anything that must follow our standards.</p></div>
<div class="tl cop"><h3>GitHub Copilot</h3><p>Use it for suggestions and chat inside the editor, and for help on pull requests. Verify current features in the GitHub documentation.</p></div></div>
<div class="jr-links rv">{a(kiro, "Kiro spec-driven development")}{a(kiro2, "Steering, hooks and MCP")}{a(kiro3, "Kiro and Copilot together")}</div></section>'''

    # ---- AWS journey
    ph = "".join(f'<div class="ph" style="--i:{i}"><span>{i + 1}</span><b>{esc(t)}</b><small>{esc(d)}</small></div>' for i, (t, d) in enumerate(PHASES))
    aws = f'''<section id="aws" class="ln-sec alt"><div class="ln-h rv"><span>Azure to AWS</span><h2>Move in waves. Prove it. Then switch off.</h2>
<p>Guardrails come first, so every workload lands somewhere safe. The learning path helps people get ready.</p></div>
<div class="jr-road rv"><div class="track"><i></i></div>{ph}</div>
<div class="jr-links rv">{a(sec("11-azure-to-aws-migration"), "Migration guide")}{a(href("11-azure-to-aws-migration", "azure-to-aws-service-mapping.md"), "Azure to AWS service mapping")}{a(href("11-azure-to-aws-migration", "aws-learning-path.md"), "AWS learning path")}{a(sec("04-aws-cloud-enforcement"), "AWS guardrails")}</div></section>'''
    return {"vision": vision, "flow": flow, "ai": ai, "aws": aws}


CSS = r"""
.jr-shifts{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.jr-shift{background:#fff;border:1px solid var(--line);border-radius:16px;padding:28px;box-shadow:0 2px 8px rgba(9,30,66,.06);transition:transform .2s,box-shadow .2s}
.jr-shift:hover{transform:translateY(-4px);box-shadow:0 16px 36px rgba(9,30,66,.14)}
.jr-shift small{font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--acc)}
.jr-shift .ft{display:flex;align-items:center;gap:14px;margin:14px 0 12px;font-size:22px;font-weight:700;color:var(--navy);white-space:nowrap}
.jr-shift .from{color:var(--mut);text-decoration:line-through;text-decoration-thickness:2px;text-decoration-color:#c9cfd8}
.jr-shift .to{background:var(--hl);padding:2px 12px;border-radius:10px}
.jr-shift .arr{position:relative;flex:1;height:4px;background:#d9dee6;border-radius:4px;overflow:hidden;min-width:20px}
.jr-shift .arr i{position:absolute;top:0;bottom:0;width:40%;background:var(--acc);border-radius:4px;animation:slide 2.2s ease-in-out infinite}
@keyframes slide{0%{left:-40%}100%{left:100%}}
.jr-shift p{margin:0 0 10px;color:#414d5c;font-size:16px}
.jr-link{display:inline-block;font-weight:700;margin-right:18px}
.jr-q{display:flex;align-items:stretch;justify-content:center;gap:0;max-width:980px;margin:0 auto 30px;flex-wrap:wrap}
.qc{flex:1 1 260px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 22px;display:flex;flex-direction:column;gap:6px;font-size:15px;color:#414d5c}
.qc small{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mut)}.qc b{font-size:26px;color:var(--navy)}.qc span b{font-size:inherit;color:var(--acc)}
.qc.now{border:2px solid var(--acc);background:linear-gradient(160deg,color-mix(in srgb,var(--acc) 7%,#fff),#fff);box-shadow:0 10px 26px rgba(9,30,66,.12)}
.qc em{align-self:flex-start;font-style:normal;font-size:11px;font-weight:700;background:var(--hl);color:var(--navy);padding:2px 10px;border-radius:99px;animation:blink 2s ease-in-out infinite}
@keyframes blink{50%{box-shadow:0 0 0 6px color-mix(in srgb,var(--hl) 35%,transparent)}}
.qa{align-self:center;width:54px;height:4px;margin:0 6px;background:#d9dee6;border-radius:4px;position:relative;overflow:hidden}.qa i{position:absolute;inset:0 auto 0 0;width:40%;background:var(--acc);animation:slide 2s ease-in-out infinite}
.jr-bar{max-width:1100px;margin:0 auto 22px}.jr-play{margin-bottom:16px;color:var(--navy)}
.jr-steps{display:grid;grid-template-columns:repeat(8,1fr);gap:8px}
.jr-st{position:relative;border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:12px 6px 10px;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:6px;transition:all .2s;color:#414d5c}
.jr-st span{display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:#e8ecf2;font-weight:700;font-size:14px;color:var(--navy);transition:all .2s}
.jr-st em{font-style:normal;font-size:13px;font-weight:700;line-height:1.2;text-align:center}
.jr-st:hover{border-color:var(--acc)}.jr-st.on{background:var(--navy);border-color:var(--navy);color:#fff;transform:translateY(-3px);box-shadow:0 10px 22px rgba(9,30,66,.25)}.jr-st.on span{background:var(--hl);color:var(--navy)}
.jr-st.done span{background:var(--acc);color:#fff}
.jr-panels{max-width:1100px;margin:0 auto}
.jr-pn{display:none;background:#fff;border:1px solid var(--line);border-top:5px solid var(--acc);border-radius:16px;padding:30px 34px;box-shadow:0 8px 26px rgba(9,30,66,.08)}.jr-pn.on{display:block;animation:pop .35s ease}
.jr-pn .hd{display:flex;align-items:center;gap:14px}.jr-pn .no{display:grid;place-items:center;width:40px;height:40px;border-radius:50%;background:var(--navy);color:#fff;font-weight:700}
.jr-pn h3{margin:0;font-size:28px;color:var(--navy)}.jr-pn .what{font-size:19px;line-height:1.5;margin:14px 0 18px;max-width:52em}
.jr-pn dl{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:0 0 18px}.jr-pn dt{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mut)}.jr-pn dd{margin:2px 0 0;font-size:15.5px;line-height:1.5}
.jr-pn .ai{background:linear-gradient(120deg,color-mix(in srgb,var(--hl) 22%,#fff),color-mix(in srgb,var(--acc) 8%,#fff));border-radius:12px;padding:14px 18px;margin-bottom:14px;font-size:15.5px;line-height:1.5}
.jr-pn .ai i{display:block;font-style:normal;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--navy);margin-bottom:2px}
.jr-spec{display:flex;align-items:stretch;justify-content:center;gap:0;flex-wrap:wrap;max-width:1180px;margin:0 auto}
.sp{position:relative;flex:1 1 170px;background:#fff;border:2px solid var(--line);border-radius:14px;padding:16px 16px 18px;margin:0 14px 14px 0;animation:spot 10s infinite;animation-delay:calc(var(--i)*2s)}
.sp:last-child{margin-right:0}.sp:not(:last-child)::after{content:"\2192";position:absolute;right:-26px;top:50%;transform:translateY(-50%);color:var(--acc);font-size:22px;font-weight:700}
.sp b{display:block;font-size:17px;color:var(--navy);margin-bottom:4px;font-family:ui-monospace,Consolas,monospace}.sp span{font-size:14px;color:#414d5c;line-height:1.45}
.jr-rails{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;max-width:1180px;margin:18px auto 0}
.jr-rails div{background:var(--navy);color:#fff;border-radius:12px;padding:16px 20px;font-size:14.5px;line-height:1.5}.jr-rails b{display:block;color:var(--hl);font-size:17px;margin-bottom:2px}.jr-rails span{color:#dbe7fb}
.jr-tools{display:grid;grid-template-columns:1fr 1fr;gap:22px;max-width:1180px;margin:26px auto 0}
.tl{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px 26px;box-shadow:0 2px 8px rgba(9,30,66,.05)}.tl h3{margin:0 0 6px;font-size:22px;color:var(--navy)}.tl p{margin:0;color:#414d5c}.tl.kiro{border-top:5px solid var(--hl)}.tl.cop{border-top:5px solid var(--acc)}
.jr-links{max-width:1180px;margin:22px auto 0;text-align:center}
.jr-road{position:relative;display:grid;grid-template-columns:repeat(5,1fr);gap:16px;max-width:1180px;margin:0 auto;padding-top:14px}
.jr-road .track{position:absolute;left:10%;right:10%;top:46px;height:4px;background:#d9dee6;border-radius:4px;z-index:0;overflow:hidden}.jr-road .track i{position:absolute;inset:0 auto 0 0;width:100%;background:linear-gradient(90deg,var(--acc),var(--hl));transform-origin:left;animation:grow 6s ease-in-out infinite}
@keyframes grow{0%{transform:scaleX(0)}70%,100%{transform:scaleX(1)}}
.ph{position:relative;z-index:1;background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 14px;text-align:center;box-shadow:0 2px 8px rgba(9,30,66,.05)}
.ph span{display:grid;place-items:center;width:40px;height:40px;margin:0 auto 10px;border-radius:50%;background:var(--navy);color:#fff;font-weight:700}.ph b{display:block;font-size:17px;color:var(--navy)}.ph small{display:block;margin-top:4px;color:var(--mut);font-size:13.5px;line-height:1.45}
@media(max-width:1000px){.jr-shifts,.jr-rails,.jr-tools{grid-template-columns:1fr}.jr-steps{grid-template-columns:repeat(4,1fr)}.jr-pn dl{grid-template-columns:1fr}.jr-road{grid-template-columns:1fr}.jr-road .track{display:none}.sp:not(:last-child)::after{display:none}.qa{display:none}}
@media(prefers-reduced-motion:reduce){.jr-shift .arr i,.qa i,.qc em,.sp,.jr-road .track i{animation:none}.jr-road .track i{transform:none}}
"""

JS = r"""
(function(){
var L=document.querySelector('.landing');if(!L)return;
var d=new Date(),y=d.getFullYear()%100,q=Math.floor(d.getMonth()/3),i=y*4+q;
function lab(n){return 'CY'+String(Math.floor(n/4)%100).padStart(2,'0')+' Q'+(n%4+1)}
var m={prev:lab(i-1),cur:lab(i),next:lab(i+1)};
document.querySelectorAll('[data-q]').forEach(function(e){e.textContent=m[e.dataset.q]});
var sts=[].slice.call(document.querySelectorAll('.jr-st')),pns=[].slice.call(document.querySelectorAll('.jr-pn')),play=document.querySelector('.jr-play'),timer=null,cur=0;
function show(n){cur=n;sts.forEach(function(s,k){s.classList.toggle('on',k===n);s.classList.toggle('done',k<n)});pns.forEach(function(p,k){p.classList.toggle('on',k===n)})}
sts.forEach(function(s,k){s.onclick=function(){stop();show(k)}});
function stop(){if(timer){clearInterval(timer);timer=null;if(play)play.textContent='Play the journey'}}
if(play)play.onclick=function(){if(timer){stop();return}play.textContent='Pause';show(0);timer=setInterval(function(){if(cur>=sts.length-1){stop();return}show(cur+1)},3500)};
})();
"""
