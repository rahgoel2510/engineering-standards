---
title: AI-First Adoption Roadmap
labels: ai, roadmap, adoption, kiro
status: draft
owner: TBD
---

Becoming AI-first with Kiro is a change in how teams plan, build and validate. It will not happen from an announcement. This page lays out four phases, how we measure progress, what leadership does and what engineering teams do, and the risks to watch. Timing follows our quarterly rhythm.

> **Tenet:** Move at the pace evidence allows. Each phase ends with a decision based on results, not on enthusiasm.

## In 60 seconds

- **Why it matters:** A "use it everywhere" mandate with no baseline gives high usage and no change in defects. Leaders then wrongly decide the tool does not work.
- **What you do:**
    1. Run four phases: pilot teams, steering baseline, scaling, review.
    2. End each phase with a recorded go or no-go decision.
    3. Take a baseline first: lead time, validation defects, review time.
    4. Record each team's maturity stage, M1 to M3, every quarter.
    5. Measure outcomes, and never rank individuals by AI usage.
- **Try it:** Write your team's maturity stage for planning, build and validation. Then record one baseline number (no tool needed).
- **Start with:** [AI Pilots and Innovation Process](ai-pilots-and-innovation.md), for how Phase 1 pilots are proposed.

## Why this matters

A new tool arrives with a mandate: "use it everywhere by next quarter". Teams install it, tick a box and keep working as before. Usage numbers look great. Defects do not move. Six months later, leaders conclude the tool does not work. The real failure was a rollout with no baseline, no owner and no measure.

A roadmap prevents that. It states what must be true before each step.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | AI-first adoption proceeds in phases; each phase has entry criteria, exit criteria and a recorded go or no-go decision | Roadmap decision log (owner TBD); Architecture Committee notes |
| Must | Phase 1 uses named pilot teams under an approved pilot proposal with a baseline and an exit review | Pilot proposal and exit decision per [7 rules](ai-pilots-and-innovation.md) |
| Must | Each team records its maturity stage (M1 to M3) per workflow and reviews it each quarter | Team Scorecard AI adoption section |
| Should | Adoption is measured by outcome measures (defect escape, lead time, review time, validation findings) alongside usage, and no individual is ranked by AI usage | Scorecard; quarterly review |
| Must | Moving any workflow to M3 (agentic) requires a security review and an Architecture Committee decision | Committee record; [Agent and Tool Guardrails](agent-and-tool-guardrails.md) checklist |

## The four phases

```diagram
title: AI-first roadmap with Kiro
caption: Learn safely | Share the rules | Spread what works | Check and adjust
stages: Phase 1 Pilot teams ~ 4 to 6 weeks, baseline taken | Phase 2 Steering baseline ~ org rules in .kiro/steering | Phase 3 Scaling ~ one wave of teams per quarter | Phase 4 Review ~ every quarter, then repeat
band: Each phase ends with a decision. Leadership decides to go on, hold or stop. Teams bring evidence.
cols: M1 Assisted | M2 Integrated | M3 Agentic, only after security review
```

### Phase 1: pilot teams

Goal: learn how Kiro works on our real EWPs.

- Pick two or three teams with different work: for example one on UMB, one on migration work, one on a service team.
- Each team writes a pilot proposal ([Template: AI Pilot Proposal](../09-templates/ai-pilot-template.md)).
- Take a baseline before starting: lead time, defects found in validation, review time. Use real numbers or write TBD.
- Run 4 to 6 weeks with a small scope: Feature specs and bugfix specs only. No Quick Spec for risky work.
- Exit review: what worked, what failed, what we would change, go or no-go.

### Phase 2: steering baseline

Goal: write the shared rules before many more people start.

- Turn pilot learnings into the org steering baseline. See [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md).
- Name the baseline owner. Set up the one-source rule for Kiro and Copilot files ([Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md)).
- Build the MCP allow-list and the licence process (owners TBD).
- Write the AI-use lines for the work item, PR and design templates.
- Exit: baseline merged, owner named, templates updated.

### Phase 3: scaling

Goal: spread in waves with support.

- One wave per quarter, aligned to PI planning. Choose teams in PI planning so capacity is planned, not squeezed.
- Each wave gets a short onboarding: the spec flow, steering, review rules and data rules. See [AI Code Security and Data Rules](ai-code-security-and-data-rules.md).
- Each wave names a champion. A champion answers questions and collects friction points.
- Add hooks gradually, reviewed like code.
- Exit: the wave's teams reach M2 for at least one workflow, and their scorecard shows stable or better outcomes.

### Phase 4: review

Goal: keep the practice healthy.

- Each quarter: review measures, steering changes, incidents involving AI, licence use and the tool list.
- Retire rules and hooks that no longer earn their place.
- Re-check the model and region decisions (TBD) against vendor changes.
- Decide whether any workflow is ready to consider M3.

