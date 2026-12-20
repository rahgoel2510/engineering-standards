---
title: Well-Architected Reviews
labels: aws, well-architected, review, governance
status: draft
owner: TBD
---

The AWS Well-Architected Framework organizes architecture quality into six pillars: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization and Sustainability. A Well-Architected Review (WAR) is a structured conversation that compares a workload to those pillars, identifies high-risk issues (HRIs), and produces a tracked remediation plan. Automated guardrails catch known misconfigurations; a WAR catches the design-level risks no scanner can see. This page defines when a review is required, how it runs, how it is scored, and how remediation is tracked to closure.

> **Tenet:** A review that produces no tracked actions was a meeting. Every high-risk item gets an owner, a Jira ticket and a due date, or an approved exception.

## Why this matters

A team ships a service that passes every Config rule and Security Hub control, yet it has a single-AZ database, no load shedding, no tested restore and an on-call rotation of one person. Nothing is "misconfigured", so no guardrail fires; the first AZ impairment becomes a customer-visible outage. WARs surface exactly these gaps while they are cheap to fix. Doing them consistently also builds a shared language across teams and a portfolio view of risk that leadership can act on.

## The standard

| ID | Level | Statement | Verified by |
|----|-------|-----------|-------------|
| STD-AWS-091 | Must | A WAR is completed before launch of any new Tier-1 or Tier-2 workload, and again at least every 12 months (6 months for Tier 1). | AWS Well-Architected Tool workload record with milestone dates; quarterly report of workloads past due |
| STD-AWS-092 | Must | A WAR is triggered by defined events: new workload, a one-way-door architecture change, Region or data-store change, a Sev1 incident with architectural root cause, or a new data classification of Confidential or higher. | Design review checklist and COE template field "WAR trigger?"; see [Design Review Process](../06-architecture-governance/design-review-process.md) |
| STD-AWS-093 | Must | Each workload is recorded in the Well-Architected Tool (account-registry linked) with all six pillars answered; custom lenses used where defined (TBD for Serverless, SaaS, Data Analytics as applicable). | Tool API export compared to the workload inventory |
| STD-AWS-094 | Must | The review is facilitated by someone outside the owning team (an architect or Bar Raiser), and the output includes a written summary of risks in narrative form. | Review record in the tool plus link to the summary document |
| STD-AWS-095 | Must | Every High Risk Issue produces a Jira issue of type Risk or Task in the owning team's project with the label `war-hri`, an owner and a due date within the SLA below. | Jira JQL dashboard; automated sync from the tool's improvement plan |
| STD-AWS-096 | Must | HRIs are remediated within 90 days (30 days for Security pillar HRIs and for any HRI on a Tier-1 data store); otherwise a time-boxed exception is filed. | Weekly open-HRI age report; breach escalates per the exceptions process |
| STD-AWS-097 | Should | Medium Risk Issues (MRIs) are triaged within the review week and scheduled or accepted within 180 days. | Jira label `war-mri` aging report |
| STD-AWS-098 | Must | Workloads without a completed WAR within their cadence are listed on the monthly operating review and cannot start new customer-facing feature work beyond TBD days without a plan. | Monthly review artifact; engineering director sign-off |
| STD-AWS-099 | Should | Teams run a 60-minute lightweight self-assessment of the Security and Reliability pillars quarterly between full reviews. | Tool milestone entries |
| STD-AWS-100 | Should | Review findings feed the architecture backlog and the standards process: any pattern appearing in 3 or more workloads becomes a candidate standard or shared module. | Quarterly roll-up reviewed by the architecture committee |

## How it works

### Which workloads, how often

| Tier | Definition (TBD calibrate) | WAR depth | Cadence |
|------|----------------------------|-----------|---------|
| Tier 1 | Customer-facing, revenue or safety critical, availability target 99.95 percent or higher | Full six pillars, all questions, external facilitator | Pre-launch, then every 6 months |
| Tier 2 | Customer-facing or internal critical, 99.9 percent | Full six pillars, may skip sustainability deep dive | Pre-launch, then every 12 months |
| Tier 3 | Internal, rebuildable, no customer data | Security and Cost pillars; lightweight | Every 18 to 24 months or on trigger |
| Tier 4 | Sandbox, prototypes | None; guardrails only | n/a |

