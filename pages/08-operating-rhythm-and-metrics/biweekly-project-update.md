---
title: Bi-weekly Project Update
labels: operating-rhythm, projects, reporting
status: draft
owner: TBD
---

The Bi-weekly Project Update is a written update on a single project, published every two weeks to its stakeholders. It differs from the weekly team report in scope (one project, not a whole team), in depth (milestones, scope, budget and decisions) and in audience (sponsors, dependent teams and product partners). It follows the rule of the narrative: short prose with specific numbers, written so a reader who has not followed the project can decide whether it needs their attention.

> **Tenet:** Report progress against the commitment, not against activity. State the commitment, the current forecast, the confidence and what would change it.

## In 60 seconds

- **Why it matters:** Projects rarely fail suddenly. Small unreported slips pile up until recovery is expensive.
- **What you do:**
    1. Publish an update every two weeks if the project runs over 4 weeks or spans 2 or more teams.
    2. State the commitment, current forecast, confidence and change since last update.
    3. Forecast from the last 4 to 6 weeks of throughput, as a range.
    4. Log every scope, date or budget change with who decided it.
    5. List each risk with an owner, a mitigation and a trigger date.
- **Start with:** [Weekly Status Report](weekly-status-report.md), the team-level companion that feeds this update.

## Why this matters

Projects that run for quarters rarely fail suddenly. They fail by small, unreported slips: a dependency waits a week, scope grows by a feature, a risk is known by two engineers. A fortnightly written update with a forecast line and a change log makes drift visible while recovery options are still cheap, and it gives stakeholders a stable place to find the current truth instead of reconstructing it from chat.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every project over 4 weeks or involving 2 or more teams publishes a bi-weekly update | Project register; update archive |
| Must | The update states the commitment (scope and date), current forecast, confidence and the delta from last update | Template fields |
| Must | Scope, date and budget changes are recorded in the change log with the decider | Change log section |
| Must | Risks have owner, mitigation and trigger date; open decisions have decider and due date | Template; review |
| Should | Updates link to the design document, ADRs and the delivery dashboard | Link check |
| Should | The sponsor is named and acknowledges the update when status is Amber or Red | Sponsor reply |

## How it works

### Format

| Section | Content | Limit |
|---------|---------|-------|
| Header | Project, owner (TBD), sponsor, period, status (RAG), confidence | 1 block |
| Commitment | What we committed to, by when, for whom (customer outcome) | 3 lines |
| Forecast | Current delivery date versus commitment; scope in or out | 3 lines |
| Progress | Milestones: planned, actual, next; percent complete only where measurable | Table |
| Change log | Changes to scope, date, budget since kickoff, with decider | Table |
| Risks and issues | Top 5 with owner, mitigation, trigger date | Table |
| Decisions | Needed (decider, due) and made (date, link to ADR) | Table |
| Dependencies | Needs from other teams; need-by dates; status | Table |
| Budget and capacity | Spend or headcount versus plan | 2 lines |
| Metrics | Success metrics for the customer outcome, plus delivery health | Table |
| Next two weeks | Planned milestones and demos | 3 to 5 bullets |

### Choosing the forecast

Forecast from evidence, not hope. Use remaining work divided by the observed throughput of the last 4 to 6 weeks, with a range. If 38 items remain and the team closes 9 to 13 per two weeks, the forecast is 6 to 8.5 weeks, not 4. State the range and the assumption. A date that only holds if nothing goes wrong is a target, not a forecast.

### Confidence

| Confidence | Meaning | Typical evidence |
|------------|---------|------------------|
| High | At least 85 percent likely to hit the date | Risks small; work decomposed; dependencies committed |
| Medium | Around 60 to 85 percent | Open dependency or unproven component |
| Low | Under 60 percent | Unresolved one-way door, unstaffed critical path, or unproven technology |

The percentages are a team calibration aid (TBD per org), not a statistical claim. Track how often High confidence projects slip and adjust.

### EXAMPLE update

All content below is illustrative.

