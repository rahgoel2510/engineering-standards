"""Navigation for the site: top bar, section-aware left menu, and the generated journey, team and standards pages.

Design: docs/navbar-and-journey.md. Rules that this module follows:
  * Only facts that Rahul Goyal gave are written as facts. Anything not confirmed is left out, and no placeholder text is shown.
  * Anything about AI is labelled "Proposed", because Cubic has not approved it yet.
  * Acronyms are expanded; an acronym with an unconfirmed meaning says so.
"""
from __future__ import annotations

import html
import re

import site_anim as A

AWAIT = "Awaiting input from the owning team"
PROPOSED = "Proposed, not yet approved by Cubic"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


# ----------------------------------------------------------------------------- top bar
TOP = [  # id, label, question (tooltip)
    ("start", "Start here", "What is this site and where do I begin?"),
    ("journey", "The journey", "How does work move from idea to production?"),
    ("teams", "Teams", "What does my team do?"),
    ("standards", "Standards", "What rules protect each stage?"),
    ("aws", "AWS", "How do we move to and use AWS?"),
    ("ai", "AI-first", "How does AI change each stage?"),
    ("governance", "Governance", "How are big decisions made?"),
    ("measures", "Measures", "How do we know it works?"),
]

# ----------------------------------------------------------------------------- stages
W = "00-delivery-workflow/"
S01, S01B, S02, S03, S04, S05 = "01-engineering-practices/", "02-system-design/", "03-scaling-and-reliability/", "04-aws-cloud-enforcement/", "06-architecture-governance/", "08-operating-rhythm-and-metrics/"

KIRO = ("Kiro specifications (public Kiro documentation)", "https://kiro.dev/docs/specs/")
WAF = ("AWS Well-Architected Framework", "https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html")
SAFE = ("Automating safe, hands-off deployments (Amazon Builders' Library)", "https://aws.amazon.com/builders-library/automating-safe-hands-off-deployments/")
SAFE2 = ("OPS06-BP03 Employ safe deployment strategies (AWS Well-Architected)", "https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_mit_deploy_risks_deploy_mgmt_sys.html")
CFN = ("AWS CloudFormation documentation", "https://docs.aws.amazon.com/cloudformation/")
CW = ("Amazon CloudWatch documentation", "https://docs.aws.amazon.com/cloudwatch/")

STAGES = [
    dict(slug="quarterly-planning", name="Quarterly planning (PI planning)",
         purpose="Once every quarter, Cubic holds PI planning. The meaning of the letters PI is to be confirmed. This meeting decides what work the teams will take on in the coming quarter, so every later stage starts from the plan it produces.",
         teams=["program"], inputs=None, outputs="The plan for the coming quarter.",
         pages=[W + "quarterly-cadence-and-pi-planning.md"],
         ai=("An AI assistant could summarise the work left unfinished from the previous quarter, so everyone in the meeting starts from the same facts.", "Kiro or GitHub Copilot chat", None),
         rules=[S02 + "capacity-planning-and-cost.md"], learn=[]),
    dict(slug="receive-work-ewr", name="Receive work: the EWR",
         purpose="Work reaches engineering as an EWR (full words to be confirmed). The program team sends it. This stage decides whether an EWR is clear enough to plan, so that nobody designs from a vague request.",
         teams=["program", "engineering", "sa", "se"], inputs="An EWR from the program team.", outputs="An EWR that engineering has read and accepted for planning, or returned with questions.",
         pages=[W + "ewr-intake-and-triage.md"],
         ai=("Kiro could read the EWR text and list the missing details and unclear words as questions for the program team.", "Kiro", KIRO),
         rules=[S01B + "requirements-and-estimation.md"], learn=[]),
    dict(slug="plan-the-work-ewp", name="Plan the work: the EWP",
         purpose="Each accepted EWR is broken down into an engineering work plan (EWP). Inside the EWP, solution architects (SAs) and the system engineering team (SEs) decompose the requirements into smaller, testable parts. Those parts are the input for the design in the next stage.",
         teams=["sa", "se", "program"], inputs="An accepted EWR.", outputs="An EWP with the requirements decomposed.",
         pages=[W + "ewp-engineering-work-plan.md"],
         ai=("Kiro could turn the EWR into a first draft of requirements. Kiro stores these in a file named requirements.md, which people then edit.", "Kiro", KIRO),
         rules=[S01B + "requirements-and-estimation.md", S01B + "service-boundaries-and-domain-design.md"], learn=[]),
    dict(slug="design-and-estimate", name="Design and estimate",
         purpose="In the same EWP, the SAs and SEs write the design document and give a rough order of magnitude (ROM) estimate. A ROM estimate is an approximate size of the work, given as a range and not as a single number. The design and the estimate are the last things a team needs before it can organise the work.",
         teams=["sa", "se", "aws"], inputs="The decomposed requirements from the EWP.", outputs="A design document and a ROM estimate.",
         pages=[W + "design-documents-and-rom-estimates.md", S04 + "design-review-process.md", S04 + "one-way-and-two-way-doors.md", S04 + "adr-log.md", "09-templates/design-document-template.md"],
         ai=("Kiro could draft the design from the approved requirements. Kiro stores it in a file named design.md. Any size range that an AI suggests is only a starting point, and a person gives the estimate.", "Kiro", KIRO),
         rules=[S01B + "api-design.md", S01B + "architecture-styles.md", S01B + "data-storage-and-modeling.md", S01B + "security-architecture-and-zero-trust.md", S01B + "consistency-and-transactions.md", S01B + "event-driven-and-cqrs.md", S01B + "compute-models-containers-and-serverless.md", S01B + "networking-and-edge-design.md", S01B + "multi-tenancy-and-isolation.md", S04 + "bar-raising.md"],
         learn=[WAF]),
    dict(slug="organise-the-work", name="Organise the work: capabilities, work items and tasks",
         purpose="Once the design and estimate exist, the engineering work starts. The work is placed under a capability, for example one named UMB (full words to be confirmed), and is split into work items and tasks that engineers can pick up one at a time.",
         teams=["engineering", "program"], inputs="The design document and the ROM estimate.", outputs="Work items and tasks placed under a capability.",
         pages=[W + "capabilities-and-work-items.md"],
         ai=("Kiro could draft the list of tasks from the approved design. Kiro stores it in a file named tasks.md. People then place the tasks into work items.", "Kiro", KIRO),
         rules=[], learn=[]),
    dict(slug="build", name="Build",
         purpose="Engineers write the code and tests for each task. This stage matters because every change made here is later checked in the Validate stage, so quality that is built in now costs less to confirm then.",
         teams=["engineering", "devops"], inputs="Tasks from the previous stage.", outputs="Reviewed and tested code.",
         pages=[W + "build-and-quality-gates.md"],
         ai=("Kiro could carry out tasks from the task list. GitHub Copilot could suggest code inside the editor. A person must review every change in code review before it is merged.", "Kiro and GitHub Copilot", KIRO),
         rules=[S01 + "code-quality-and-review.md", S01 + "testing-strategy.md", S01 + "ci-cd-and-deployment-safety.md", S01 + "security-engineering.md", S01 + "documentation-standards.md", S01 + "technical-debt-management.md", S03 + "infrastructure-as-code.md"],
         learn=[CFN]),
    dict(slug="validate", name="Validate",
         purpose="Validation confirms that finished work behaves as the requirements say, and makes it ready for launch. In CY26 Q4, the engineering team validates the work from CY26 Q3. Validation comes after Build because it checks what Build produced.",
         teams=["engineering", "devops", "servicing"], inputs="Built and tested work, for example the work of CY26 Q3 during CY26 Q4.", outputs="Work that is ready for launch to production, or a list of what must still change.",
         pages=[W + "validation-and-launch-readiness.md", S01 + "production-readiness-review.md", "09-templates/orr-template.md"],
         ai=("An AI assistant could draft test cases from the acceptance checks in the EWR. A person runs the tests and judges the results.", "Kiro or GitHub Copilot", None),
         rules=[S02 + "performance-and-load-testing.md", S02 + "resilience-patterns.md", S02 + "availability-and-disaster-recovery.md"], learn=[]),
    dict(slug="launch", name="Launch to production",
         purpose="Launch puts validated work in front of customers. The goal is that a problem in the new work reaches as few customers as possible, and that the team can go back to the previous version quickly.",
         teams=["devops", "engineering", "servicing"], inputs="Work that passed validation.", outputs="The change running in production.",
         pages=[S01 + "ci-cd-and-deployment-safety.md"],
         ai=("An AI assistant could draft release notes and a rollback checklist. A person approves the launch.", "Kiro or GitHub Copilot", None),
         rules=[S03 + "preventive-guardrails.md", S03 + "detective-guardrails.md", S03 + "exceptions-process.md"], learn=[SAFE, SAFE2]),
    dict(slug="operate", name="Operate and support",
         purpose="After launch, the team keeps the service running and answers customer problems. This stage produces the evidence, in alerts and incidents, that the next stage uses to improve.",
         teams=["devops", "servicing", "engineering"], inputs="A service running in production.", outputs="A stable service, plus records of alerts and incidents.",
         pages=[S01 + "observability-and-slos.md", S01 + "on-call-and-incident-response.md"],
         ai=("An AI assistant could summarise alerts and logs for the person on call. The person on call decides what to do.", "Kiro or GitHub Copilot", None),
         rules=[S02 + "caching.md", S02 + "load-balancing.md", S02 + "async-messaging.md", S02 + "scaling-patterns.md"], learn=[CW]),
    dict(slug="learn-and-improve", name="Learn and improve",
         purpose="At the end of each period, the teams look at what happened and decide what to change. This closes the loop: what the teams learn here shapes the next quarterly planning.",
         teams=["program", "engineering", "devops", "sa", "se", "servicing", "aws"], inputs="Measures, incidents and feedback from earlier stages.", outputs="Agreed changes to how we work.",
         pages=[S05 + "weekly-status-report.md", S05 + "biweekly-project-update.md", "09-templates/coe-template.md", S04 + "standards-lifecycle-and-exceptions.md"],
         ai=("An AI assistant could draft the first version of a review of an incident or a quarter. People correct it and decide what to change.", "Kiro or GitHub Copilot", None),
         rules=[], learn=[WAF]),
]

