---
title: Weekly Business Review
labels: operating-rhythm, metrics, meetings
status: draft
owner: TBD
---

The Weekly Business Review (WBR) is a standing meeting where engineering leadership inspects the previous week's metrics, explains variance, and assigns actions. It is borrowed from the operating mechanism used by large retailers and cloud providers: a fixed set of metrics, reviewed in the same order every week, by the people who own them, with the discussion focused on what changed and why. It is not a status meeting and it is not a place to debate whether the data is right.

> **Tenet:** The WBR is for noticing. We look at the same charts every week so that a change in shape is obvious, and we leave each meeting with named owners and dates.

## In 60 seconds

- **Why it matters:** Without a weekly rhythm, drift hides. Deploys slow, failures creep up and pages double, each looking tolerable alone.
- **What you do:**
    1. Publish the metrics pre-read at least one business day ahead.
    2. Open with the action log, then walk the sections in fixed order.
    3. For each outlier, ask: what happened, what do we know, what will you do by when?
    4. Give every action one owner and a due date.
    5. Discuss systems, never individuals or team rankings.
- **Start with:** [Team Scorecard](team-scorecard.md), the core metric set this meeting reviews.

## Why this matters

Without a rhythm, problems surface through escalation: a missed date, an outage, a resignation. By then the cost is high. A team's deployment frequency drifts down for six weeks, its change failure rate creeps up, and on-call pages double; each alone looked tolerable, and nobody saw them together. A WBR puts those lines on one page every week, so the drift is a conversation in week two, not a crisis in week ten.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | A WBR runs weekly, using the same metric set and order, with a pre-read published at least one business day before | Calendar; pre-read link in meeting notes |
| Must | Every metric on the deck has a named owner who explains variance outside its band | Deck metadata |
| Must | Each action has one owner and a due date, tracked in a shared list and reviewed at the start of the next WBR | Action log |
| Should | The deck shows 13 weeks of trend plus the target band, not a single week's number | Deck template |
| Must | Metric definitions come from [Metric Definitions](metric-definitions.md); changes to definitions are announced and the history restated | Definition change log |
| Must | The WBR does not rank individuals or compare teams without context | Facilitator guidance; anti-pattern review |

## How it works

### Format

| Attribute | Standard |
|-----------|----------|
| Cadence | Weekly, 60 minutes, same time |
| Attendees | Engineering director (chair), team leads or managers, SRE or operations lead, security partner, product partner as needed |
| Facilitator | Rotates among managers each quarter; owns the agenda and timing |
| Scribe | Rotates weekly; records actions in the log |
| Pre-read | Metrics deck and written commentary published 1 business day before |
| Rule | Cameras and laptops used for the deck only; no slides beyond the metrics pages |

### Metrics reviewed

The core set is the [Team Scorecard](team-scorecard.md), rolled up by area.

| Section | Metrics |
|---------|---------|
| Delivery | Deployment frequency, lead time for changes, change failure rate, time to restore |
| Flow | Cycle time, work in progress, throughput, PR review time |
| Reliability | SLO attainment, error budget burn, Sev1 and Sev2 count, incident minutes |
| Operational load | Pages per on-call shift, out-of-hours pages, ticket and toil hours |
| Quality and security | Escaped defects, test health, critical and high findings past SLA |
| Cost | Spend versus budget, unit cost, untagged spend |
| Standards | Must-standard compliance, exceptions past expiry |
| People | Team health score trend, on-call load, attrition, open roles |
| AI | AI adoption level, AI-related incidents, spend on AI services |

### Reading the deck

Each metric page shows: the current week, the trailing 13-week trend, the target band, last year's same week where seasonality matters, and a two-sentence owner note. Owners write notes before the meeting. In the meeting, the chair asks only three questions of each outlier: What happened? What do we know and not know? What will you do, and by when?

Distinguish signal from noise. A single week outside the band is a question; three consecutive weeks is a pattern; a step change that persists is a regime change. Use run charts and, for stable metrics, simple control limits (mean plus or minus 3 standard deviations from the prior 13 weeks).

### How to run it

The flow below is the weekly loop, from the pre-read to the published notes and back to the action log.

