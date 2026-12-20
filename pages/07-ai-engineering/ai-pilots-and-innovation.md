---
title: AI Pilots and Innovation Process
labels: ai, pilots, innovation
status: draft
owner: TBD
---

New AI tools and techniques appear weekly. Adopting each one on enthusiasm creates sprawl and risk; refusing all of them cedes learning. A pilot is the mechanism between: a small, time-boxed, measured experiment with an owner, a hypothesis and exit criteria decided before it starts. This page defines how pilots are proposed, run, secured and judged, and how the successful ones reach the Architecture Committee and become standards.

> **Tenet:** A pilot is a question with a deadline. It ends with a decision (adopt, iterate or stop), never with drift.

## In 60 seconds

- **Why it matters:** A trial meant to last a few weeks can spread to twelve repos with private source access. Nobody remembers what success was.
- **What you do:**
    1. Write a proposal first: hypothesis, metrics, scope, owner and exit criteria.
    2. Take a baseline before kickoff.
    3. Get a security review before any code, data or access is granted.
    4. Run 4 to 6 weeks; extend once, in writing.
    5. End with a decision: adopt, iterate or stop, then clean up.
- **Try it:** Fill in the first three sections of the pilot proposal template for one Kiro idea you want to test.
- **Start with:** [Template: AI Pilot Proposal](../09-templates/ai-pilot-template.md), to write your proposal in one sitting.

## Why this matters

A team trials an AI code-review tool "for a few weeks". Eight months later it is wired into twelve repos, has read access to private source, costs real money, and nobody remembers what success was supposed to look like. Removing it now is politically hard, and Security has never reviewed it. A pilot with a written hypothesis, a six-week limit and an exit decision would have either proven the value and triggered a proper adoption path, or ended cleanly.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every pilot has a written proposal with hypothesis, success metrics, scope, owner, timebox and exit criteria before any production data or access is granted | [AI Pilot Proposal template](../09-templates/ai-pilot-template.md); pilot register |
| Must | Pilots run 4 to 6 weeks; extension requires a written reason and approval, once | Pilot register dates |
| Must | Pilots touching company code, customer data, credentials or production systems get a security review before start | Security review ticket |
| Must | Each pilot ends with a decision record (adopt, iterate, stop) and a short results write-up shared at the Architecture Committee | ARC agenda; decision log |
| Should | A pilot defines a baseline and measures against it | Proposal metrics table |
| Must | Pilot tools, accounts and data are removed or migrated when the pilot ends | Exit checklist |
| Should | Adopted pilots update the Technology Radar and, where needed, this handbook | [Technology Radar](../06-architecture-governance/technology-radar.md) entry |

## How it works

### Pilot lifecycle

```text
 idea -> proposal -> security + cost check -> kickoff (week 0)
      -> run (weeks 1-5) -> mid-point check (week 3)
      -> measure and write up (week 6) -> decision
      -> adopt (Architecture Committee) | iterate (new pilot) | stop (clean up)
```

### The proposal

Use the [AI Pilot Proposal template](../09-templates/ai-pilot-template.md). The essentials:

| Section | What to write | Test of quality |
|---------|---------------|-----------------|
| Problem and customer | Who hurts, how much, measured how | A number, not "feels slow" |
| Hypothesis | If we do X for Y, then metric Z moves by at least N | Falsifiable |
| Scope | Teams, repos, data, users; what is out of scope | Smallest set that can answer the question |
| Baseline | Current value of each metric | Collected before kickoff |
| Success metrics | 1 to 3 primary, 2 to 3 guardrail | Includes quality and risk, not only speed |
| Exit criteria | Pass, partial, fail thresholds | Written before data arrives |
| Security and data | Data classes, vendor terms, access, retention | Reviewed by Security |
| Cost | Licenses, usage, engineer time, cap | Hard spend cap |
| Owner and sponsor | One named owner (TBD), one sponsor | Both agree to the timebox |

### Success metrics and guardrails

Pair a speed metric with a quality metric so a pilot cannot win by trading one for the other. See [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md).

| Pilot type | Primary metric | Guardrail metric | Baseline from |
|------------|----------------|------------------|----------------|
| Code assistant | PR cycle time, tasks completed per sprint | Change failure rate, post-merge defects, review comment density | Git, CI/CD, Jira |
| AI test generation | Coverage and mutation score on changed lines | Flaky test rate, test maintenance time | CI |
| AI incident summarization | Time to first useful summary; MTTR | Factual error rate in sampled summaries | PagerDuty, COEs |
| Customer-facing LLM feature | Task success rate, deflection | Hallucination rate, escalation rate, cost per request | Eval suite, product analytics |
| Qualitative | Developer satisfaction, 1 to 5 | Adoption beyond week 2 (retained users) | Survey |