TEAMS = [
    dict(slug="engineering", name="Engineering teams", known="Engineering teams do the engineering work. They take work items and tasks, build them, and validate the previous quarter's work.", stages=["organise-the-work", "build", "validate"]),
    dict(slug="devops", name="DevOps team", known="The DevOps team is one of the seven Cubic teams on this journey.", stages=[]),
    dict(slug="servicing", name="Servicing team", known="The servicing team is one of the seven Cubic teams on this journey.", stages=[]),
    dict(slug="sa", name="Solution architect (SA) team", known="Solution architects decompose requirements, write the design document, and give ROM estimates, together with the system engineering team.", stages=["plan-the-work-ewp", "design-and-estimate"]),
    dict(slug="se", name="System engineering (SE) team", known="The system engineering team decomposes requirements, writes the design document, and gives ROM estimates, together with the solution architects. People in this team also do the job of a product manager and product owner.", stages=["plan-the-work-ewp", "design-and-estimate"]),
    dict(slug="program", name="Program team", known="The program team manages the whole process of EWRs, EWPs and capabilities such as UMB. It sends the EWRs to engineering.", stages=["quarterly-planning", "receive-work-ewr"]),
    dict(slug="aws", name="AWS architect team", known="This is a new vertical that is forming now and is generic across Cubic.", stages=[]),
]
TEAM_BY = {t["slug"]: t for t in TEAMS}
STAGE_BY = {s["slug"]: s for s in STAGES}

# ----------------------------------------------------------------------------- page -> section
SECTION_BY_FOLDER = {"00-delivery-workflow": "journey", "01-engineering-practices": "standards", "02-system-design": "standards",
                     "03-scaling-and-reliability": "standards", "04-aws-cloud-enforcement": "aws", "05-reference-architectures": "standards",
                     "06-architecture-governance": "governance", "07-ai-engineering": "ai", "08-operating-rhythm-and-metrics": "measures",
                     "09-templates": "governance", "10-azure-cloud-enforcement": "aws", "11-azure-to-aws-migration": "aws"}
SECTION_OVERRIDE = {W + "roles-and-responsibilities.md": "teams", W + "workflow-glossary.md": "start", W + "workflow-metrics.md": "measures",
                    S05 + "architecture-committee.md": "governance", "engineering-tenets.md": "start", "how-to-propose-a-change.md": "start", "_index.md": "start"}

AWS_GROUPS = [("11-azure-to-aws-migration/", "Move from Azure to AWS"), ("04-aws-cloud-enforcement/", "Rules for running on AWS"), ("10-azure-cloud-enforcement/", "Azure reference (what we are leaving)")]
GOV_GROUPS = [("06-architecture-governance/", "Decisions and reviews"), ("08-operating-rhythm-and-metrics/architecture-committee.md", "Architecture Committee"), ("09-templates/", "Templates")]

