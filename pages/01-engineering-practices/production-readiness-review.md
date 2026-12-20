---
title: Production Readiness Review (ORR)
labels: orr, launch, readiness, engineering-practices
order: 7
status: draft
owner: TBD
---

A Production Readiness Review (ORR) is the structured check that a service can be operated safely before real customers depend on it. It is not a rubber-stamp meeting; it is a document-driven review of evidence against the practices in this section, with a clear outcome and a written record. The review is done by the owning team, challenged by an independent reviewer, and re-run when the system changes materially.

> **Tenet:** Launch is a decision made on evidence, not on the date; the review exists to make the date and the evidence agree.

## In 60 seconds

- **Why it matters:** A service launched with a weak load test, a three-person rotation and no runbook. Messages arrived 6 hours late within two weeks.
- **What you do:**
    1. Start the readiness review (ORR) draft once the design is stable.
    2. Link evidence for every item; do not just assert it.
    3. Run a load test at 2x forecast peak and a game day.
    4. Get an independent reviewer from outside your team.
    5. Launch in stages; any Red item blocks launch without an approved exception.
- **Start with:** [Template: Production Readiness Review (ORR)](../09-templates/orr-template.md), to begin your draft.

## Why this matters

A team launches a new notification service on schedule. The load test used 20 percent of expected peak, the on-call rotation has three people, there is no runbook for the dead-letter queue, and the SLO was never defined. In week two a marketing campaign triples traffic, the queue backs up, and messages are delivered 6 hours late. Every gap was findable in a two-hour review. An ORR is cheap insurance against gaps that are obvious in hindsight.

## The standard

| Level | Statement | Verified by |
|---|---|---|
| Must | Every new production service, and any service with a major change (new region, new data store, 3x or greater load change, new critical dependency), completes an ORR before general availability. | ORR record linked from the launch ticket and service catalog; launch checklist gate |
| Must | ORR is completed with the [Template: Production Readiness Review (ORR)](../09-templates/orr-template.md), with evidence links for every item rather than assertions. | Review of the ORR document by the independent reviewer |
| Must | The review includes an independent reviewer from outside the owning team (a Bar Raiser for Tier 0 and Tier 1 services; tiers 0 to 3 are defined in [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)). | Reviewer sign-off recorded in the ORR |
| Must | Items scored as Red block launch unless a documented exception is approved by the owning director; Amber items have an owner and a date. | ORR scoring table; exception log |
| Should | Services re-run an ORR annually and after a Sev1, to confirm the evidence is still true. | ORR calendar; stale-ORR report |
| Should | Launch is staged: internal, then limited customers (for example 1 to 5 percent), then general, with SLO gates between stages. | Launch plan in the ORR; feature flag and rollout config |
| Must | ORR findings are tracked as tickets and reviewed in the WBR until closed. | Ticket query; WBR dashboard |

## How it works

### When to run it

```diagram
stages: design review | build | ORR draft | load test + game day | ORR review | staged launch
stages: GA
band: Findings fixed, evidence added: ORR review loops back to ORR draft
```

Start the ORR draft when the design is stable, not the week before launch; findings that need architecture change are cheap early and expensive late. A review meeting takes 60 to 90 minutes with the document pre-read.

### Areas and the evidence required

| Area | Question answered | Evidence examples | Linked standard |
|---|---|---|---|
| Ownership | Who is accountable and reachable at 3 a.m.? | Service catalog entry, rotation of 6 or more, escalation tree | [On-Call and Incident Response](on-call-and-incident-response.md) |
| SLOs and monitoring | How do we know it is healthy? | SLO registry entry, dashboards, burn-rate alarms with runbooks | [Observability and SLOs](observability-and-slos.md) |
| Deployment | Can we change it safely? | Pipeline with canary, bake, auto-rollback; rollback drill | [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md) |
| Capacity and scaling | Will it handle peak and growth? | Load test at 2x forecast peak, autoscaling policy, quota check | [Performance and Load Testing](../03-scaling-and-reliability/performance-and-load-testing.md) |
| Resilience | What happens when dependencies fail? | Timeouts, retries with backoff and jitter, circuit breakers, fault-injection results | [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md) |
| Availability and DR | How do we recover from a bad day? | Multi-AZ design, backup restore test, RTO and RPO stated and tested | [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md) |
| Security | Is it safe against misuse? | Threat model, least-privilege IAM review, scan results | [Security Engineering](security-engineering.md) |
| Data | Is data protected, retained and recoverable? | Classification, encryption, retention, deletion process | [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md) |
| Cost | Do we know what it costs at scale? | Cost model per unit, budget alarms, tagging | [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md) |
| Documentation | Can someone else run it? | README, runbooks tested by a non-author | [Documentation Standards](documentation-standards.md) |
| Support and comms | How do customers learn of problems? | Status communications plan, support runbook | Operating rhythm |