Do not measure suggestions accepted or lines generated as success. They measure activity.

### Exit criteria

Decide thresholds up front:

| Outcome | Rule (EXAMPLE) | Action |
|---------|----------------|--------|
| Adopt | Primary metric improves by at least 15 percent with no guardrail worse by more than 5 percent; security review passed; cost within cap | Go to Architecture Committee for adoption decision |
| Iterate | Primary improves 5 to 15 percent or guardrail risk unclear | New proposal with one changed variable; maximum one iteration |
| Stop | Primary below 5 percent, or any guardrail breach, or security finding unresolved | Remove access, delete data, publish a short learning |

Stopping a pilot is a success of the process, because it saved the cost of a bad adoption.

### Security review

Before kickoff, Security reviews: data classes and flows, vendor terms on retention and training, authentication and SSO, permissions requested (least privilege), logging and audit, and exit and deletion. Agentic pilots also follow [Agent and Tool Guardrails](agent-and-tool-guardrails.md). Pilots on public data and personal accounts are not exempt from the tool list in [AI Adoption Policy](ai-adoption-policy.md).

### Reaching the Architecture Committee

1. Write the results (one to two pages): hypothesis, baseline, results, guardrails, cost, security status, recommendation.
2. Submit to the intake of the [Architecture Committee](../08-operating-rhythm-and-metrics/architecture-committee.md) at least one week before the meeting.
3. Present at the AI corner or idea showcase slot: 10 minutes plus Q and A.
4. The committee decides: adopt as a standard (ADR plus [Technology Radar](../06-architecture-governance/technology-radar.md) entry), adopt as a team choice, extend, or stop.
5. If adopted, the owner schedules rollout (maturity level, training, instruction-file updates, scorecard metrics) and a six-month review.

Adoption of a tool that touches many teams, holds source code, or can act autonomously is a one-way door in practice. See [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md) and [Design Review Process](../06-architecture-governance/design-review-process.md).

## Trade-offs and decisions

| Approach | Use when | Avoid when | Cost |
|----------|----------|------------|------|
| Single-team pilot | New tool, unknown risk | Effect depends on cross-team workflow | Small sample; easy to contain |
| Multi-team pilot (3 to 5 teams) | Need variety of codebases | Security review unfinished | Coordination overhead |
| A/B or staggered start | Measuring productivity effects | Team too small to compare | Needs baseline discipline |
| Vendor-led proof of concept | Evaluating capability | Vendor controls the metrics | Biased results; insist on your metrics |
| Hackathon exploration | Generating ideas | Treating output as production | Fast, cheap; not evidence |

## Anti-patterns

> **Anti-pattern:** The permanent pilot. No end date, no decision, growing footprint.

- Success defined after the data arrives.
- Measuring novelty: week-one enthusiasm instead of week-five retention.
- Pilot on real customer data with no security review "because it is only a test".
- Vendor-supplied metrics as the only evidence.
- Hero pilots that depend on one enthusiast and cannot transfer.
- Skipping the stop decision because sunk cost feels heavy.

## Worked example

EXAMPLE: AI-assisted pull request pre-review pilot.

- Hypothesis: if two teams (about 14 engineers) get an AI pre-review bot on PRs for six weeks, median time to first review falls from 20 hours to under 12, with change failure rate not worse and reviewer-reported noise under 30 percent of comments.
- Baseline: four weeks of Git and CI/CD data.
- Security: bot has read access to two repos and write access to PR comments only; vendor retention terms reviewed; no training on our data; spend cap set (TBD).
- Week 3 check: time to first review down to 14 hours, but 41 percent of comments marked noise. The team tunes the rules file and mutes style comments.
- Week 6 results: time to first review 10 hours; change failure rate flat; noise 24 percent; cost within cap. Outcome: adopt.
- Architecture Committee: reviews at the AI corner, approves for M2 teams with the instruction-file setup, adds a Technology Radar entry at "Trial", and schedules a six-month review.

## Review questions a Bar Raiser will ask

- What is the hypothesis, and what result would make you stop?
- What was the baseline, and who measured it?
- What guardrail metric stops you from winning on speed while losing on quality?
- What data and access does the pilot need, and who approved it?
- What happens to accounts and data on day 43?
- If this works, who owns the rollout and the cost?

## Related pages

- [AI-SDLC](ai-sdlc.md)
- [AI Adoption Policy](ai-adoption-policy.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [Template: AI Pilot Proposal](../09-templates/ai-pilot-template.md)
- [Architecture Committee](../08-operating-rhythm-and-metrics/architecture-committee.md)
- [Technology Radar](../06-architecture-governance/technology-radar.md)
- [How to Propose a Change](../how-to-propose-a-change.md)