CSS = r"""
.toplinks{display:flex;gap:2px;flex:1}
.toplinks a{padding:6px 10px;border-radius:6px;color:rgba(255,255,255,.85);font-weight:600;font-size:13px;white-space:nowrap}
.toplinks a:hover{background:rgba(255,255,255,.14);text-decoration:none;color:#fff}
.toplinks a.on{background:rgba(255,255,255,.2);color:#fff;box-shadow:inset 0 -3px 0 var(--hl,#aadc24)}
.searchbox{max-width:220px}
@media(max-width:1180px){.toplinks a{padding:6px 7px;font-size:12px}}
@media(max-width:1000px){.toplinks{display:none}}
.sm-title{font:700 11px/1 inherit;letter-spacing:.08em;text-transform:uppercase;color:#6b778c;margin:6px 12px 8px}
.sm-q{font-size:12px;color:#6b778c;margin:0 12px 10px}
.sm-grp{font:700 11px/1.3 inherit;letter-spacing:.06em;text-transform:uppercase;color:#6b778c;margin:14px 12px 4px}
.sm ul{list-style:none;margin:0;padding:0}
.sm li a{display:block;padding:5px 12px;border-radius:6px;color:#172b4d;font-size:13px;line-height:1.35}
.sm li a:hover{background:rgba(9,30,66,.07);text-decoration:none}
.sm li a.cur{background:var(--sel,#e9f2ff);font-weight:700;color:var(--navy,#0c66e4)}
#tree .sm li.step>a{display:flex;gap:8px;align-items:flex-start}
#tree .sm li.step>a b{flex:0 0 22px;height:22px;border-radius:50%;background:var(--navy,#0c66e4);color:#fff;font-size:11px;display:inline-flex;align-items:center;justify-content:center;margin-top:1px}
#tree .sm li.step>a.cur b{background:var(--hl,#aadc24);color:var(--navy,#132b5a)}
.sm li.step ul{margin:2px 0 6px 30px;border-left:2px solid #dfe1e6}
.sm li.step ul a{font-size:12.5px;color:#42526e}
.ribbon{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 14px;font-size:12.5px;color:#5e6c84}
.ribbon .lbl{font-weight:700;color:#172b4d;margin-right:4px}
.ribbon a{padding:2px 10px;border-radius:12px;background:#eef2fa;color:#132b5a;font-weight:600}
.ribbon a.on{background:var(--navy,#132b5a);color:#fff}
.nv-draft{background:#fff4d6;border:1px solid #e6c05a;border-radius:8px;padding:8px 12px;margin:0 0 12px;font-size:13px;color:#5c4300}
.nv-wait{display:inline-block;background:#fff4d6;color:#7a5200;border:1px dashed #d9a400;border-radius:6px;padding:1px 8px;font-size:12.5px;font-weight:600}
.nv-prop{display:inline-block;background:#e9f2ff;color:#0c4a9e;border-radius:6px;padding:1px 8px;font-size:12.5px;font-weight:600}
.nv-flow{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 22px;padding:0;list-style:none;counter-reset:s}
.nv-flow li{background:#fff;border:1px solid #dfe1e6;border-radius:12px;padding:14px 14px 12px;position:relative;transition:transform .2s,box-shadow .2s}
.nv-flow li:hover{transform:translateY(-3px);box-shadow:0 8px 20px rgba(19,43,90,.12)}
.nv-flow li::before{counter-increment:s;content:counter(s);position:absolute;top:-10px;left:12px;width:26px;height:26px;border-radius:50%;background:var(--navy,#132b5a);color:#fff;font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center}
.nv-flow li a{font-weight:700;font-size:15px;display:block;margin-top:8px;color:#132b5a}
.nv-flow li p{margin:6px 0 0;font-size:13px;color:#42526e}
.nv-q{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin:14px 0}
.nv-q div{border-radius:12px;padding:12px 14px;background:#f4f6fa;border:1px solid #dfe1e6;font-size:13px}
.nv-q div.now{background:#132b5a;color:#fff;border-color:#132b5a}
.nv-q b{display:block;font-size:15px;margin-bottom:4px}
.nv-q small{display:block;opacity:.85}
@media(max-width:700px){.nv-q{grid-template-columns:1fr}}
.nv-card{border:1px solid #dfe1e6;border-radius:12px;padding:14px 16px;margin:12px 0;background:#fff}
.nv-card h3{margin-top:0}
.nv-ai{border-left:4px solid var(--hl,#aadc24);background:#f7fbea}
.nv-nav{display:flex;justify-content:space-between;gap:12px;margin:26px 0 8px}
.nv-nav a{flex:1;border:1px solid #dfe1e6;border-radius:12px;padding:12px 16px;color:#132b5a;font-weight:700}
.nv-nav a small{display:block;color:#6b778c;font-weight:500}
.nv-nav a:hover{text-decoration:none;background:#f4f6fa}
.nv-nav a.next{text-align:right}
a.gl{border-bottom:1px dotted #0c66e4;color:inherit;position:relative;cursor:help;text-decoration:none}
a.gl:hover,a.gl:focus{background:#e9f2ff;text-decoration:none;outline:none}
a.gl::after{content:attr(data-tip);position:absolute;left:0;bottom:calc(100% + 8px);width:max-content;max-width:300px;background:#132b5a;color:#fff;font:500 13px/1.45 inherit;padding:8px 11px;border-radius:8px;box-shadow:0 8px 22px rgba(19,43,90,.3);opacity:0;pointer-events:none;transform:translateY(4px);transition:opacity .15s,transform .15s;z-index:20;white-space:normal}
a.gl:hover::after,a.gl:focus::after{opacity:1;transform:none}
.sixty{background:linear-gradient(135deg,#f7fbea,#eef5ff);border:1px solid #cfe3a0;border-left:6px solid var(--hl,#aadc24);border-radius:12px;padding:14px 18px 8px;margin:0 0 18px}
.sixty-h b{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#132b5a}
.sixty ul,.sixty ol{margin:6px 0 8px;padding-left:20px}.sixty li{margin:3px 0}
.nv-read{display:inline-block;margin:0 0 8px;font-size:12.5px;font-weight:700;color:#132b5a;background:#eef2fa;border-radius:12px;padding:2px 10px}
.nv-next{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:28px 0 8px;padding:14px 16px;border:1px solid #dfe1e6;border-radius:12px;background:#f7f8f9}
.nv-next b{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#132b5a;margin-right:6px}
.nv-next a{padding:4px 12px;border-radius:14px;background:#fff;border:1px solid #cfd5e2;font-weight:600;font-size:13px}
.aud-tabs{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:6px 0 18px}
.aud-tab{border:1px solid #cfd5e2;background:#fff;border-radius:22px;padding:8px 16px;font:600 14px inherit;cursor:pointer;color:#132b5a;transition:all .15s}
.aud-tab:hover{border-color:#132b5a}.aud-tab.on{background:var(--navy,#132b5a);color:#fff;border-color:var(--navy,#132b5a)}
.aud-panel{max-width:760px;margin:0 auto;background:#fff;border:1px solid #dfe1e6;border-radius:14px;padding:20px 24px}
.aud-panel[hidden]{display:none}
.aud-blurb{margin:0 0 12px;color:#42526e}
.aud-bar{height:8px;border-radius:4px;background:#e6eaf2;overflow:hidden}.aud-bar i{display:block;height:100%;width:0;background:var(--hl,#aadc24);transition:width .3s}
.aud-pc{display:block;margin:6px 0 10px;color:#6b778c}
.aud-steps{margin:0 0 14px;padding-left:0;list-style:none;counter-reset:a}
.aud-steps li{counter-increment:a;padding:6px 0;border-bottom:1px solid #eef0f4}
.aud-steps label{display:flex;gap:10px;align-items:center;cursor:pointer}
.aud-steps input{width:18px;height:18px;accent-color:#132b5a}
.aud-steps input:checked+a{text-decoration:line-through;color:#6b778c}
.an-here{display:inline-flex;align-items:center;gap:8px;margin:0 0 8px;font-size:12.5px;font-weight:700;color:#132b5a;background:#eaf6c9;border-radius:14px;padding:3px 12px}
.an-here i{width:9px;height:9px;border-radius:50%;background:#2e9d4a;animation:an-ping 1.8s infinite}
@keyframes an-ping{0%{box-shadow:0 0 0 0 rgba(46,157,74,.55)}100%{box-shadow:0 0 0 9px rgba(46,157,74,0)}}
.an-map{margin:6px 0 12px}.an-map ol{list-style:none;margin:0;padding:0;display:flex;align-items:center;position:relative}
.an-map li{flex:1;position:relative;display:flex;justify-content:center;opacity:0;animation:an-pop .4s ease forwards;animation-delay:calc(var(--i)*60ms)}
.an-map li::before{content:"";position:absolute;left:-50%;right:50%;top:50%;height:3px;background:#dfe1e6;z-index:0}
.an-map li:first-child::before{display:none}
.an-map a{position:relative;z-index:1;width:26px;height:26px;border-radius:50%;background:#fff;border:3px solid #c7d3ea;color:#6b778c;font-size:11px;font-weight:700;display:flex;align-items:center;justify-content:center;transition:transform .2s,background .2s}
.an-map a i{font-style:normal}.an-map a:hover{transform:scale(1.2);text-decoration:none}
.an-map a.done{background:var(--navy,#132b5a);border-color:var(--navy,#132b5a);color:#fff}
.an-map li:has(a.done)::before,.an-map li:has(a.cur)::before{background:var(--navy,#132b5a)}
.an-map a.cur{background:var(--hl,#aadc24);border-color:var(--navy,#132b5a);color:var(--navy,#132b5a);transform:scale(1.3);animation:an-pulse 1.8s infinite}
.an-map-t{display:block;margin-top:6px;font-size:12.5px;color:#5e6c84;font-weight:600}
@keyframes an-pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.an-rail{position:fixed;right:14px;top:50%;transform:translateY(-50%);z-index:15;padding:8px 0}
.an-rail ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:9px;position:relative;z-index:1}
.an-rail::before{content:"";position:absolute;left:50%;top:14px;bottom:14px;width:3px;margin-left:-1.5px;background:#dfe1e6;border-radius:2px}
.an-rail-fill{position:absolute;left:50%;top:14px;width:3px;margin-left:-1.5px;background:var(--hl,#aadc24);border-radius:2px;height:calc((100% - 28px)*var(--p,0));transition:height .25s}
.an-rail a{display:flex;width:22px;height:22px;border-radius:50%;background:#fff;border:2px solid #c7d3ea;color:#6b778c;font-size:10px;font-weight:700;align-items:center;justify-content:center;transition:transform .2s}
.an-rail a:hover{transform:scale(1.25);text-decoration:none}.an-rail a.done{background:var(--navy,#132b5a);border-color:var(--navy,#132b5a);color:#fff}
.an-rail a.cur{background:var(--hl,#aadc24);border-color:var(--navy,#132b5a);color:var(--navy,#132b5a);transform:scale(1.35)}
.an-rail b{font-weight:700}
@media(max-width:1250px){.an-rail{display:none}}
body.an-enter-fwd main{animation:an-fwd .32s ease}body.an-enter-back main{animation:an-back .32s ease}body.an-enter main{animation:an-fade .3s ease}
body.an-leave main{opacity:0;transform:translateX(-14px);transition:opacity .2s,transform .2s}body.an-leave-back main{transform:translateX(14px)}
@keyframes an-fwd{from{opacity:0;transform:translateX(18px)}to{opacity:1;transform:none}}
@keyframes an-back{from{opacity:0;transform:translateX(-18px)}to{opacity:1;transform:none}}
@keyframes an-fade{from{opacity:0}to{opacity:1}}
@media(prefers-reduced-motion:reduce){.an-map li{opacity:1;animation:none}body main{animation:none!important}}
"""