### Scoring

Each item is Green (evidence meets the standard), Amber (gap with an owner and date before GA or within 30 days post-launch) or Red (gap that creates unacceptable customer or business risk). Examples of automatic Red: no rollback path, no on-call, load test below 1x forecast peak, untested backup, no authorization on a data endpoint.

| Result | Meaning | Launch |
|---|---|---|
| Pass | All Green, or Amber with approved plans | Proceed |
| Conditional | Amber items with dated actions | Proceed to limited stage only until closed |
| Fail | Any Red without approved exception | Do not launch |

### Load test and game day gates

A credible ORR includes two executed experiments. The load test drives the service to at least 2x the forecast peak (or the limit of the largest planned campaign) and records the point where it degrades, the bottleneck and the autoscaling response. The game day injects at least three failures: a dependency timing out, an AZ loss and a bad deployment, with the on-call following the runbook. Findings feed back as ORR items.

### Staged launch

A staged launch moves from internal users to general availability (GA), and each stage must meet its gate before the next one starts.

```gates
title: Staged launch gates
caption: Each stage lists the gate it must meet before the next stage; all are shown pending because this is the standard path, not a run.
gate: Stage 0, internal users | pending | 1 to 3 days. Gate: no Sev2 and the SLO is met.
gate: Stage 1, 1 to 5 percent of customers | pending | 3 to 7 days. Gate: the SLO is met and more than 50 percent of the error budget remains.
gate: Stage 2, 25 percent of customers | pending | 3 to 7 days. Gate: capacity headroom above 30 percent.
gate: Stage 3, general availability | pending | Ongoing. Gate: the ORR is closed and runbooks are exercised.
outcome: Any Red item blocks launch unless the owning director approves an exception.
```

Between stages the team checks the gate with SLO data, not with a calendar date.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|---|---|---|---|
| Full ORR | New Tier 0 or Tier 1 service, new region, major data store | Minor feature on a stable service | 1 to 2 weeks calendar time; 2 to 3 engineer-days |
| Lightweight ORR (delta only) | Material change to a service with a current ORR | New service | Hours; needs prior ORR to be current |
| Self-attested checklist | Internal tools, Tier 3 | Customer-facing or regulated | Cheap; evidence not independently checked |
| Post-launch ORR | Never for new Tier 0 or Tier 1 | Always avoid | Gaps found by customers |

Launch is generally a one-way door for customer expectations (once customers depend on it, you cannot easily remove it); see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md). That justifies depth for Tier 0 and Tier 1 services and speed for reversible Tier 3 releases.

## Anti-patterns

> **Anti-pattern:** The ceremonial ORR. The document is filled in the day before launch with "yes" in every row and no evidence links; the reviewer has not read it.

- **Self-review only**, so blind spots stay hidden.
- **Launch date overrides Red items** without an executive-approved exception.
- **Evidence as assertion**: "we have alarms" instead of a link to them.
- **ORR as a one-time event**, never refreshed as traffic and dependencies change.
- **Treating the ORR as a security-only or ops-only review**, missing capacity, cost or data.
- **Findings with no owner**, tracked in the document and lost.

## Worked example

A team prepares to launch a document-processing API. Their ORR draft scores: Ownership Green; SLO Amber (latency target defined, availability SLO missing); Deployment Green; Capacity Red (load test at 0.8x forecast peak and the OCR dependency throttles at 50 rps, below forecast 120 rps); Resilience Amber (no circuit breaker on OCR). The independent reviewer asks for evidence of throttle behavior. The team adds a queue in front of OCR with bounded concurrency, re-runs the load test at 2.2x forecast, and sees p99 stay under target with queue age as the saturation signal. The Red clears; the Amber items get tickets due in 14 days; launch proceeds at 5 percent traffic with an error-budget gate. The review cost about three engineer-days and moved the capacity fix before launch rather than into an incident.

## Review questions a Bar Raiser will ask

- Which item is your weakest, and why did you rate it that way?
- Show me the load test result at 2x forecast peak and the bottleneck it revealed.
- What do you do when each hard dependency fails, and have you tested it?
- What is the rollback path, and when did you last execute it?
- Who is the independent reviewer and what did they challenge?
- What would make you delay the launch, and who decides?

## Related pages

- [Template: Production Readiness Review (ORR)](../09-templates/orr-template.md)
- [Observability and SLOs](observability-and-slos.md)
- [On-Call and Incident Response](on-call-and-incident-response.md)
- [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md)
- [Testing Strategy](testing-strategy.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [Well-Architected Reviews](../04-aws-cloud-enforcement/well-architected-reviews.md)
