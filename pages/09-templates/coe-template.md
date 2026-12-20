---
title: "Template: Correction of Errors (COE)"
labels: template, coe, incident
status: draft
owner: TBD
---

A Correction of Errors (COE) is a blameless written analysis of an incident or near miss. Its purpose is to find the mechanisms that allowed the failure, fix them, and share the learning so the whole organization improves. It is not a punishment tool and does not name individuals as causes. Use it for every Severity 1 incident and for lower-severity events that reveal a significant systemic risk. Incident response itself is covered in [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md); the review bar is in [Bar Raising](../06-architecture-governance/bar-raising.md).

## In 60 seconds

- **Why it matters:** An incident with no written analysis repeats. Blaming a person hides the weak system that let the error cause harm.
- **What you do:**
    1. Start the draft within 2 business days of mitigation.
    2. Write the timeline in UTC, facts first.
    3. Ask "why" until you reach something the organization can change.
    4. Give every action an owner, a date, a priority and a success measure.
    5. Get a Bar Raiser review, then publish within 10 business days.
- **Start with:** [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md) to see what happens before the COE (correction of errors) begins.

## How to use this template

- Start the draft within 2 business days of mitigation; publish within 10 business days.
- Write facts first, analysis second, actions last. Use UTC timestamps.
- Ask "why" until you reach something the organization can change. "Human error" is never a root cause; ask why the system allowed the error to cause impact.
- Every action item needs an owner, a date, a priority and a measure of success.
- A Bar Raiser independent of the team reviews the COE before publication.

## Template

```markdown
# COE-NNNN: <Short description of the event>

Header
- Severity: Sev 1 / Sev 2 / near miss        Date of event: YYYY-MM-DD
- Authors: TBD            Bar Raiser: TBD     Incident commander: TBD
- Status: Draft / In review / Published / Actions closed
- Services affected: TBD     Customers affected: TBD     Duration: TBD

## Summary
Three to five sentences: what happened, who was affected, how long, what fixed
it, and the main root cause. Written for an executive reader.

## Customer impact
Quantify: number or percent of customers or requests affected, failed
transactions, data loss or corruption, duration, support contacts, revenue or
SLA credits (TBD if unknown). Distinguish what customers experienced from what
the system did.

## Timeline
All times UTC. One row per event; include detection, escalation and mitigation.
| Time | Event | Source |
|------|-------|--------|
| HH:MM | Change deployed / failure began | Deploy log |
| HH:MM | First alarm / first customer report | Alarm, ticket |
| HH:MM | On-call acknowledged | Pager |
| HH:MM | Mitigation applied | Runbook step |
| HH:MM | Customer impact ended | Metric |
| HH:MM | Incident closed | Incident tool |

## Metrics
- Time to detect (TTD): TBD     Time to engage: TBD
- Time to mitigate (TTM): TBD   Time to resolve (TTR): TBD
- How was it detected: alarm / customer / engineer? If not by alarm, why not?

## What went well
Specific practices and mechanisms that reduced impact (for example "the canary
stopped the deploy at 5 percent"). Repeat and reinforce them.

## What went wrong
Facts about gaps in detection, response, tooling, design or process.
No blame; describe the system, not the person.

## Root cause analysis
Use the five whys on each contributing factor until you reach a systemic cause.
Why 1: <immediate cause>
Why 2: <why that happened>
Why 3: <why the system allowed it>
Why 4: <why the safeguard was absent or ineffective>
Why 5: <underlying process, design or incentive>
Root cause(s): <statement of mechanism>
Contributing factors: <list>
Trigger: <the event that exposed the latent defect>

## Where we got lucky
Conditions that limited impact by chance (low traffic hour, an engineer who
happened to be online). Luck is a risk to remove.

## Similar risks
Other systems, regions or teams that share the same weakness, and the tickets
filed to check them.

## Action items
| ID | Action | Type (Prevent / Detect / Mitigate / Process) | Owner | Priority | Due | Success measure | Ticket |
|----|--------|-----------------------------------------------|-------|----------|-----|-----------------|--------|
| 1 | TBD | TBD | TBD | P0/P1/P2 | YYYY-MM-DD | TBD | TBD |
Rules: at least one action prevents recurrence; at least one improves detection;
no action says "be more careful"; P0 actions are done within 30 days.

## Lessons learned
What the wider organization should know, including implications for standards,
ORR checklists or the Technology Radar.

## Review and sign-off
Bar Raiser review date and notes; engineering leader sign-off; date published.
Follow-up review date to verify actions closed (30 and 90 days).
```

## Bar for the COE

| Check | Pass condition |
|-------|----------------|
| Precise timeline | Minute-level, factual, sourced |
| Mechanism-level cause | Root cause is about system design or process |
| Detection analysis | Gap between failure start and detection explained |
| Actions are specific | Owner, date, priority and measure on every action |
| Blameless | No individual named as cause |
| Shared | Published within 10 business days |
| Verified | Actions closed and measured at 30 and 90 days |

## Related pages

- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
- [Template: Production Readiness Review (ORR)](orr-template.md)
- [Templates](_index.md)
