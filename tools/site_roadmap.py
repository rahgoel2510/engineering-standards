"""Light home page built around a clickable roadmap, plus the cross-site navigation layer.

Everything that runs on every page lives here: the floating dock (back to the roadmap, top, search), the centred
Ctrl+K palette, the reading-progress bar and the section-complete toast. Animation uses the browser's own Web
Animations API and CSS, so there is no third-party script on the public site.
"""
from __future__ import annotations

import html
import json

import site_journey as J

esc = html.escape

ICONS = {
    "route": '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h6a3 3 0 000-6h-4a3 3 0 010-6h6"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/><path d="M3 17.5l9 5 9-5"/>',
    "cloud": '<path d="M7 18a4 4 0 010-8 5 5 0 019.6-1.2A4.5 4.5 0 0117 18z"/>',
    "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>',
}

# n, title, one-line tag, what you get, icon, colour, sections on this stop, page to land on
STOPS = [
    (1, "One way of working", "Every team plans, builds, validates and launches the same way.",
     "Predictable delivery, from the quarterly plan to a running service.", "route", "#0c66e4",
     ["00-delivery-workflow"], "00-delivery-workflow/_index.md"),
    (2, "Standards that stick", "Good engineering habits written down as clear rules, each with a way to check it.",
     "Quality that does not depend on who reviews.", "layers", "#6554c0",
     ["01-engineering-practices", "02-system-design", "03-scaling-and-reliability", "05-reference-architectures", "09-templates"],
     "01-engineering-practices/_index.md"),
    (3, "Move to AWS", "Set the safety rules first, move in small groups, and prove each group works before Azure is switched off.",
     "A safe, governed landing on AWS.", "cloud", "#ff9900",
     ["11-azure-to-aws-migration", "04-aws-cloud-enforcement", "10-azure-cloud-enforcement"], "11-azure-to-aws-migration/_index.md"),
    (4, "AI-first with Kiro", "Kiro writes a plan before any code. Written project rules guide the AI, and a person approves at every checkpoint.",
     "Faster delivery without lowering the bar.", "spark", "#8270db",
     ["07-ai-engineering"], "07-ai-engineering/_index.md"),
    (5, "Decide well", "Choices that are hard to undo are written down with their reasons and reviewed by someone outside the team.",
     "Decisions that last, and reasons that outlive the people.", "compass", "#c9372c",
     ["06-architecture-governance"], "06-architecture-governance/_index.md"),
    (6, "Measure and improve", "One set of numbers with agreed meanings: delivery, quality and developer experience.",
     "Leaders and teams see the same truth.", "chart", "#cd519d",
     ["08-operating-rhythm-and-metrics"], "08-operating-rhythm-and-metrics/_index.md"),
]


def stop_of(section_key: str) -> int:
    for n, *_rest, secs, _t in STOPS:
        if section_key in secs:
            return n
    return 0


def _svg(name: str, cls: str = "ic") -> str:
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def roadmap_json(by_out: dict) -> str:
    data = [{"n": n, "title": t, "color": c, "sections": secs, "path": by_out.get(target, "")}
            for n, t, _g, _o, _i, c, secs, target in STOPS]
    return "window.ROADMAP=" + json.dumps(data, ensure_ascii=False) + ";\n"