JS = r"""
(function(){var st=window.localStorage,K="es-aud-";if(!document.querySelector(".aud-panel"))return;
function get(a){try{return JSON.parse(st.getItem(K+a)||"[]")}catch(e){return[]}}
function put(a,v){try{st.setItem(K+a,JSON.stringify(v))}catch(e){}}
function paint(a){var p=document.querySelector('.aud-panel[data-a="'+a+'"]');if(!p)return;var done=get(a),n=+p.dataset.n;
 p.querySelectorAll("input").forEach(function(c){c.checked=done.indexOf(+c.dataset.i)>=0});
 p.querySelector(".aud-bar i").style.width=(n?100*done.length/n:0)+"%";p.querySelector(".aud-pc").textContent=done.length+" of "+n+" done";
 var next=0;for(var i=0;i<n;i++){if(done.indexOf(i)<0){next=i;break}}
 var l=p.querySelector('a[data-i="'+next+'"]'),b=p.querySelector(".aud-next");b.href=l?l.href:"#";b.textContent=done.length>=n?"All done. Read again":"Next step"}
function show(a){document.querySelectorAll(".aud-tab").forEach(function(t){t.classList.toggle("on",t.dataset.a===a)});
 document.querySelectorAll(".aud-panel").forEach(function(p){p.hidden=p.dataset.a!==a});try{st.setItem(K+"last",a)}catch(e){}paint(a)}
document.querySelectorAll(".aud-tab").forEach(function(t){t.onclick=function(){show(t.dataset.a)}});
document.querySelectorAll(".aud-steps input").forEach(function(c){c.onchange=function(){var a=c.dataset.a,v=get(a),i=+c.dataset.i,k=v.indexOf(i);
 if(c.checked&&k<0)v.push(i);if(!c.checked&&k>=0)v.splice(k,1);put(a,v);paint(a)}});
document.querySelectorAll(".aud-steps a").forEach(function(l){l.addEventListener("click",function(){var a=l.dataset.a,v=get(a),i=+l.dataset.i;if(v.indexOf(i)<0){v.push(i);put(a,v)}})});
var first=document.querySelector(".aud-tab"),last=st.getItem(K+"last");show(last&&document.querySelector('.aud-tab[data-a="'+last+'"]')?last:(first&&first.dataset.a))})();
(function(){var d=document,st=window.sessionStorage;var reduce=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
var rail=d.querySelector(".an-rail"),map=d.querySelector(".an-map"),cur=+((rail||map||{dataset:{}}).dataset.cur||0);
var last=0;try{last=+(st.getItem("an-step")||0);if(cur)st.setItem("an-step",String(cur))}catch(e){}
if(!reduce){d.body.classList.add(cur&&last&&cur>last?"an-enter-fwd":cur&&last&&cur<last?"an-enter-back":"an-enter")}
if(rail){var fill=function(){var h=d.documentElement,max=h.scrollHeight-h.clientHeight;rail.style.setProperty("--p",max>0?Math.min(1,h.scrollTop/max):0)};
 window.addEventListener("scroll",fill,{passive:true});fill()}
if(!reduce){d.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(".an-map a,.an-rail a,.nv-nav a,.nv-next a");if(!a||e.ctrlKey||e.metaKey||e.shiftKey||a.target==="_blank")return;
 var n=+(a.dataset.n||0),back=n&&cur&&n<cur||a.classList.contains("prev");e.preventDefault();d.body.classList.add("an-leave");if(back)d.body.classList.add("an-leave-back");
 setTimeout(function(){window.location.href=a.href},200)})}})();
"""



# ----------------------------------------------------------------------------- glossary, 60-second card, reading time
_TAG = re.compile(r"(<[^>]+>)")
_SKIP = {"code", "pre", "a", "h1", "h2", "h3", "h4", "h5", "h6", "script", "style", "button", "kbd"}