```markdown
## Header
Project: Order Events Streaming Migration   Owner: TBD   Sponsor: TBD
Period: 2026-11-03 to 2026-11-14   Status: AMBER   Confidence: Medium (was High)

## Commitment
Move order events from the legacy queue to the streaming platform by 2026-12-12 so that
downstream analytics receives events within 5 seconds (today up to 15 minutes).

## Forecast
Forecast cutover 2026-12-16 (range 12-12 to 12-23). Scope unchanged. Slip of 4 days versus commitment.
Cause: schema compatibility work for 3 consumer teams took 6 days longer than estimated.

## Progress
| Milestone | Planned | Actual / forecast | Status |
| Producer dual-write | 10-24 | 10-24 | Done |
| Consumer compatibility (3 teams) | 11-07 | 11-13 | Done (6 days late) |
| Replay and backfill tooling | 11-21 | 11-21 | On track |
| Cutover 10 percent | 12-02 | 12-04 | Amber |
| Cutover 100 percent | 12-12 | 12-16 | Amber |

## Change log
| Date | Change | Decider |
| 11-06 | Dropped legacy dead-letter replay from scope (replaced by tooling) | Sponsor |

## Risks and issues
| Risk | Mitigation | Owner | Trigger |
| Backfill load on the primary database | Throttle to 200 rows per second; run off-peak | TBD | 11-28 |
| Holiday change freeze 12-15 | Seek freeze exception or move cutover to January | Sponsor | 11-24 |

## Decisions
Needed: freeze exception, decider Director, due 11-24.
Made: use at-least-once delivery with idempotent consumers (ADR link TBD), 11-05.

## Metrics
Event delay p95: 6.1 s in dual-write (target under 5 s); duplicate rate 0.01 percent; change failure rate 6 percent.
```

### How to publish

The flow below shows one two-week publishing cycle, from the draft to the decisions recorded after stakeholders comment.

```flow
title: One bi-weekly update cycle
caption: The forecast is reviewed before anyone else reads it, so the first read holds no surprises. Click a stage for details.
lanes: Project owner | Tech lead and product partner | Stakeholders and sponsor
stage: Draft the update
  lane: Project owner
  icon: doc
  purpose: Use the template on the project's page, with one page per project and a dated section per update.
  owner: Project owner
  artifact: Dated update section
stage: Review the forecast
  lane: Tech lead and product partner
  icon: review
  purpose: Check the forecast, range and confidence before sending, so there are no surprises in the first read.
  owner: Tech lead and product partner
  gate: Forecast agreed before publishing
stage: Publish
  lane: Project owner
  icon: launch
  purpose: Publish by 3 pm Friday of the update week and notify the stakeholder list and the sponsor.
  owner: Project owner
  artifact: Published update
stage: Comment
  lane: Stakeholders and sponsor
  icon: people
  purpose: Stakeholders review and comment within two business days; the sponsor acknowledges an Amber or Red status.
  owner: Stakeholders and sponsor
stage: Record decisions
  lane: Project owner
  icon: check
  purpose: Record any decisions in the Decisions section of the update.
  owner: Project owner
  artifact: Decisions section
```

Keep the cycle the same every fortnight so stakeholders know where to find the current truth.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Bi-weekly written update | Projects of 4 or more weeks | Short tasks | 1 to 2 hours per update |
| Weekly update | Critical, high-risk phase (launch window) | Steady state | More effort; faster signal |
| Milestone-only update | Long, stable projects | Active risk | Cheap; risk of silence |
| Live demo in place of update | Product-facing UX work | Cross-team dependency management | Rich, but not a record |

## Anti-patterns

> **Anti-pattern:** Percent complete as the headline. "80 percent done" with no throughput or remaining-work evidence hides the last 20 percent that takes half the time.

- No change log, so scope growth is invisible.
- Dates that never move until they all move at once.
- Risks listed without owner or trigger date.
- Updating only the sponsor and missing dependent teams.
- Hiding Amber until it is Red.
- Using the update as a request for approval rather than a record; use the [design review](../06-architecture-governance/design-review-process.md) for that.

## Worked example

EXAMPLE: After the update above, the Director grants the freeze exception on 11-22 and the decision is recorded. The next update reports 100 percent cutover forecast 12-12 with Medium confidence, because the backfill throttle test exposed a 20 percent longer window than planned but fits before the freeze. The change log gains an entry: backfill window extended to 6 hours, decided by the owner. The sponsor reply confirms the Amber is understood.

## Review questions a Bar Raiser will ask

- What is the commitment in the customer's words, and has it changed?
- What throughput data supports the forecast?
- Which one-way door decisions are open?
- What is the earliest sign that we will miss the date, and who watches it?
- What did you cut, and who agreed?

## Related pages

- [Weekly Status Report](weekly-status-report.md)
- [Weekly Business Review](weekly-business-review.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