def render_home(frm, home, by_rel, rel_link, counts: dict, extra_html: str = "") -> str:
    def href(rel):
        p = by_rel.get(rel)
        return rel_link(frm, p.out) if p else None

    def sec_href(rel):
        return href(rel)

    stops = []
    for n, title, tag, out, icon, color, _secs, target in STOPS:
        h = sec_href(target) or "#roadmap"
        stops.append(
            f'<a class="rm-stop" href="{h}" data-n="{n}" style="--c:{color};--i:{n - 1}">'
            f'<span class="ic-w">{_svg(icon)}<em>{n}</em></span><b>{esc(title)}</b>'
            f'<span class="tag">{esc(tag)}</span><span class="out"><i>You get</i>{esc(out)}</span>'
            f'<span class="left-tag">You left off here</span></a>')

    why = [
        ("If you lead", "See the plan, the risks and the numbers on one page.", href("08-operating-rhythm-and-metrics/_index.md"), "Open the measures"),
        ("If you build", "Know what good looks like, and where Kiro does the typing for you.", href("07-ai-engineering/_index.md"), "Open AI-first"),
        ("If you plan work", "Follow a request from an EWR (full words to be confirmed) to a safe launch.", href("00-delivery-workflow/_index.md"), "Open the workflow"),
    ]
    why_html = "".join(
        f'<div class="rm-card rv" style="--d:{i * 90}ms"><small>{esc(a)}</small><p>{esc(b)}</p>'
        + (f'<a class="jr-link" href="{h}">{esc(t)} &rarr;</a>' if h else "") + "</div>" for i, (a, b, h, t) in enumerate(why))

    quick = [
        ("I plan work", "Quarterly cadence and PI planning", href("00-delivery-workflow/quarterly-cadence-and-pi-planning.md")),
        ("I build", "Build and quality gates", href("00-delivery-workflow/build-and-quality-gates.md")),
        ("I am moving to AWS", "Azure to AWS service mapping", href("11-azure-to-aws-migration/azure-to-aws-service-mapping.md")),
        ("I want to use Kiro", "Kiro spec-driven development", href("07-ai-engineering/kiro-spec-driven-development.md")),
        ("I review designs", "Design review process", href("06-architecture-governance/design-review-process.md")),
        ("I lead a team", "Team scorecard", href("08-operating-rhythm-and-metrics/team-scorecard.md")),
    ]
    quick_html = "".join(f'<a class="rm-q rv" style="--d:{i * 60}ms" href="{h}"><small>{esc(a)}</small><b>{esc(b)}</b></a>'
                         for i, (a, b, h) in enumerate(quick) if h)
    learn = rel_link(frm, "learn/index.html")
    gl = href("glossary.md")
    gloss_btn = f'<a class="ln-btn" href="{gl}">Glossary</a>' if gl else ""
    gov = [
        ("1. Rules that a tool checks, not rules people must remember", "Every standard says how strongly it applies (Must, Should or May) and how it is checked, ideally by an automatic check. A rule that depends on someone remembering it is easily forgotten.", href("01-engineering-practices/_index.md"), "See the standards"),
        ("2. Match the review to the risk", "A decision that is easy to undo is made quickly by the team. A decision that is hard to undo is written down with its reasons and reviewed by a senior engineer first.", href("06-architecture-governance/one-way-and-two-way-doors.md"), "See the two kinds of decision"),
        ("3. Independent review", "A trained reviewer from outside the team, called a Bar Raiser, checks every important design against the same standard, so quality does not depend on how busy the team is.", href("06-architecture-governance/bar-raising.md"), "See how Bar Raisers work"),
        ("4. Measure the system, not people", "Measures describe how work flows through teams and never rank individual engineers.", href("08-operating-rhythm-and-metrics/_index.md"), "See the measures"),
        ("5. AI drafts, a person decides", "AI tools such as Kiro and GitHub Copilot may draft work at every stage. A named person accepts or rejects the result.", href("07-ai-engineering/_index.md"), "See the AI-first approach"),
    ]
    gov_html = "".join(
        f'<div class="rm-card rv" style="--d:{i * 70}ms"><small>{esc(a)}</small><p>{esc(b)}</p>'
        + (f'<a class="jr-link" href="{h}">{esc(t)} &rarr;</a>' if h else "") + "</div>" for i, (a, b, h, t) in enumerate(gov))
    gov_label = '<span class="nv-prop">Proposed, not yet approved by Cubic</span>'

    return f'''<div class="rm-home">
<section class="rm-hero"><div class="rm-blob"></div><div class="rm-hero-in">
<div class="ln-eyebrow">Cubic engineering</div>
<h1>Engineering standards and governance, on AWS, built AI-first.</h1>
<p class="lead">This site is the one place where Cubic engineering teams find how software is planned, designed, built, validated and launched. It brings together three things: the standards that each stage must meet, the governance that decides important changes, and the move from Azure to Amazon Web Services (AWS) with an AI-first software development life cycle (SDLC), using the AWS tool Kiro and GitHub Copilot. Read it in the order the work happens, from the quarterly plan to a running service.</p>
<div class="ln-cta"><a class="ln-btn pri" href="#roadmap">Start the roadmap</a><button type="button" class="ln-btn" data-open-search>Search <kbd>Ctrl K</kbd></button>{gloss_btn}</div>
<p class="rm-welcome" id="rm-welcome" hidden></p>
<p class="rm-meta">{counts["pages"]} pages &middot; {counts["rules"]} standards &middot; 6 stops</p></div></section>
<section class="rm-sec"><div class="rm-h rv"><span>How we govern</span><h2>Five ideas behind every standard</h2>
<p>Governance here means how Cubic engineering decides, checks and improves. These five ideas are a proposal for Cubic and are not yet approved. {gov_label}</p></div><div class="rm-cards">{gov_html}</div></section>
{extra_html}
<section id="roadmap" class="rm-sec rm-road"><div class="rm-h rv"><span>The roadmap</span><h2>Six stops from today to AI-first on AWS</h2>
<p>Click a stop to go there. The round button at the bottom right always brings you back to where you left off.</p></div>
<div class="rm-track" id="rm-track"><div class="rm-line"><i class="rm-fill"></i></div>{"".join(stops)}</div></section>
<section class="rm-sec"><div class="rm-h rv"><span>Short on time?</span><h2>Start with what you need</h2></div><div class="rm-quick">{quick_html}</div></section>
<section class="rm-learnband rv"><div><h2>Learn it in ten minutes</h2><p>Role paths, the anatomy of a standard, how the pillars fit, and a short quiz.</p><a class="ln-btn pri" href="{learn}">Open the learning hub</a></div></section>
</div>'''


