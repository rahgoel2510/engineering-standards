---
title: On-Call and Incident Response
labels: on-call, incident-response, coe, engineering-practices
order: 6
status: draft
owner: TBD
---

Teams that build a service operate it. On-call is how that ownership becomes real, and incident response is how a team behaves when it matters most. This page sets limits on on-call load so the rotation is sustainable, defines incident severities with response times, describes roles during an incident, and sets the Correction of Errors (COE) process that turns each incident into a lasting improvement.

> **Tenet:** On-call is a product of engineering quality, not a tax on engineers; if the pager is painful, the fix is to change the system, not to hire tougher people.

## In 60 seconds

- **Why it matters:** A small team with a noisy pager burns out and quits. The same failures then repeat, slower each time.
- **What you do:**
    1. Staff a rotation of at least 6 engineers, plus a secondary.
    2. Keep pages at 5 or fewer per on-call week (one week-long primary shift) on average.
    3. Declare severity early; anyone can declare, and you can downgrade later.
    4. Mitigate first (roll back, fail over), then investigate.
    5. Write a blameless Correction of Errors (COE) within 5 business days of a Sev1 or Sev2.
- **Start with:** [Template: Correction of Errors (COE)](../09-templates/coe-template.md), to write your next review.

## Why this matters

A team of four carries a pager for a service that pages 40 times a week, 70 percent outside business hours, with no runbooks. After three months two engineers resign and the remaining two cover week-on, week-off. Each page is handled by memory and heroics, so the same failures repeat. The outcome is predictable: slower response, more mistakes, attrition. Capping load, requiring runbooks and treating pages as defects breaks this loop.

## The standard

| Level | Statement | Verified by |
|---|---|---|
| Must | Every production service has a named owning team, a primary and secondary on-call rotation, and an escalation path registered in the paging tool. | Service catalog entry check in CI; ORR gate |
| Must | A rotation has at least 6 engineers (8 preferred) so no one is on primary more than 1 week in 6. Rotations below 5 require director approval and a hiring or consolidation plan. | Rotation roster report from paging tool |
| Must | Pager load (this page owns the definition: pages received by the primary during one week-long on-call shift) stays at or below 5 on average, with at or below 2 of them off-hours; sustained breach triggers an operational improvement sprint. | Monthly on-call report; team scorecard |
| Must | Every page links to a runbook; every runbook is exercised (game day or real use) at least twice per year. | Alarm-to-runbook link check; game-day log |
| Must | Severity is declared using the definitions below; response-time targets are tracked. | Incident tool metrics; weekly review |
| Must | Every Sev1 and Sev2, and any incident with customer data impact, receives a blameless COE within 5 business days, reviewed in a meeting, with action items owned and dated. | COE tracker; closure-rate dashboard |
| Should | COE action items are closed within 30 days for high-priority items and 90 days otherwise; overdue items are reported in the WBR. | COE tracker aging report |
| Should | Engineers on-call receive compensation or time off in lieu per TBD policy, and are excused from planned work during off-hours pages. | HR policy; manager attestation |
| Should | New on-call engineers shadow at least 2 shifts and complete a readiness review before taking primary. | Onboarding checklist |

## How it works

### Severity definitions and response times

| Severity | Definition | Acknowledge | First update to stakeholders | Incident commander | Review |
|---|---|---|---|---|---|
| Sev1 | Critical customer impact: core function unavailable for many customers, data loss or security breach, or SLO fast-burn for a critical service | 5 minutes | Every 30 minutes | Required, named at declaration | COE mandatory |
| Sev2 | Significant degradation: major feature impaired or a subset of customers affected, workaround may exist | 15 minutes | Every 60 minutes | Required | COE mandatory |
| Sev3 | Minor impact or a risk to SLO, no immediate customer harm | 1 business hour | Daily | Optional | Ticket, review in weekly ops meeting |
| Sev4 | Cosmetic or internal-only, no customer impact | Next business day | As needed | None | Backlog |

When in doubt, declare higher and downgrade later; it costs minutes, whereas under-declaring costs customer trust. Anyone can declare an incident.

### Roles

The flow below shows an incident from detection to review, with each role in its own lane; the incident commander coordinates and does not debug.

```flow
title: An incident, from alarm to review
caption: Mitigate before you diagnose, and every Sev1 or Sev2 ends in a written review. Click a stage for details.
lanes: On-call engineer | Incident commander | Ops lead and experts | Comms lead and scribe
stage: Detect
  lane: On-call engineer
  icon: chart
  purpose: An alarm or a customer report shows something is wrong.
  owner: On-call engineer
  artifact: Alarm linked to a runbook
stage: Page
  lane: On-call engineer
  icon: flag
  purpose: The primary acknowledges (5 minutes for Sev1), declares a severity and escalates to the secondary if needed.
  owner: Primary on-call
  gate: Severity declared; anyone can declare, and you can downgrade later
stage: Triage
  lane: Incident commander
  icon: people
  purpose: Assign roles in under 5 minutes, open one channel and one video bridge, and keep a UTC timeline.
  owner: Incident commander
  artifact: Timeline and named roles
stage: Mitigate
  lane: Ops lead and experts
  icon: shield
  purpose: Stop the bleeding first by rolling back, failing over, shedding load, disabling a flag or scaling out.
  owner: Ops lead
  gate: Customer recovery confirmed with SLO metrics
stage: Communicate
  lane: Comms lead and scribe
  icon: doc
  purpose: Send stakeholder updates on the severity cadence and record decisions in the timeline.
  owner: Comms lead and scribe
stage: Resolve
  lane: Incident commander
  icon: check
  purpose: Investigate the cause once customers are safe, then close the incident.
  owner: Incident commander
stage: Review
  lane: Comms lead and scribe
  icon: review
  purpose: Write a blameless Correction of Errors within 5 business days for Sev1 and Sev2, with owned, dated actions.
  owner: Owning team
  artifact: COE with action items
  link: 09-templates/coe-template.md
```