### The six pillars and what a review probes

| Pillar | Key design questions | Typical HRIs | Guardrail overlap |
|--------|---------------------|--------------|-------------------|
| Operational Excellence | Are deployments automated and reversible? Are runbooks tested? Are SLOs and alarms defined? | No runbook, manual deploys, no game day | IaC pipeline, [Production Readiness Review](../01-engineering-practices/production-readiness-review.md) |
| Security | Is identity least privilege? Is data classified and encrypted? Is detection in place and incident response rehearsed? | Shared admin roles, no key rotation, no IR plan | SCPs, Security Hub, Config |
| Reliability | What happens when an AZ fails? Are limits and quotas known? Are backups restored? | Single AZ, no retry budgets, unbounded queues | Config backup rules, [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md) |
| Performance Efficiency | Was the compute and data store chosen from data? Are load tests current? | Default instance sizes, no caching strategy | [Performance and Load Testing](../03-scaling-and-reliability/performance-and-load-testing.md) |
| Cost Optimization | Is there a unit cost? Are commitments and rightsizing used? | No budgets, idle fleet, wrong storage class | Budgets, anomaly detection |
| Sustainability | Is utilization high? Are efficient instances (Graviton) and managed services used? Is data retained longer than needed? | Overprovisioned fleet, unbounded retention | Compute Optimizer, lifecycle policies |

### Review process (two weeks end to end)

1. **Prepare (week 0):** The team creates or updates the workload in the Well-Architected Tool, attaches the architecture diagram, SLOs, data classification, last incident review and the previous review's open items. Pre-read: a 2 to 4 page narrative (what the workload does, customers, traffic, failure scenarios considered).
2. **Facilitated session (week 1):** 2 to 3 hours per two pillars, never one long marathon. The facilitator reads questions aloud; the team answers with evidence (a dashboard, a runbook, a test result), not assertion. If an answer cannot be evidenced, it is marked as not met.
3. **Risk triage (same day):** Classify each gap as High Risk Issue (HRI), Medium Risk Issue (MRI) or none, using the tool's rating and the rubric below. Disagreements go to the Bar Raiser; the team can disagree but the rating stands until evidence changes it (have a backbone, then commit).
4. **Improvement plan (week 1):** Create Jira tickets from the plan. Each ticket names the pillar, the question ID, the risk level, the owner, the due date.
5. **Read-out (week 2):** The owner presents the summary to the engineering director and the architecture committee: risks, plan, and asks. The milestone is saved in the tool.
6. **Track:** Weekly open HRI age report. Re-review at cadence or on trigger.

### Scoring rubric

The tool reports counts of HRIs and MRIs per pillar; Cubic adds a simple health score to compare workloads on one page:

| Score | Rule | Meaning | Required action |
|-------|------|---------|-----------------|
| Green | 0 HRI; at most 3 MRI; all Security questions answered | Healthy | Maintain cadence |
| Amber | 1 to 2 HRIs, none in Security or on Tier-1 data stores | Plan required | Tickets with 90-day SLA; director visibility |
| Red | 3 or more HRIs, or any Security HRI, or any HRI on a Tier-1 data store with no backup restore evidence | Launch gate or remediation sprint | 30-day SLA; launch blocked for new workloads; weekly status |

Starting thresholds are TBD for calibration against the first 10 reviews; revise through the standards lifecycle.

HRI examples that default to High: single point of failure for a Tier-1 dependency; no tested restore; AdministratorAccess on workload runtime roles; no alarm on the primary SLI; secrets in source; unbounded fan-out with no backpressure; no capacity or quota review for a launch with a known peak.

### Remediation tracking in Jira

Standard ticket fields:

```text
Project:     owning team project
Issue type:  Risk (or Task)
Summary:     [WAR][REL][REL-9] No tested restore for ledger-db
Labels:      war-hri, pillar-reliability, workload-payments-ledger
Priority:    High
Due date:    review date + SLA (90 d; 30 d for Security / Tier-1 data)
Fields:      Workload (TBD custom field), WAR milestone ID, Risk owner, Exception ID (if any)
```