def parse_glossary(md: str) -> list:
    """Rows of the glossary table: Term | Plain meaning | Where it appears."""
    out = []
    for line in md.replace("\r\n", "\n").split("\n"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or cells[0].lower() == "term" or set(cells[0]) <= set("-: "):
            continue
        term = re.sub(r"[`*_]", "", cells[0]).strip()
        meaning = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", re.sub(r"[`*_]", "", cells[1])).strip()
        if term and meaning:
            out.append((term, meaning))
    return out


def glossarise_html(h: str, terms: list, href: str) -> str:
    """Wrap the first use of each term (outside code, links and headings) in a tooltip link to the glossary."""
    if not terms:
        return h
    meaning = dict(terms)
    ordered = sorted(meaning, key=len, reverse=True)
    pat = re.compile(r"(?<![\w-])(" + "|".join(re.escape(x) for x in ordered) + r")(?![\w-])")
    done, depth, out = set(), 0, []
    for part in _TAG.split(h):
        if part.startswith("<"):
            m = re.match(r"<(/?)([A-Za-z0-9]+)", part)
            if m and m.group(2).lower() in _SKIP and not part.endswith("/>"):
                depth = depth + 1 if not m.group(1) else max(0, depth - 1)
            out.append(part)
        elif depth:
            out.append(part)
        else:
            def sub(m):
                w = m.group(1)
                if w in done:
                    return w
                done.add(w)
                return f'<a class="gl" tabindex="0" href="{href}" data-tip="{esc(meaning[w])}">{w}</a>'
            out.append(pat.sub(sub, part))
    return "".join(out)


_SIXTY = re.compile(r'<h2 id="[^"]*">\s*In 60 seconds\s*</h2>(.*?)(?=<h2 |\Z)', re.S | re.I)


def sixty_card(body: str) -> str:
    """Move the '## In 60 seconds' section to the top of the page as a highlighted card."""
    m = _SIXTY.search(body)
    if not m:
        return body
    card = f'<aside class="sixty"><div class="sixty-h"><b>In 60 seconds</b></div>{m.group(1)}</aside>'
    return card + body[:m.start()] + body[m.end():]


def read_minutes(md: str) -> int:
    return max(1, round(len(re.findall(r"\w+", md or "")) / 200))


# n:... = a generated page; other entries are page paths under pages/. Paths that do not exist are skipped at build time.
AUDIENCES = [
    ("newbie", "New graduate", "You have just finished college. Start with the words and the big picture before the rules.",
     ["glossary.md", "engineering-tenets.md", "n:journey", W + "one-ewr-start-to-finish.md", S01 + "code-quality-and-review.md", S01 + "testing-strategy.md", "07-ai-engineering/kiro-spec-driven-development.md", W + "fast-lane-hotfix-and-small-changes.md"]),
    ("engineer", "Software engineer", "You build and ship code. Start with what a good change looks like.",
     ["n:stage:build", W + "build-and-quality-gates.md", S01 + "code-quality-and-review.md", S01 + "testing-strategy.md", S01 + "ci-cd-and-deployment-safety.md", S01 + "security-engineering.md", "07-ai-engineering/kiro-and-copilot-operating-model.md", "07-ai-engineering/ai-code-security-and-data-rules.md"]),
    ("senior", "Seasoned engineer or architect", "You shape designs and decisions. Start with how choices are classified and reviewed.",
     [S04 + "one-way-and-two-way-doors.md", S04 + "design-review-process.md", S04 + "bar-raising.md", S02 + "resilience-patterns.md", S02 + "availability-and-disaster-recovery.md", S01 + "observability-and-slos.md", "04-aws-cloud-enforcement/well-architected-reviews.md", "11-azure-to-aws-migration/migration-strategy-and-waves.md"]),
    ("sese", "Systems engineer or solution architect", "You decompose requirements, design and estimate. Start with the plan and the design.",
     [W + "ewp-engineering-work-plan.md", W + "design-documents-and-rom-estimates.md", "09-templates/rom-estimate-template.md", "09-templates/light-design-template.md", "09-templates/design-document-template.md", S01B + "requirements-and-estimation.md", S04 + "design-review-process.md", "07-ai-engineering/requirements-and-design-assistant.md"]),
    ("manager", "Engineering manager or program manager", "You plan, track and report. Start with the quarter and the numbers.",
     ["n:journey", W + "quarterly-cadence-and-pi-planning.md", W + "ewr-intake-and-triage.md", S05 + "weekly-status-report.md", S05 + "biweekly-project-update.md", S05 + "team-scorecard.md", S05 + "engineering-metrics-anti-patterns.md"]),
    ("leader", "Leader", "You set direction and sponsor change. Start with the five-minute view.",
     ["leaders-in-5-minutes.md", "n:journey", "11-azure-to-aws-migration/migration-governance-and-reporting.md", "07-ai-engineering/ai-first-adoption-roadmap.md", S05 + "dora-metrics-explained.md", S05 + "choosing-metrics-by-team-type.md", S05 + "architecture-committee.md"]),
    ("joiner", "New joiner at Cubic", "You are new to this company. Start with how work flows here and who does what.",
     ["glossary.md", "engineering-tenets.md", "how-to-propose-a-change.md", "n:journey", "n:teams", W + "one-ewr-start-to-finish.md", S05 + "weekly-status-report.md"]),
]

# ----------------------------------------------------------------------------- model
class Nav:
    def __init__(self, pages, home, rel_link, page_cls):
        self.pages, self.home, self.rel_link, self.Page = pages, home, rel_link, page_cls
        self.by_rel = {p.id[2:]: p for p in pages if p.kind == "handbook" and p.id.startswith("h:")}
        self.gen: dict = {}
        self.stage_of: dict = {}                         # rel -> list of stage indexes (journey reading + rules)
        for i, s in enumerate(STAGES):
            for r in s["pages"] + s["rules"]:
                self.stage_of.setdefault(r, []).append(i)
        self._make_pages()

    # -- sections
    def section_of(self, p) -> str:
        if p.id in ("n:journey",) or p.id.startswith("n:stage:"):
            return "journey"
        if p.id.startswith("n:team"):
            return "teams"
        if p.id == "n:standards":
            return "standards"
        if p.kind != "handbook":
            return "start"
        rel = p.id[2:]
        if rel in SECTION_OVERRIDE:
            return SECTION_OVERRIDE[rel]
        return SECTION_BY_FOLDER.get(rel.split("/")[0], "start")

    def href(self, frm, rel_or_page) -> str:
        q = rel_or_page if hasattr(rel_or_page, "out") else self.by_rel.get(rel_or_page)
        return self.rel_link(frm, q.out) if q else ""

    def link(self, frm, rel, label=None) -> str:
        q = self.by_rel.get(rel)
        if not q:
            return ""
        return f'<a href="{self.rel_link(frm, q.out)}">{esc(label or q.title)}</a>'

    # -- generated pages
    def _make_pages(self):
        P = self.Page
        def mk(pid, title, out, idx=False):
            pg = P(id=pid, title=title, kind="generated", out=out, parent=self.home, is_index=idx, meta={"wide": True})
            self.gen[pid] = pg
            self.pages.append(pg)
            return pg
        self.j = mk("n:journey", "The journey", "journey/index.html", True)
        self.stage_pages = [mk(f"n:stage:{s['slug']}", f"{i+1}. {s['name']}", f"journey/{s['slug']}.html") for i, s in enumerate(STAGES)]
        self.t = mk("n:teams", "Teams", "teams/index.html", True)
        self.team_pages = [mk(f"n:team:{t['slug']}", t["name"], f"teams/{t['slug']}.html") for t in TEAMS]
        self.std = mk("n:standards", "Standards by stage", "standards/index.html", True)
        self.comp = mk("n:components", "Animated components", "components/index.html")
        self.comp.html_body = self._components_html()
        self.j.html_body = self._journey_html()
        for i, pg in enumerate(self.stage_pages):
            pg.html_body = self._stage_html(i, pg)
        self.t.html_body = self._teams_html()
        for i, pg in enumerate(self.team_pages):
            pg.html_body = self._team_html(i, pg)
        self.std.html_body = self._standards_html()

    # -- fragments
    @staticmethod
    def wait(txt=AWAIT) -> str:
        return f'<span class="nv-wait">{esc(txt)}</span>'

    def _journey_html(self) -> str:
        pg = self.j
        cards = "".join(f'<li><a href="{self.rel_link(pg, sp.out)}">{esc(s["name"])}</a><p>{esc(s["purpose"].split(". ")[0])}.</p></li>'
                        for s, sp in zip(STAGES, self.stage_pages))
        return (
            "<p>This page shows how work moves at Cubic, from the first plan to a running service. Each of the ten steps below has its own page, and every page has the same sections in the same order. A reader who has understood one step can therefore read the rest quickly.</p>"
            "<h2>How the quarters overlap</h2>"
            "<p>Cubic names a quarter by calendar year and quarter, so CY26 Q4 means calendar year 2026, quarter 4. In CY26 Q4, engineering works on the scope of CY27 Q1 and also validates the work from CY26 Q3. The three boxes below show that overlap.</p>"
            '<div class="nv-q"><div><b>CY26 Q3</b>Last quarter<small>Its work is validated now and made ready for launch to production.</small></div>'
            '<div class="now"><b>CY26 Q4</b>This quarter<small>Engineering validates CY26 Q3 and works on CY27 Q1.</small></div>'
            '<div><b>CY27 Q1</b>Next quarter<small>Its scope is worked on now, so that teams are ready when it starts.</small></div></div>'
            "<h2>The ten steps</h2>"
            "<p>The steps run in order. The last step feeds the first one, because what the teams learn decides what the next quarterly plan should contain.</p>"
            f'<ol class="nv-flow">{cards}</ol>'
            "<h2>Two changes that run through every step</h2>"
            "<p>The first change is the move from Azure to AWS. The second change is the use of artificial intelligence (AI) in each step, with the AWS tool Kiro and with GitHub Copilot. "
            f'Each step page shows, side by side, how the step works today and how AI could take part. Anything about AI is marked <span class="nv-prop">{PROPOSED}</span> until Cubic approves it.</p>')

    def _stage_html(self, i, pg) -> str:
        s = STAGES[i]
        ribbon = self.rail(pg, i) + self.here(pg) + self.minimap(pg, i)
        confirmed = [tm["slug"] for tm in TEAMS if s["slug"] in tm["stages"]]
        teams = ", ".join(f'<a href="{self.rel_link(pg, self.team_pages[[t["slug"] for t in TEAMS].index(k)].out)}">{esc(TEAM_BY[k]["name"])}</a>' for k in confirmed)
        read = "".join(f"<li>{self.link(pg, r)}</li>" for r in s["pages"] if r in self.by_rel)
        rules = "".join(f"<li>{self.link(pg, r)}</li>" for r in s["rules"] if r in self.by_rel)
        learn = "".join(f'<li><a href="{u}">{esc(t)}</a></li>' for t, u in s["learn"])
        ai_text, ai_tool, ai_ref = s["ai"]
        ai_ref_html = f' To learn more, read the reference at this address: <a href="{ai_ref[1]}">{esc(ai_ref[1])}</a>.' if ai_ref else ""
        learn_html = ""
        if learn:
            learn_html = ("<h2>To learn more</h2><p>These public AWS pages explain the AWS ideas used in this step. Read the reference at each address if you want more detail.</p>"
                          f"<ul>{learn}</ul>")
        prev_ = self.stage_pages[i - 1] if i else None
        next_ = self.stage_pages[i + 1] if i < len(STAGES) - 1 else self.stage_pages[0]
        nav = ('<div class="nv-nav">' + (f'<a href="{self.rel_link(pg, prev_.out)}"><small>Previous step</small>{esc(prev_.title)}</a>' if prev_ else "<span></span>")
               + f'<a class="next" href="{self.rel_link(pg, next_.out)}"><small>{"Next step" if i < len(STAGES) - 1 else "Back to the first step"}</small>{esc(next_.title)}</a></div>')
        today = self._today(i)
        return (
            ribbon
            + f"<h2>What this step is for</h2><p>{esc(s['purpose'])}</p>"
            + (f"<h2>Who does the work</h2><p>{teams}. Each team page says what that team does.</p>" if confirmed else "")
            + self._io(s)
            + (f"<h2>How it works today</h2>{today}" if today else "")
            + f"<h2>How AI takes part</h2><div class='nv-card nv-ai'><p><span class='nv-prop'>{PROPOSED}</span></p><p>{esc(ai_text)}</p><p><b>Tool:</b> {esc(ai_tool)}.{ai_ref_html}</p></div>"
            + "<h2>Who decides</h2><p>A person, and not the AI, must accept or reject what the AI produces in this step.</p>"
            + f"<h2>How we measure the step</h2><p>Every measure belongs to one of four levels: engineering, delivery, process and people. The <a href=\"{self.rel_link(pg, self.by_rel['08-operating-rhythm-and-metrics/_index.md'].out) if '08-operating-rhythm-and-metrics/_index.md' in self.by_rel else '#'}\">Measures section</a> explains each level and who reviews it.</p>"
            + ("<h2>Pages to read for this step</h2><p>These pages describe the step in more detail. They were drafted with AI assistance and are awaiting an audit, so treat their numbers and rules as proposals.</p>"
               f"<ul>{read}</ul>" if read else "")
            + ("<h2>Rules that apply</h2><p>These pages hold the engineering rules that protect this step. They are also awaiting an audit.</p>"
               f"<ul>{rules}</ul>" if rules else "")
            + learn_html + nav)

    def _io(self, s) -> str:
        parts = []
        if s.get("inputs"):
            parts.append(f"<p><b>Comes in:</b> {esc(s['inputs'])}</p>")
        if s.get("outputs"):
            parts.append(f"<p><b>Goes out:</b> {esc(s['outputs'])}</p>")
        return "<h2>What comes in and what goes out</h2><div class='nv-card'>" + "".join(parts) + "</div>" if parts else ""

    def _today(self, i) -> str:
        s = STAGES[i]
        known = {
            "quarterly-planning": "Cubic holds PI planning once per quarter, and the program team manages the process. In CY26 Q4, the quarter now running, engineering works on CY27 Q1 scope and validates the work from CY26 Q3.",
            "receive-work-ewr": "The program team sends work to engineering as an EWR.",
            "plan-the-work-ewp": "An EWR is broken down into an EWP. Inside the EWP, solution architects and the system engineering team decompose the requirements.",
            "design-and-estimate": "Inside the EWP, solution architects and the system engineering team write the design document and give boilerplate and ROM estimates.",
            "organise-the-work": "Engineering work starts under a capability, for example UMB, as work items and tasks.",
            "validate": "Engineering validates the work done in an earlier quarter, so it is ready for launch to production.",
        }.get(s["slug"])
        return f"<div class='nv-card'><p>{esc(known)}</p></div>" if known else ""

    def _teams_html(self) -> str:
        pg = self.t
        rows = ""
        for tm, tp in zip(TEAMS, self.team_pages):
            known = esc(tm["known"])
            rows += f'<tr><td><a href="{self.rel_link(pg, tp.out)}">{esc(tm["name"])}</a></td><td>{known}</td></tr>'
        head = ["Team"] + [f"{i+1}" for i in range(len(STAGES))]
        grid = ""
        for tm in TEAMS:
            cells = "".join(f"<td>{'●' if STAGES[i]['slug'] in tm['stages'] else ''}</td>" for i in range(len(STAGES)))
            grid += f"<tr><td>{esc(tm['name'])}</td>{cells}</tr>"
        return (
            "<p>Cubic has seven teams that work together on the journey. This page introduces each team in one sentence, using only what has been confirmed, and then shows which steps each team works in.</p>"
            f"<table><thead><tr><th>Team</th><th>What we know</th></tr></thead><tbody>{rows}</tbody></table>"
            "<h2>Which team works in which step</h2><p>A dot means the team works in that step, as confirmed. The step numbers match the ten steps on the journey page.</p>"
            f"<table><thead><tr>{''.join(f'<th>{h}</th>' for h in head)}</tr></thead><tbody>{grid}</tbody></table>"
            f"<p>The six reader roles are software engineer, software architect, principal engineer, reliability and DevOps engineer, engineering manager and program manager. {self.link(pg, W + 'roles-and-responsibilities.md', 'The roles page')} describes them and is awaiting an audit.</p>")

    def _team_html(self, i, pg) -> str:
        tm = TEAMS[i]
        stg = "".join(f'<li><a href="{self.rel_link(pg, self.stage_pages[[s["slug"] for s in STAGES].index(k)].out)}">{esc(STAGE_BY[k]["name"])}</a></li>' for k in tm["stages"])
        return (
            f"<h2>What this team is responsible for</h2><p>{esc(tm['known'])}</p>"
            + (f"<h2>Which steps the team works in</h2><ul>{stg}</ul>" if stg else "")
            + f"<h2>How AI helps the team</h2><p>AI is proposed for every step on the <a href=\"{self.rel_link(pg, self.j.out)}\">journey page</a>. <span class='nv-prop'>{PROPOSED}</span></p>")

    def _components_html(self) -> str:
        out = ("<p>This page shows the four animated blocks that authors can use in any page. Each example below is an illustration of the syntax and is not a statement about Cubic. "
               "The full syntax is in the file docs/animated-blocks.md in the repository.</p>")
        for kind, title, spec in A.SAMPLES:
            out += f"<h2>{esc(title)}</h2>" + A.render(kind, spec) + f"<details><summary>The text that produces it</summary><pre>{esc(kind + chr(10) + spec)}</pre></details>"
        return out

    def _standards_html(self) -> str:
        pg = self.std
        out = ("<p>Every engineering rule protects one step of the journey. This page lists the rules step by step, so an engineer who is working on a step finds all its rules in one place. "
               "All pages here were drafted with AI assistance and are awaiting an audit.</p>")
        seen = set()
        for i, s in enumerate(STAGES):
            items = [r for r in s["rules"] + s["pages"] if r in self.by_rel]
            if not items:
                continue
            out += f'<h2>{i+1}. {esc(s["name"])}</h2><ul>' + "".join(f"<li>{self.link(pg, r)}</li>" for r in items) + "</ul>"
            seen.update(items)
        rest = [p for r, p in self.by_rel.items() if self.section_of(p) == "standards" and r not in seen and not p.is_index]
        if rest:
            out += "<h2>Reference material</h2><p>These pages teach a pattern and do not belong to one step.</p><ul>" + "".join(
                f'<li><a href="{self.rel_link(pg, p.out)}">{esc(p.title)}</a></li>' for p in rest) + "</ul>"
        return out


    # ------------------------------------------------------------------ animated navigation
    def minimap(self, cur, i) -> str:
        nodes = "".join(
            f'<li style="--i:{k}"><a href="{self.rel_link(cur, sp.out)}" data-n="{k + 1}" title="{esc(STAGES[k]["name"])}" aria-label="Step {k + 1}: {esc(STAGES[k]["name"])}"'
            f'{" aria-current=step" if k == i else ""} class="{"cur" if k == i else ("done" if k < i else "")}"><i>{k + 1}</i></a></li>'
            for k, sp in enumerate(self.stage_pages))
        return (f'<nav class="an-map" aria-label="The ten journey steps" data-cur="{i + 1}"><ol>{nodes}</ol>'
                f'<span class="an-map-t">Step {i + 1} of {len(STAGES)}: {esc(STAGES[i]["name"])}</span></nav>')

    def rail(self, cur, i) -> str:
        dots = "".join(f'<li><a href="{self.rel_link(cur, sp.out)}" data-n="{k + 1}" title="{k + 1}. {esc(STAGES[k]["name"])}" aria-label="Step {k + 1}: {esc(STAGES[k]["name"])}"'
                       f' class="{"cur" if k == i else ("done" if k < i else "")}"><b>{k + 1}</b></a></li>' for k, sp in enumerate(self.stage_pages))
        return f'<aside class="an-rail" aria-label="Journey progress" data-cur="{i + 1}"><i class="an-rail-fill"></i><ol>{dots}</ol></aside>'

    def here(self, cur) -> str:
        sec = self.section_of(cur)
        label = next((l for k, l, q in TOP if k == sec), "")
        step = ""
        if cur.kind == "handbook" and cur.id[2:] in self.stage_of:
            k = self.stage_of[cur.id[2:]][0]
            step = f" &middot; Step {k + 1} of {len(STAGES)}: {esc(STAGES[k]['name'])}"
        return f'<span class="an-here"><i></i>You are here: {esc(label)}{step}</span>'

    # ------------------------------------------------------------------ site-wide additions
    def _glossary_terms(self):
        g = self.by_rel.get("glossary.md")
        return parse_glossary(g.md) if g is not None else []

    def prepare_body(self, cur, body: str) -> str:
        """60-second card first, then glossary tooltips on the rest of the page."""
        if cur.kind != "handbook" or cur.parent is None:
            return body
        body = sixty_card(body)
        if cur.id[2:] == "glossary.md":
            return body
        if not hasattr(self, "_terms"):
            self._terms = self._glossary_terms()
        return glossarise_html(body, self._terms, self.href(cur, "glossary.md"))

    def whatnext(self, cur) -> str:
        if cur.kind != "handbook" or cur.is_index or cur.parent is None:
            return ""
        rel = cur.id[2:]
        links = []
        if rel in self.stage_of:
            i = self.stage_of[rel][0]
            nxt = self.stage_pages[(i + 1) % len(STAGES)]
            links.append(f'<a href="{self.rel_link(cur, nxt.out)}">Next journey step: {esc(nxt.title)}</a>')
            links.append(f'<a href="{self.rel_link(cur, self.stage_pages[i].out)}">Back to step {i + 1}: {esc(STAGES[i]["name"])}</a>')
        else:
            sec = self.section_of(cur)
            hub = {"journey": self.j, "teams": self.t, "standards": self.std}.get(sec)
            if hub is not None:
                links.append(f'<a href="{self.rel_link(cur, hub.out)}">Back to {esc(hub.title)}</a>')
            elif cur.parent is not None and cur.parent.parent is not None:
                links.append(f'<a href="{self.rel_link(cur, cur.parent.out)}">More in {esc(cur.parent.title)}</a>')
        links.append(f'<a href="{self.rel_link(cur, self.j.out)}">See the whole journey</a>')
        return '<div class="nv-next"><b>What next</b>' + "".join(links) + "</div>"

    def picker(self, frm) -> str:
        """Start here: seven audiences, each with a short path of tickable steps. Progress is kept in the browser."""
        tabs, panels = [], []
        for k, (aid, name, blurb, path) in enumerate(AUDIENCES):
            steps = []
            for ref in path:
                q = self.gen.get(ref) if ref.startswith("n:") else self.by_rel.get(ref)
                if q is not None:
                    steps.append((q.title if not ref.startswith("n:stage") else q.title, self.rel_link(frm, q.out)))
            if len(steps) < 3:
                continue
            tabs.append(f'<button type="button" class="aud-tab" data-a="{aid}">{esc(name)}</button>')
            lis = "".join(f'<li><label><input type="checkbox" data-a="{aid}" data-i="{i}"><a href="{h}" data-a="{aid}" data-i="{i}">{esc(tt)}</a></label></li>'
                          for i, (tt, h) in enumerate(steps))
            panels.append(f'<div class="aud-panel" data-a="{aid}" data-n="{len(steps)}" hidden><p class="aud-blurb">{esc(blurb)}</p>'
                          f'<div class="aud-bar"><i></i></div><small class="aud-pc">0 of {len(steps)} done</small>'
                          f'<ol class="aud-steps">{lis}</ol><a class="ln-btn pri aud-next" href="#">Next step</a></div>')
        if not tabs:
            return ""
        return ('<section id="start" class="rm-sec"><div class="rm-h rv"><span>Start here</span><h2>Pick who you are</h2>'
                '<p>Each path is a short list of pages in a sensible order. Tick a step when you have read it, and the Next step button takes you to the first one you have not done.</p></div>'
                f'<div class="aud-tabs" role="tablist">{"".join(tabs)}</div><div class="aud-panels">{"".join(panels)}</div></section>')

    def fit(self, frm) -> str:
        return ('<section class="rm-sec"><div class="rm-h rv"><span>How this site fits together</span><h2>Three ways to look at the same work</h2></div>'
                '<div class="rm-cards">'
                '<div class="rm-card rv"><small>The top bar</small><p>Where to look. Eight sections, each answering one question.</p></div>'
                '<div class="rm-card rv"><small>The six stops</small><p>Why it matters. The roadmap below takes you from one way of working to measuring and improving.</p></div>'
                f'<div class="rm-card rv"><small>The ten steps</small><p>How work flows, from the quarterly plan to learning from what happened.</p><a class="jr-link" href="{self.rel_link(frm, self.j.out)}">Open the journey &rarr;</a></div>'
                '</div></section>')

    # ------------------------------------------------------------------ chrome
    def topbar(self, cur, root) -> str:
        sec = self.section_of(cur)
        hub = {"start": f"{root}index.html", "journey": f"{root}journey/index.html", "teams": f"{root}teams/index.html",
               "standards": f"{root}standards/index.html", "aws": f"{root}11-azure-to-aws-migration/index.html",
               "ai": f"{root}07-ai-engineering/index.html", "governance": f"{root}06-architecture-governance/index.html",
               "measures": f"{root}08-operating-rhythm-and-metrics/index.html"}
        return '<nav class="toplinks">' + "".join(
            f'<a href="{hub[k]}" title="{esc(q)}"{" class=on" if k == sec else ""}>{esc(lbl)}</a>' for k, lbl, q in TOP) + "</nav>"

    DRAFT = ('<div class="nv-draft"><b>Draft.</b> This page was written with AI assistance. Its numbers, thresholds and rules are proposals '
             'until the owning Cubic team approves them, and any term not explained here is awaiting confirmation.</div>')

    def ribbon(self, cur) -> str:
        if cur.kind != "handbook" or cur.is_index:
            return ""
        mins = f'<p class="nv-read">About {read_minutes(cur.md)} min read</p>'
        here = self.here(cur)
        if cur.id[2:] not in self.stage_of:
            return here + mins + self.DRAFT
        i = self.stage_of[cur.id[2:]][0]
        return self.rail(cur, i) + here + self.minimap(cur, i) + mins + self.DRAFT

    def menu(self, cur) -> str:
        sec = self.section_of(cur)
        title = next(l for k, l, q in TOP if k == sec)
        quest = next(q for k, l, q in TOP if k == sec)
        head = f'<div class="sm"><div class="sm-title">{esc(title)}</div><div class="sm-q">{esc(quest)}</div>'
        a = lambda p, t=None: f'<li><a href="{self.rel_link(cur, p.out)}"{" class=cur" if p is cur else ""}>{esc(t or p.title)}</a></li>'
        ar = lambda r: a(self.by_rel[r]) if r in self.by_rel else ""
        body = ""
        if sec == "journey":
            body += f'<ul>{a(self.j, "Overview of the ten steps")}</ul><ul style="margin-top:6px">'
            for i, (s, sp) in enumerate(zip(STAGES, self.stage_pages)):
                active = cur is sp or (cur.kind == "handbook" and cur.id[2:] in s["pages"] and self.section_of(cur) == "journey")
                sub = ""
                if active:
                    sub = "<ul>" + "".join(ar(r) for r in s["pages"]) + "</ul>"
                body += f'<li class="step"><a href="{self.rel_link(cur, sp.out)}"{" class=cur" if cur is sp else ""}><b>{i+1}</b><span>{esc(s["name"])}</span></a>{sub}</li>'
            body += "</ul>"
            if W + "_index.md" in self.by_rel:
                body += f'<div class="sm-grp">About this section</div><ul>{ar(W + "_index.md")}</ul>'
        elif sec == "teams":
            body += f'<ul>{a(self.t, "All seven teams")}' + "".join(a(tp) for tp in self.team_pages) + "</ul>"
            body += f'<div class="sm-grp">Roles</div><ul>{ar(W + "roles-and-responsibilities.md")}</ul>'
        elif sec == "standards":
            body += f'<ul>{a(self.std, "Rules by step")}</ul>'
            for i, s in enumerate(STAGES):
                items = [r for r in s["rules"] if r in self.by_rel]
                if items:
                    body += f'<div class="sm-grp">{i+1}. {esc(s["name"])}</div><ul>' + "".join(ar(r) for r in items) + "</ul>"
            used = {r for s in STAGES for r in s["rules"]}
            rest = [p for r, p in self.by_rel.items() if self.section_of(p) == "standards" and r not in used and not p.is_index]
            body += '<div class="sm-grp">Reference material</div><ul>' + "".join(a(p) for p in rest) + "</ul>"
        elif sec in ("aws", "governance"):
            groups = AWS_GROUPS if sec == "aws" else GOV_GROUPS
            for pref, label in groups:
                items = [p for r, p in self.by_rel.items() if r.startswith(pref) and self.section_of(p) == sec]
                items.sort(key=lambda p: (not p.is_index, p.meta.get("order", 999)))
                if items:
                    body += f'<div class="sm-grp">{esc(label)}</div><ul>' + "".join(a(p) for p in items) + "</ul>"
        elif sec in ("ai", "measures"):
            pref = "07-ai-engineering/" if sec == "ai" else S05
            items = [p for r, p in self.by_rel.items() if r.startswith(pref) and self.section_of(p) == sec]
            items.sort(key=lambda p: (not p.is_index, p.meta.get("order", 999)))
            body += "<ul>" + "".join(a(p) for p in items) + "</ul>"
        else:  # start
            body += f'<ul><li><a href="{self.rel_link(cur, self.home.out)}"{" class=cur" if cur is self.home else ""}>Home</a></li>'
            body += "".join(ar(r) for r in ("glossary.md", "leaders-in-5-minutes.md", "engineering-tenets.md", "how-to-propose-a-change.md", W + "workflow-glossary.md")) + "</ul>"
        others = ('<div class="sm-grp">Other sections</div><ul>' + "".join(
            f'<li><a href="{self.rel_link(cur, self.home.out).rsplit("index.html", 1)[0] + {"start": "index.html", "journey": "journey/index.html", "teams": "teams/index.html", "standards": "standards/index.html", "aws": "11-azure-to-aws-migration/index.html", "ai": "07-ai-engineering/index.html", "governance": "06-architecture-governance/index.html", "measures": "08-operating-rhythm-and-metrics/index.html"}[k]}">{esc(l)}</a></li>'
            for k, l, q in TOP if k != sec) + "</ul>")
        return head + body + others + "</div>"