## Maturity stages

We use the maturity stages from [AI-SDLC](ai-sdlc.md), which owns the scale: M1 Assisted, M2 Integrated, M3 Agentic.

| Level | What it looks like with Kiro | Move up when |
|-------|------------------------------|--------------|
| M1 | Individuals use Kiro or Copilot for chat and drafting. No shared practice | Usage is steady and the team shares tips and pitfalls |
| M2 | Specs are the normal path for EWP work. Steering and hooks are in the repo. AI pre-review runs in CI | Defect escape and review load are steady or better for two quarters |
| M3 | Scoped agents run multi-step tasks in a sandbox and open PRs for human merge | Security review and Architecture Committee decision; never by default |

The aim for most teams in the first year is M2 for planned feature work. M3 is optional and earned.

## Success measures

Do not invent targets. Take a baseline, then set targets with the team. All numbers below are TBD until measured.

| Measure | Why | Baseline | Target |
|---------|-----|----------|--------|
| Defects found in validation per EWP | Shows build quality reaching the next quarter | TBD | TBD |
| Lead time from approved EWP to merged work | Shows flow | TBD | TBD |
| Review time per pull request | Shows load on reviewers | TBD | TBD |
| Share of feature PRs with a linked approved spec | Shows the practice is real | TBD | TBD |
| Incidents with AI as a contributing factor | Shows risk | TBD | Fewer, and each one learned from |
| Engineer survey: is this useful? | Shows trust | TBD | TBD |

Warning measures: lines generated, suggestions accepted, prompts per day. These reward volume. See [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md).

## Who does what

| Leadership | Engineering teams |
|------------|-------------------|
| Names an accountable owner for the roadmap | Run pilots and report results honestly |
| Funds licences and protects learning time | Keep specs, steering and hooks current |
| Makes go or no-go calls from evidence | Keep human gates, even under deadline pressure |
| Asks for outcome measures, not usage counts | Share what failed, not only what worked |
| Removes blockers in access, tooling and policy | Flag risks and incidents early |
| Does not set a date before the phase exit is met | Say "not ready" when it is true |

## Risks and what we do about them

| Risk | What it looks like | Response |
|------|--------------------|----------|
| Review overload | PR volume rises; reviewers rubber-stamp | Cap diff size; spec review before code review; track review time |
| Quality drift | Generated tests mirror generated code | [AI-SDLC](ai-sdlc.md): human-verified test per requirement |
| Data leak | Secrets or customer data in prompts or specs | Data rules; secret scanning; training |
| Tool lock-in | All rules and habits tied to one tool | One source of rules; keep specs as plain markdown |
| Skills fade | Engineers stop learning the fundamentals | Pair review; learning goals in the scorecard |
| Mandate without support | Usage counted, outcomes ignored | Phase gates; outcome measures |
| Migration overload | Azure to AWS work and AI change collide | Stage waves around migration load; see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md) |

## Worked example

EXAMPLE: CY26 Q4 to CY27 Q3.

1. CY26 Q4: two pilot teams run six weeks. They record baselines. Exit review says go, with changes.
2. CY27 Q1: the baseline owner publishes steering rules. Templates get AI-use lines. The MCP allow-list has three read-only servers.
3. CY27 Q2: wave one adds four teams, chosen in PI planning. Each names a champion. Two reach M2 for feature work.
4. CY27 Q3: quarterly review. Review time rose in one team. They add a diff-size cap. One AI-related incident leads to a steering change. No workflow is proposed for M3 yet.

All dates and counts above are illustrative. Real plans use the actual PI calendar and are TBD.

## Try it

1. Write your team's current maturity stage for three workflows: planning, build, validation.
2. Take a baseline for one measure from the table.
3. Choose the one blocker leadership could remove. Write it as a request with an owner.

## Anti-patterns

> **Anti-pattern:** A usage mandate with no baseline. You cannot prove it worked, and you cannot see it failing.

- Rolling out to every team in the same quarter.
- Skipping the pilot because the tool is "obviously good".
- Measuring individuals by AI usage.
- Waiting for a perfect baseline before starting. A rough one is enough.
- Moving to M3 because a demo looked impressive.

## Review questions

- Which phase are we in, and what is the exit criterion?
- What did the last pilot teach us that changed the baseline?
- Which outcome measure moved, and which did not?
- Who owns the roadmap, and when is the next go or no-go?
- What would make us stop?

## Related pages

- [AI-SDLC](ai-sdlc.md)
- [AI Pilots and Innovation Process](ai-pilots-and-innovation.md)
- [AI-First Across the Delivery Workflow](ai-first-across-the-delivery-workflow.md)
- [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md)
- [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md)
- [Architecture Committee](../08-operating-rhythm-and-metrics/architecture-committee.md)