A saved Jira filter per director (`labels = war-hri AND resolution = Unresolved`) drives the weekly report: count, oldest age, items past due. Closing a ticket requires evidence (link to the test, the PR, the dashboard) and the facilitator's confirmation for Security and Reliability HRIs. If the due date cannot be met, the owner files a time-boxed exception with compensating controls, not a silent date change; see [Cloud Exceptions Process](exceptions-process.md).

### Numbers to hold the process to

| Measure | Target |
|---------|--------|
| Review lead time from request to facilitated session | 10 business days or less |
| Time from session to Jira tickets created | 2 business days |
| Share of Tier-1 and Tier-2 workloads with a current review | 100 percent (report below 90 percent to the director) |
| Median HRI age | Under 45 days |
| HRIs past SLA | Zero without an approved exception |
| Evidence-backed answers (versus asserted) | Above 80 percent of answered questions |

Reviewers record the reviewed architecture version (Git SHA or ADR number), so a later reader can tell what the review actually covered.

## Trade-offs and decisions

| Decision | Option | Use when | Avoid when | Cost |
|----------|--------|----------|-----------|------|
| Review depth | Full six-pillar | Tier 1 and 2, launches | Small internal tools | 2 to 3 sessions plus prep per workload |
| Review depth | Lightweight (Security, Reliability) | Quarterly refresh, Tier 3 | First review of a Tier 1 workload | About 60 to 90 minutes |
| Facilitator | Internal architect or Bar Raiser | Default; builds knowledge | Conflict of interest | Architect time |
| Facilitator | AWS Solutions Architect or partner | New to the framework, complex migrations | Routine reviews | Free via account team or paid partner |
| Lens | Custom lenses | Recurrent domain patterns (serverless, data) | One-off workloads | Authoring cost |
| Gate type | Hard launch gate | Red score, Security HRIs | Amber items with plans | Can delay launches; set expectations early |

A Well-Architected Review is a two-way door: it advises. Treat its HRIs as binding for Security and data durability, because those failures are one-way doors; treat the rest as strongly recommended with accountable exceptions. See [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Anti-patterns

> **Anti-pattern:** Running the review as a questionnaire the team fills out alone. Self-scored reviews cluster at "we are fine" and surface nothing.

- Answering with intent ("we plan to add alarms") instead of evidence ("here is the alarm and its last firing").
- Creating tickets but never reporting their age; HRIs become permanent residents of the backlog.
- Using WAR scores as a performance ranking of teams. People will then game the answers; use scores to direct help.
- Only reviewing at launch. Architectures drift; the cadence and triggers are what keep it honest.
- Treating the Sustainability pillar as optional decoration, then missing the cost savings that usually come with it (utilization, Graviton, retention).

## Worked example

A Tier-1 notification service is nine months old. Its first WAR flagged: no tested restore for its DynamoDB table (REL), publish path with unbounded retries (REL), and a Lambda role with wildcard S3 access (SEC). Score: Red. Jira shows three tickets labeled `war-hri`; the Security one is due in 30 days, the others in 90. By day 21 the team grants least-privilege access (Access Analyzer policy generation), by day 45 they run a point-in-time restore game day and record a 38-minute recovery against a 60-minute RTO, and by day 80 they add retry budgets and a DLQ with an alarm. The facilitator confirms evidence, closes the tickets, the score becomes Green, and the architecture committee notes that the retry-budget pattern appeared in 3 workloads, becoming a candidate shared construct.

## Review questions a Bar Raiser will ask

- What evidence do you have for this answer, not what do you believe?
- Which high-risk issues are older than their SLA, and why?
- What would have to be true for this workload to survive the loss of an AZ, and when did you last test it?
- Which of these risks is a one-way door that we are accepting by default?
- What changed since the last review that should have triggered this one earlier?

## Related pages

- [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Cloud Exceptions Process](exceptions-process.md)
- [Detective Guardrails and Findings SLAs](detective-guardrails.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [Tagging and Cost Governance](tagging-and-cost-governance.md)
