---
title: "Template: Production Readiness Review (ORR)"
labels: template, orr, operations
status: draft
owner: TBD
---

A Production Readiness Review (ORR) confirms that a system is ready to run in production before customers depend on it, and again after major change. It asks whether the team can detect, diagnose, mitigate and recover from failure at the expected scale. The practice and its standards are in [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md); the review bar is in [Bar Raising](../06-architecture-governance/bar-raising.md). Copy the block below, fill in every row with evidence (a link, a screenshot reference, a test result), and mark gaps honestly.

## In 60 seconds

- **Why it matters:** A launch without a readiness review finds its gaps in production. Customers hit missing alarms, untested rollbacks and absent runbooks.
- **What you do:**
    1. Schedule the review at least 2 weeks before launch.
    2. Fill in every row with evidence; "yes" without a link counts as "no".
    3. Give each gap an owner and a date.
    4. Mark each gap as launch-blocking or not.
    5. Get a Bar Raiser to score it and pick a rating.
- **Start with:** [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md) to learn the practice behind this checklist.

## How to use this template

- Schedule the ORR at least 2 weeks before launch; start the document 4 weeks before.
- "Yes" without evidence is "No". Link to dashboards, runbooks, test results and tickets.
- Each gap gets an owner and a date, and is classified as launch-blocking or not.
- A Bar Raiser independent of the team reviews the completed document and scores operability and failure modes.
- Re-run the ORR for significant change: new region, new dependency, 3x scale, new data class.

## Template

```markdown
# ORR: <Service name>

Header
- Service owner: TBD     On-call team: TBD     Bar Raiser: TBD
- Launch date: YYYY-MM-DD     ORR date: YYYY-MM-DD     Service tier: 0 / 1 / 2 / 3 (service tier: criticality, not review level)
- Design document: <link>     ADRs: <links>     Threat model: <link>
- Customer impact if unavailable: TBD     Dependencies: TBD

## 1. Service overview
Purpose, customers, architecture sketch, data flows, regions and accounts,
critical dependencies and their owners. One page maximum.

## 2. SLOs and measurement
| SLI | SLO target | Measured where | Dashboard | Status |
|-----|-----------|----------------|-----------|--------|
| Availability | TBD (for example 99.9 percent) | TBD | TBD | Met / Gap |
| Latency p99 | TBD | TBD | TBD | Met / Gap |
| Error rate | TBD | TBD | TBD | Met / Gap |
Error budget policy defined and agreed with product? Yes / No (link).

## 3. Monitoring and alarms
| Check | Evidence | Status |
|-------|----------|--------|
| Alarms for each SLO symptom, tied to customer impact | Alarm list | Met / Gap |
| Each paging alarm has a runbook link | Alarm to runbook mapping | Met / Gap |
| Dashboards for health, dependencies and capacity | Links | Met / Gap |
| Synthetic canary tests exercise critical paths | Canary config | Met / Gap |
| Structured logs, traces and correlation IDs | Sample | Met / Gap |

## 4. Deployment and change safety
Pipeline stages and gates; automated tests; canary or cell rollout; automatic
rollback triggers; feature flags; rollback rehearsed within 30 days (date and
result); schema and config change safety; deployment frequency and size.

## 5. Capacity and scalability
Peak load estimate and basis; load test results (date, scale achieved as a
multiple of peak, bottleneck found); headroom (target at least 2x peak);
autoscaling configuration and limits; account and service quotas checked;
cost at expected and 5x load.

## 6. Resilience and failure modes
| Failure scenario | Expected behavior | Tested (date, method) | Status |
|------------------|-------------------|-----------------------|--------|
| Dependency unavailable | Degrade gracefully; circuit breaker | TBD | Met / Gap |
| Dependency slow | Timeouts and bounded retries with backoff and jitter | TBD | Met / Gap |
| Instance or AZ loss | Continues within SLO | TBD | Met / Gap |
| Region loss (if in scope) | Failover per DR plan | TBD | Met / Gap |
| Overload or traffic spike | Load shedding, rate limits | TBD | Met / Gap |
| Bad deploy | Rollback within TBD minutes | TBD | Met / Gap |
| Data corruption or deletion | Restore within RTO | TBD | Met / Gap |

## 7. Data protection and recovery
Backup schedule and retention; restore tested (date and measured recovery
time versus RTO); RPO and RTO targets; encryption; data retention and deletion
policy; point-in-time recovery enabled.

## 8. Security
Threat model reviewed (date); least-privilege roles; secrets management and
rotation; encryption in transit and at rest; vulnerability scanning and patch
SLAs; logging and audit trail; penetration test or review (TBD); compliance
obligations.

## 9. Operations and on-call
On-call rotation size (at least TBD people), escalation path, paging policy;
runbooks for top failure modes; handover and training completed; toil
estimate; incident process known; ticket and status-page integration;
support and customer-communication plan.

## 10. Dependencies and limits
Upstream and downstream services, owners, SLAs and contact paths; rate limits
and quotas, both ours and theirs; contract changes communicated.

## 11. Launch plan
Phased rollout, stage gates and success metrics; rollback criteria; launch
checklist; war room and staffing; communication plan.

## 12. Standards compliance
List every applicable Must standard and its status. Open exceptions with IDs
and expiry dates.

## 13. Gaps and actions
| ID | Gap | Launch-blocking | Owner | Due | Ticket |
|----|-----|-----------------|-------|-----|--------|
| 1 | TBD | Yes / No | TBD | YYYY-MM-DD | TBD |

## 14. Bar Raiser assessment
Operability score _/5; failure modes score _/5; decision: Ready / Ready with
conditions / Not ready; conditions and verification dates; follow-up review date.
```

## Readiness rating

| Rating | Meaning | Action |
|--------|---------|--------|
| Ready | All launch-blocking items met | Launch as planned |
| Ready with conditions | Non-blocking gaps with owners and dates, risk accepted by the service owner | Launch; track conditions |
| Not ready | Any launch-blocking gap open | Delay or reduce scope; re-review |

## Related pages

- [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [Template: Correction of Errors (COE)](coe-template.md)
- [Templates](_index.md)