```flow
title: The weekly review loop
caption: The same loop runs every week, and the action log opens the next meeting. Click a stage for details.
lanes: Metric owners | Facilitator and chair | Scribe
stage: Publish the pre-read
  lane: Metric owners
  icon: doc
  purpose: Owners write a two-sentence note per metric, and the deck is published 1 business day before the meeting.
  owner: Metric owners
  artifact: Metrics deck and commentary
stage: Review the action log
  lane: Facilitator and chair
  icon: tasks
  purpose: Each owner reports done, in progress or blocked in 5 minutes; done items are not re-explained.
  owner: Facilitator
  artifact: Action log
stage: Walk the sections
  lane: Facilitator and chair
  icon: chart
  purpose: Go through the sections in fixed order and skip metrics in band unless the owner flags something.
  owner: Chair
stage: Discuss each outlier
  lane: Metric owners
  icon: flag
  purpose: The owner states cause, impact and plan in under three minutes; solutions are taken offline unless a decision is needed.
  owner: Metric owner
  gate: What happened, what do we know, what will you do by when
stage: Capture actions
  lane: Scribe
  icon: check
  purpose: Record each action live with one owner, a due date and the expected effect.
  owner: Scribe
  artifact: Updated action log
stage: Recap and publish
  lane: Scribe
  icon: review
  purpose: Read the new actions and decisions aloud in two minutes, then publish notes within 4 hours.
  owner: Scribe
  artifact: Published notes
```

The agenda and an example metric note follow.

EXAMPLE agenda (60 minutes):

| Time | Item | Lead |
|------|------|------|
| 0:00 | Action log review | Facilitator |
| 0:05 | Delivery and flow | Delivery owner |
| 0:15 | Reliability and operational load | SRE lead |
| 0:27 | Quality and security | Quality and security owners |
| 0:37 | Cost and standards adoption | Cost owner, governance lead |
| 0:45 | People and AI adoption | Engineering manager rep |
| 0:52 | Deep dive of the week (one topic, chosen from the data) | Named owner |
| 0:58 | Recap of actions and decisions | Scribe |

EXAMPLE metric note:

```text
Change failure rate, Platform team: 14 percent (target under 15; 13-week avg 9 percent).
What happened: 3 of 21 deployments needed rollback; 2 from the same config-schema change.
Know / do not know: root cause known; do not know why canary did not catch it.
Plan: add schema validation to the pipeline (owner TBD, due Friday); review canary coverage next week.
```

### Deep dive of the week

Choose one topic from the data: a sustained trend, a repeated incident class, or a cost anomaly. The owner presents one page. The group decides to act, watch or drop. Avoid more than one deep dive per meeting.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| One org-wide WBR | Up to about 8 teams | Many teams; the meeting exceeds 60 minutes | Fewer meetings; less depth |
| Team-level WBR plus org roll-up | Larger org | Teams lack data hygiene | More meetings; closer to the work |
| Metrics deck only, async | Time zones prevent a meeting | A problem needs a decision | Cheap; weak follow-through |
| Dashboard live in the meeting | Data is mature and trusted | Dashboards are slow or inconsistent | Risk of rabbit holes on live queries |

Prefer a static, frozen pre-read over live dashboards, so everyone reviews the same numbers.

## Anti-patterns

> **Anti-pattern:** Status theater. Each lead narrates their team's week from slides. The metrics become decoration and nothing changes.

- Debating the definition of a metric during the meeting. Take it to the metric owner and fix the definition page.
- Reviewing only green metrics, or only the ones that look good.
- Ranking teams by deployment frequency without context for system type or risk.
- Naming individuals for incidents or slow reviews. Discuss systems.
- Actions without owners or dates ("we should look at this").
- Adding a new metric every week until the deck is 80 pages. Retire one when adding one.
- Letting the meeting become a problem-solving session for one team while others wait.

## Worked example

EXAMPLE: Week 34, the deck shows the Payments team's change failure rate at 16 percent against a target under 15, deployment frequency flat, lead time up from 2 days to 4.

The owner explains that a new integration test suite lengthened pipelines (explaining lead time) and that two failures came from untested config. Discussion is limited to six minutes. Actions: add config validation to the pipeline, owner TBD, due next Wednesday; move the slow test stage to run in parallel, due in two weeks. The next WBR opens with these two items. In week 36 the failure rate returns to 8 percent and lead time to 2.5 days; the chair closes the actions.

## Review questions a Bar Raiser will ask

- Which decisions did the last four WBRs change? If none, why do we meet?
- How do you know the numbers are right, and who audits the pipeline that computes them?
- Which metric would worry you if it went red, and is it on the deck?
- How do you prevent the metrics from being gamed?
- What did you stop reviewing recently?

## Related pages

- [Team Scorecard](team-scorecard.md)
- [Metric Definitions](metric-definitions.md)
- [Weekly Status Report](weekly-status-report.md)
- [Standards Adoption Tracking](standards-adoption-tracking.md)
- [Team Health and Engagement](team-health-and-engagement.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