CSS = r"""
body.home .rm-home{width:100%}
.rm-hero{position:relative;overflow:hidden;background:linear-gradient(135deg,var(--hero-a),var(--hero-b));color:#fff;padding:84px max(28px,6vw) 76px}
.rm-hero-in{position:relative;z-index:1;max-width:900px;margin:0 auto}
.rm-blob{position:absolute;width:520px;height:520px;border-radius:50%;background:var(--acc);opacity:.28;filter:blur(80px);right:-120px;top:-160px;animation:float 14s ease-in-out infinite}
.rm-hero h1{font-size:54px;line-height:1.08;letter-spacing:-.03em;margin:14px 0 18px}
.rm-hero .lead{font-size:21px;line-height:1.6;color:#dbe7fb;margin:0 0 28px;max-width:40em}
.rm-hero kbd,.ln-btn kbd{font:600 12px ui-monospace,Consolas,monospace;border:1px solid rgba(255,255,255,.5);border-radius:5px;padding:1px 6px;margin-left:6px}
.rm-welcome{margin:18px 0 0;color:#cfe1ff}.rm-welcome a{color:#fff;font-weight:700;text-decoration:underline}.rm-meta{margin:26px 0 0;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#9fbce8}
.rm-sec{padding:72px max(28px,6vw);max-width:1240px;margin:0 auto}
.rm-h{text-align:center;max-width:720px;margin:0 auto 38px}.rm-h span{font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--acc)}
.rm-h h2{font-size:36px;line-height:1.15;margin:10px 0 10px;letter-spacing:-.02em;color:var(--navy)}.rm-h p{margin:0;color:var(--mut);font-size:17px}
.rm-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.rm-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:26px 28px;box-shadow:0 2px 8px rgba(9,30,66,.05);transition:transform .2s,box-shadow .2s}
.rm-card:hover{transform:translateY(-4px);box-shadow:0 16px 34px rgba(9,30,66,.13)}
.rm-card small{font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--acc)}.rm-card p{font-size:19px;line-height:1.45;margin:8px 0 12px;color:var(--navy);font-weight:600}
.rm-road{background:var(--bg);max-width:none;padding-bottom:150px}.rm-road>*{max-width:1240px;margin-left:auto;margin-right:auto}
.rm-track{position:relative;display:grid;grid-template-columns:repeat(6,1fr);gap:10px}
.rm-line{position:absolute;left:8.3%;right:8.3%;top:41px;height:5px;background:#d9dee6;border-radius:5px;overflow:hidden}.rm-fill{display:block;height:100%;background:linear-gradient(90deg,var(--acc),var(--hl));transform-origin:left;border-radius:5px}
.rm-stop{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;text-align:center;padding:0 8px;color:var(--ink);text-decoration:none!important}
.rm-stop .ic-w{position:relative;display:grid;place-items:center;width:82px;height:82px;border-radius:50%;background:#fff;border:4px solid var(--c);color:var(--c);box-shadow:0 6px 18px rgba(9,30,66,.15);transition:transform .25s,background .25s,color .25s}
.rm-stop .ic{width:34px;height:34px}.rm-stop em{position:absolute;right:-4px;top:-4px;font-style:normal;display:grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--navy);color:#fff;font-size:13px;font-weight:700}
.rm-stop:hover .ic-w,.rm-stop:focus-visible .ic-w{transform:scale(1.14);background:var(--c);color:#fff}
.rm-stop b{margin-top:14px;font-size:18px;line-height:1.25;color:var(--navy)}.rm-stop .tag{margin-top:6px;font-size:14px;line-height:1.45;color:#414d5c}
.rm-stop .out{display:none;position:absolute;top:calc(100% + 6px);left:50%;transform:translateX(-50%);width:250px;background:var(--navy);color:#fff;border-radius:12px;padding:12px 16px;font-size:14px;line-height:1.45;z-index:5;box-shadow:0 14px 30px rgba(9,30,66,.3)}
.rm-stop .out i{display:block;font-style:normal;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--hl)}
.rm-stop:hover .out,.rm-stop:focus-visible .out,.rm-stop.open .out{display:block;animation:pop .2s ease}
.rm-stop .left-tag{display:none;margin-top:8px;background:var(--hl);color:var(--navy);font-size:11px;font-weight:700;padding:2px 10px;border-radius:99px}
.rm-stop.left .left-tag{display:inline-block}.rm-stop.left .ic-w{animation:ring 2s ease-in-out infinite}
@keyframes ring{50%{box-shadow:0 0 0 12px color-mix(in srgb,var(--c) 22%,transparent)}}
.rm-quick{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.rm-q{display:block;background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 22px;color:var(--ink);transition:all .2s}.rm-q:hover{text-decoration:none;border-color:var(--acc);transform:translateY(-3px);box-shadow:0 10px 24px rgba(9,30,66,.12)}
.rm-q small{display:block;font-size:12px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--mut)}.rm-q b{font-size:18px;color:var(--acc)}
.rm-learnband{background:linear-gradient(135deg,var(--hero-a),var(--hero-b));color:#fff;text-align:center;padding:60px 28px}.rm-learnband h2{font-size:32px;margin:0 0 8px}.rm-learnband p{color:#dbe7fb;font-size:18px;margin:0 0 22px}
.doc-extra .ln-sec{padding:24px 0;max-width:none}.doc-extra .ln-sec.alt{background:none}.doc-extra .ln-sec.alt>*{max-width:none}.doc-extra .ln-h{margin-bottom:24px}.doc-extra .ln-h h2{font-size:30px}
.stopchip{display:inline-flex;align-items:center;gap:8px;margin:0 0 10px;font-size:12.5px;font-weight:700;color:var(--c,var(--acc));background:color-mix(in srgb,var(--c,var(--acc)) 10%,#fff);border-radius:99px;padding:3px 12px 3px 4px}
.stopchip i{display:grid;place-items:center;width:20px;height:20px;border-radius:50%;background:var(--c,var(--acc));color:#fff;font-style:normal;font-size:11px}.stopchip:hover{text-decoration:none;filter:brightness(.95)}
.searchbox .kh{position:absolute;right:10px;top:50%;transform:translateY(-50%);font:600 11px ui-monospace,Consolas,monospace;color:#aab4c0;border:1px solid #5f6b7a;border-radius:4px;padding:0 5px;pointer-events:none}
.searchbox input{cursor:pointer}
#rbar{position:fixed;top:0;left:0;height:3px;width:0;background:var(--hl);z-index:60}
.dock{position:fixed;right:22px;bottom:22px;z-index:50;display:flex;flex-direction:column;gap:10px;align-items:flex-end}
.dk{position:relative;display:grid;place-items:center;width:52px;height:52px;border-radius:50%;border:0;background:var(--navy);color:#fff;cursor:pointer;box-shadow:0 8px 22px rgba(9,30,66,.35);transition:transform .2s,opacity .2s}
.dk:hover{transform:scale(1.1);text-decoration:none}.dk svg{width:24px;height:24px}
.dk .tip{position:absolute;right:62px;white-space:nowrap;background:var(--navy);color:#fff;font-size:13px;font-weight:600;padding:5px 12px;border-radius:8px;opacity:0;pointer-events:none;transform:translateX(6px);transition:all .15s}
.dk:hover .tip,.dk:focus-visible .tip{opacity:1;transform:none}
.dk.rmap{width:60px;height:60px;background:conic-gradient(var(--hl) var(--p,0%),rgba(255,255,255,.25) 0);padding:0}
.dk.rmap::before{content:"";position:absolute;inset:5px;border-radius:50%;background:var(--navy)}.dk.rmap svg,.dk.rmap .badge{position:relative}
.dk.rmap .badge{position:absolute;right:-2px;top:-2px;display:grid;place-items:center;min-width:22px;height:22px;border-radius:50%;background:var(--hl);color:var(--navy);font-size:12px;font-weight:700;font-style:normal}
.dk.top{opacity:0;pointer-events:none}.dk.top.show{opacity:1;pointer-events:auto}
body.home:not(.learn) .dk.rmap{display:none}
#pal{position:fixed;inset:0;z-index:100;background:rgba(9,22,45,.55);backdrop-filter:blur(3px);display:flex;justify-content:center;align-items:flex-start;padding-top:14vh}
#pal[hidden]{display:none}
.pbox{width:min(680px,92vw);background:#fff;border-radius:16px;box-shadow:0 30px 80px rgba(0,0,0,.4);overflow:hidden;animation:pop .18s ease}
#pin{width:100%;border:0;border-bottom:1px solid var(--line);padding:20px 24px;font-size:19px;outline:0;color:var(--ink)}
#plist{max-height:50vh;overflow:auto;padding:8px}.pg-h{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mut);padding:10px 14px 4px}
.pi{display:flex;gap:12px;align-items:center;padding:10px 14px;border-radius:10px;color:var(--ink);cursor:pointer}.pi:hover,.pi.sel{background:color-mix(in srgb,var(--acc) 10%,#fff);text-decoration:none}
.pi .dot{flex:none;display:grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--c,var(--navy));color:#fff;font-size:12px;font-weight:700}
.pi b{display:block;font-size:15.5px;color:var(--navy)}.pi small{display:block;color:var(--mut);font-size:13px;line-height:1.4}.pi mark{background:#fff0b3}
.pfoot{display:flex;gap:18px;padding:10px 18px;border-top:1px solid var(--line);font-size:12px;color:var(--mut)}.pfoot kbd{font:600 11px ui-monospace,Consolas,monospace;border:1px solid var(--line);border-radius:4px;padding:0 5px;margin-right:3px;background:var(--bg)}
.toast{position:fixed;left:50%;bottom:30px;transform:translateX(-50%);z-index:90;background:var(--navy);color:#fff;border-radius:14px;padding:14px 22px;box-shadow:0 14px 34px rgba(0,0,0,.35);max-width:92vw;animation:pop .3s ease;font-size:15px}.toast b{color:var(--hl)}.toast a{color:#fff;text-decoration:underline;margin-left:8px;font-weight:700}
body .ln-hero.lh{padding:46px max(28px,6vw)}.ln-hero.lh .ln-hero-in{display:block}.ln-hero.lh h1{font-size:40px}
@media(max-width:1000px){.rm-cards,.rm-quick{grid-template-columns:1fr}.rm-hero h1{font-size:38px}
 .rm-track{grid-template-columns:1fr;gap:18px}.rm-line{left:40px;right:auto;top:0;bottom:0;width:5px;height:auto}.rm-fill{transform-origin:top;width:100%}
 .rm-stop{flex-direction:row;flex-wrap:wrap;text-align:left;align-items:center;padding-left:0;column-gap:16px}.rm-stop .ic-w{flex:none;width:76px;height:76px}.rm-stop b{margin:0;flex:1 1 60%}.rm-stop .tag{flex:1 1 100%;margin-left:92px}
 .rm-stop .out{display:block;position:static;transform:none;width:auto;margin:6px 0 0 92px;background:none;color:#414d5c;padding:0;box-shadow:none;flex:1 1 100%}.rm-stop .out i{color:var(--acc)}.rm-road{padding-bottom:60px}}
@media(prefers-reduced-motion:reduce){.rm-blob,.rm-stop.left .ic-w{animation:none}}
"""