Communicate in one channel, state the current hypothesis and next action every 10 to 15 minutes, and mitigate before diagnosing root cause.

The incident commander does not debug; they coordinate. Communicate in one channel and one video bridge. Keep a running timeline with timestamps in UTC. A typical rhythm: declare, assign roles in under 5 minutes, state the current hypothesis and next action every 10 to 15 minutes, and mitigate before diagnosing root cause.

### Mitigate first

Order of operations: stop the bleeding (rollback, fail over, shed load, disable a flag, scale out), confirm customer recovery with SLO metrics, then investigate. Rolling back a deploy is the default; see [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md). Never conduct a risky root-cause investigation on a live degraded system when a safe mitigation exists.

### On-call load management

Track these per rotation each month. A "shift" means one week as primary on-call; every other page uses this definition of pager load.

| Metric | Healthy | Action threshold |
|---|---|---|
| Pages per on-call week | 5 or fewer | More than 10 |
| Off-hours pages per week | 2 or fewer | More than 5 |
| Pages with no action required (target owned by [Observability and SLOs](observability-and-slos.md): at least 70 percent actionable) | Under 30 percent | Over 50 percent |
| Time to acknowledge (Sev1) | Under 5 minutes | Over 10 minutes |
| Repeat incidents (same cause within 90 days) | 0 | Any |

When thresholds breach for two consecutive months, the team stops feature work for an operational improvement sprint, sized by the manager and reported to the director. Prioritize fixing the noisiest alarm sources, adding auto-remediation for repetitive pages, and automating runbook steps. A page that a script could handle should be a script.

### Handoffs

Handoffs happen at a fixed time with a written summary: open incidents, flaky alarms, planned changes, and anything unusual. Use a shared handoff document or ticket queue. Secondary on-call exists so primary can sleep, eat and escalate; the secondary has a documented response time of 15 minutes.

### The COE process

A COE is a blameless written analysis whose purpose is to prevent recurrence. Use the [Template: Correction of Errors (COE)](../09-templates/coe-template.md). Required elements: customer impact with numbers, timeline, detection (how and how late), the five-whys style root cause that reaches a mechanism, what went well, what went poorly, and action items with owners and dates. Review in a meeting chaired by someone outside the incident team where possible (a Bar Raiser for Sev1). Root cause is almost never "human error"; ask why the system allowed the error.

| Action category | Example | Priority |
|---|---|---|
| Prevent | Add contract test; validate config at deploy | Highest |
| Detect | New SLO alarm; canary journey | High |
| Mitigate | Automatic rollback; circuit breaker | High |
| Learn | Runbook update; game day | Medium |

## Trade-offs and decisions

| Choice | Option A | Option B | Guidance |
|---|---|---|---|
| Follow-the-sun vs local on-call | Single-site, night pages | Multi-site daytime coverage | Prefer follow-the-sun when staffing allows; otherwise limit night pages through engineering |
| Primary-only vs primary plus secondary | Cheaper | Safer | Always have a secondary for Sev1-capable services |
| Dedicated SRE vs you-build-it-you-run-it | Specialized skills | Aligned incentives | Default to owning teams; SRE consults and runs shared platforms |
| Auto-remediation vs human | Faster | Risk of mis-action | Automate well-understood, reversible steps; keep human approval for destructive ones |

## Anti-patterns

> **Anti-pattern:** Blame in the COE. If the review asks who made the mistake, people hide information. Ask what mechanism let the mistake reach customers.

- **Hero culture.** The same person fixes everything and nobody else learns.
- **COE with no owned actions**, or actions that never close.
- **Paging on causes** (CPU 85 percent) with no customer impact.
- **Too small a rotation**, burning out the team.
- **Fixing symptoms repeatedly** instead of the cause (restart scripts as a way of life).
- **Silent incidents**: customer-visible issues handled without declaring, so nothing is learned.
- **Debugging in the incident bridge** with ten people and no commander.

## Worked example

At 02:14 UTC the fast-burn alarm for the checkout API pages the primary. She acknowledges at 02:17, sees error rate at 8 percent, and declares Sev2 at 02:20 (a subset of customers, no data loss). She names herself ops lead and pulls the secondary in as incident commander. A deploy 20 minutes earlier correlates; at 02:26 they roll back; error rate returns to baseline by 02:31. Total customer impact: 17 minutes, about 14,000 failed checkouts. COE finds the new version lacked a database index in one region because a migration step was skipped in the pipeline. Actions: pipeline fails if the migration status check is missing (prevent, owner TBD, 14 days), canary compares query latency (detect), and the runbook for index drift is added. At the weekly review the incident is classified and the pager-load metric updated; the pager rate for that rotation was 3 per week, within threshold.

## Review questions a Bar Raiser will ask

- How many people are in the rotation, and what was the pager load per engineer last quarter?
- Show me your last COE. What mechanism changed as a result, and is it closed?
- Which pages last month required no action, and what is being done about them?
- How quickly can an unfamiliar engineer follow the runbook for your top alarm?
- When was the last game day, and what broke?
- Who can declare an incident, and have they done it without fear of blame?

## Related pages

- [Observability and SLOs](observability-and-slos.md)
- [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md)
- [Production Readiness Review (ORR)](production-readiness-review.md)
- [Template: Correction of Errors (COE)](../09-templates/coe-template.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [Team Health and Engagement](../08-operating-rhythm-and-metrics/team-health-and-engagement.md)