JS = r"""
(function(){
var S=window.SITE,IDX=window.INDEX||[],R=window.ROADMAP||[],root=document.body.dataset.root,store=window.localStorage;
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function get(k,d){try{var v=store.getItem(k);return v?JSON.parse(v):d}catch(e){return d}}
function put(k,v){try{store.setItem(k,JSON.stringify(v))}catch(e){}}
var byId={};if(S)S.nodes.forEach(function(n){byId[n.id]=n});
var here=null;if(S)S.nodes.forEach(function(n){if(location.pathname.slice(-n.path.length)===n.path&&(!here||n.path.length>here.path.length))here=n});
var isHome=document.body.classList.contains('home'),stop=+document.body.dataset.stop||0;
if(stop&&!isHome)put('es-stop',stop);
if(here&&!isHome){var rc=get('es-recent',[]).filter(function(r){return r.p!==here.path});rc.unshift({p:here.path,t:here.title});put('es-recent',rc.slice(0,6))}
var read=get('es-read',{}),total=S?S.nodes.filter(function(n){return !/index\.html$/.test(n.path)&&n.path.indexOf('learn/')!==0}).length:0;
var done=0;if(S)S.nodes.forEach(function(n){if(read[n.path]&&!/index\.html$/.test(n.path))done++});
var pct=total?Math.min(100,Math.round(done/total*100)):0;

/* ---------- reading progress bar ---------- */
if(!isHome){var bar=document.createElement('div');bar.id='rbar';document.body.appendChild(bar)}
/* ---------- floating dock ---------- */
var dock=document.createElement('div');dock.className='dock';
var ic=function(p){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'+p+'</svg>'};
dock.innerHTML='<a class="dk rmap" style="--p:'+pct+'%" href="'+root+'index.html#roadmap" aria-label="Back to the roadmap">'+ic('<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h6a3 3 0 000-6h-4a3 3 0 010-6h6"/>')+(stop?'<i class="badge">'+stop+'</i>':'')+'<span class="tip">Back to the roadmap'+(stop&&R[stop-1]?' (stop '+stop+')':'')+' &middot; '+pct+'% read</span></a>'
+'<button type="button" class="dk srch" aria-label="Search">'+ic('<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>')+'<span class="tip">Search (Ctrl K)</span></button>'
+'<button type="button" class="dk top" aria-label="Back to top">'+ic('<path d="M12 19V5M5 12l7-7 7 7"/>')+'<span class="tip">Back to top</span></button>';
document.body.appendChild(dock);
var topb=dock.querySelector('.top');topb.onclick=function(){window.scrollTo({top:0,behavior:reduce?'auto':'smooth'})};
function onScroll(){var h=document.documentElement,sc=h.scrollTop,mx=h.scrollHeight-h.clientHeight;topb.classList.toggle('show',sc>500);var b=document.getElementById('rbar');if(b)b.style.width=(mx>0?sc/mx*100:0)+'%'}
addEventListener('scroll',onScroll,{passive:true});onScroll();

/* ---------- Ctrl+K palette ---------- */
var pal=document.createElement('div');pal.id='pal';pal.hidden=true;
pal.innerHTML='<div class="pbox" role="dialog" aria-label="Search"><input id="pin" placeholder="Search pages, standards, anything..." autocomplete="off"><div id="plist"></div><div class="pfoot"><span><kbd>&uarr;</kbd><kbd>&darr;</kbd>move</span><span><kbd>Enter</kbd>open</span><span><kbd>Esc</kbd>close</span></div></div>';
document.body.appendChild(pal);
var pin=pal.querySelector('#pin'),plist=pal.querySelector('#plist'),items=[],sel=0;
function search(t){var terms=t.toLowerCase().split(/\s+/).filter(Boolean),out=[];
 IDX.forEach(function(d){var tl=d.title.toLowerCase(),tx=d.text.toLowerCase(),s=0,ok=true;
  terms.forEach(function(w){var a=tl.indexOf(w)>=0,b=tx.indexOf(w);if(!a&&b<0)ok=false;if(a)s+=10;if(b>=0)s+=1+Math.min(5,(tx.split(w).length-1)/5)});
  if(ok)out.push([s,d])});out.sort(function(a,b){return b[0]-a[0]});return out.slice(0,12).map(function(x){return x[1]})}
function snip(d,t){var w=t.toLowerCase().split(/\s+/)[0],i=d.text.toLowerCase().indexOf(w);if(i<0)return esc(d.text.slice(0,110));
 var s=d.text.slice(Math.max(0,i-40),i+100);return esc(s).replace(new RegExp('('+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','ig'),'<mark>$1</mark>')}
function render(){var t=pin.value.trim(),html='';items=[];
 function row(href,dot,title,sub,c){items.push(href);html+='<a class="pi" href="'+href+'" data-k="'+(items.length-1)+'"><span class="dot" style="--c:'+(c||'var(--navy)')+'">'+dot+'</span><span><b>'+title+'</b>'+(sub?'<small>'+sub+'</small>':'')+'</span></a>'}
 if(t.length<2){html+='<div class="pg-h">Roadmap</div>';R.forEach(function(r){if(r.path)row(root+r.path,r.n,esc(r.title),'Stop '+r.n,r.color)});
  var rc=get('es-recent',[]).filter(function(r){return !here||r.p!==here.path});if(rc.length){html+='<div class="pg-h">Recently read</div>';rc.forEach(function(r){row(root+r.p,'&#8635;',esc(r.t),'',null)})}}
 else{var res=search(t);html+='<div class="pg-h">Pages</div>';if(!res.length)html+='<div class="pi"><span><small>No results. Try another word.</small></span></div>';
  res.forEach(function(d){var n=byId[d.id];if(n)row(root+n.path,'&#9656;',esc(d.title),snip(d,t),null)})}
 plist.innerHTML=html;sel=0;mark()}
function mark(){var els=plist.querySelectorAll('.pi[data-k]');els.forEach(function(e,i){e.classList.toggle('sel',i===sel)});var e=els[sel];if(e&&e.scrollIntoView)e.scrollIntoView({block:'nearest'})}
function open(){pal.hidden=false;pin.value='';render();setTimeout(function(){pin.focus()},0)}
function close(){pal.hidden=true}
pin.oninput=render;
pal.addEventListener('mousedown',function(e){if(e.target===pal)close()});
plist.addEventListener('mousemove',function(e){var a=e.target.closest('.pi[data-k]');if(a){sel=+a.dataset.k;mark()}});
addEventListener('keydown',function(e){
 if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();pal.hidden?open():close();return}
 if(e.key==='/'&&pal.hidden&&!/INPUT|TEXTAREA/.test((document.activeElement||{}).tagName||'')){e.preventDefault();open();return}
 if(pal.hidden)return;
 if(e.key==='Escape'){close()}else if(e.key==='ArrowDown'){e.preventDefault();sel=Math.min(items.length-1,sel+1);mark()}else if(e.key==='ArrowUp'){e.preventDefault();sel=Math.max(0,sel-1);mark()}
 else if(e.key==='Enter'&&items[sel]){location.href=items[sel]}},true);
dock.querySelector('.srch').onclick=open;
document.querySelectorAll('[data-open-search]').forEach(function(b){b.onclick=open});
var q=document.getElementById('q');if(q){q.readOnly=true;q.placeholder='Search';q.addEventListener('focus',function(){q.blur();open()});q.addEventListener('click',open)}

/* ---------- section complete toast ---------- */
function toast(h){var t=document.createElement('div');t.className='toast';t.innerHTML=h;document.body.appendChild(t);setTimeout(function(){t.remove()},7000)}
if(here&&!isHome&&S){var sec=here.path.split('/')[0],pgs=S.nodes.filter(function(n){return n.path.indexOf(sec+'/')===0&&!/index\.html$/.test(n.path)});
 var fin=get('es-done',{});
 if(pgs.length>1&&!fin[sec]&&pgs.every(function(n){return read[n.path]})){fin[sec]=1;put('es-done',fin);
  var cur=R.filter(function(r){return r.sections.indexOf(sec)>=0})[0],nx=cur&&R[cur.n];
  toast('<b>Section complete.</b> You have read every page here.'+(nx&&nx.path?'<a href="'+root+nx.path+'">Next stop: '+esc(nx.title)+' &rarr;</a>':''))}}

/* ---------- roadmap (home) ---------- */
var track=document.getElementById('rm-track');
if(track){var last=+store.getItem('es-stop')||0,stops=[].slice.call(track.querySelectorAll('.rm-stop'));
 stops.forEach(function(s){s.addEventListener('click',function(e){put('es-stop',+s.dataset.n);
  if(matchMedia('(hover:none)').matches&&!s.classList.contains('open')){e.preventDefault();stops.forEach(function(x){x.classList.remove('open')});s.classList.add('open')}})});
 if(last&&stops[last-1]){stops[last-1].classList.add('left');var w=document.getElementById('rm-welcome'),r=R[last-1];
  if(w&&r){w.hidden=false;w.innerHTML='Welcome back. You were at stop '+last+': <a href="'+(stops[last-1].getAttribute('href'))+'">'+esc(r.title)+' &rarr;</a>'}}
 var fill=track.querySelector('.rm-fill'),played=false,vert=function(){return matchMedia('(max-width:1000px)').matches};
 function play(){if(played)return;played=true;if(reduce)return;
  fill.animate(vert()?[{transform:'scaleY(0)'},{transform:'scaleY(1)'}]:[{transform:'scaleX(0)'},{transform:'scaleX(1)'}],{duration:1700,easing:'cubic-bezier(.2,.7,.2,1)',fill:'backwards'});
  stops.forEach(function(s,i){s.animate([{opacity:0,transform:'translateY(18px) scale(.92)'},{opacity:1,transform:'none'}],{duration:520,delay:150+i*230,easing:'ease-out',fill:'backwards'})})}
 if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){play();io.disconnect()}})},{threshold:.3});io.observe(track)}else play();
 if(location.hash==='#roadmap'&&last&&stops[last-1])setTimeout(function(){stops[last-1].scrollIntoView({block:'center',behavior:reduce?'auto':'smooth'})},400)}
/* ---------- reveal on scroll (all pages with .rv) ---------- */
var rvs=document.querySelectorAll('.rv');
if('IntersectionObserver' in window){var ro=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');ro.unobserve(e.target)}})},{threshold:.12});rvs.forEach(function(el){ro.observe(el)})}else rvs.forEach(function(el){el.classList.add('in')});
})();
"""
