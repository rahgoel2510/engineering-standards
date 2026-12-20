---
title: Engineering Practices
labels: engineering-practices, overview
status: draft
owner: TBD
---

This section holds the day-to-day practices that decide whether a team ships safely and keeps shipping. Each page states a small set of rules, explains the mechanism behind them, and names how compliance is verified. The standards are deliberately mechanism-first: a practice that depends on people remembering to do it will fail on the worst day, so each page pushes the practice into a pipeline, a gate, an alarm or a review.

## In 60 seconds

- **Why it matters:** Teams that skip these practices ship slower and break more. Customers feel every outage that a pipeline, gate or alarm would have caught.
- **What you do:**
    1. Start here if you build or run a service, new or senior.
    2. Read the three pages below in order, one sitting each.
    3. Check each page's "The standard" table for what you must do.
    4. Use the review questions to test your own team before a review.
- **Reading order:** [Code Quality and Review](code-quality-and-review.md), then [Testing Strategy](testing-strategy.md), then [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md).
- **Start with:** [Code Quality and Review](code-quality-and-review.md), because every change begins with a pull request.

## How the pages fit together

```diagram
caption: Write code | Prove it works | Ship it | Run it | Learn
stages: Code Quality and Review | Testing Strategy | CI/CD and Deployment Safety | Observability and SLOs | On-Call and Incident Response
band: Security Engineering applies at every stage
cols: Documentation Standards | Production Readiness Review | Technical Debt Management
```

Code quality and testing keep defects out of the artifact. CI/CD limits the blast radius of the defects that get through. Observability and SLOs tell you when a defect is hurting customers. On-call and incident response restore service and feed learning back into the earlier stages. Production Readiness Review is the gate that checks all of the above before launch, and Technical Debt Management keeps the whole system from decaying.

## Top 5 tenets for this section

1. **Mechanisms beat intentions.** If a standard is not enforced by a pipeline, a gate or an alarm, treat it as a wish.
2. **Small changes, shipped often, are safer than big changes shipped rarely.** Size limits on PRs and deploys are a safety control.
3. **Every customer-facing service has an SLO and an owner who gets paged.** No SLO means no way to know whether you are reliable.
4. **Production changes are reversible by default.** Rollback must be automatic, rehearsed and faster than the fix-forward.
5. **We fix the system, not the person.** Every Sev1 and Sev2 gets a blameless COE with owned, dated action items.

## Pages in this section

| Page | What it decides |
|---|---|
| [Code Quality and Review](code-quality-and-review.md) | PR size, review turnaround, reviewer rules, static analysis gates |
| [Testing Strategy](testing-strategy.md) | Test pyramid, coverage targets, flaky test policy, test environments |
| [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md) | Pipeline stages, canary and bake times, automatic rollback |
| [Security Engineering](security-engineering.md) | Threat modeling, secrets, dependency and supply chain controls |
| [Observability and SLOs](observability-and-slos.md) | Golden signals, SLO targets, error budgets, alarm design |
| [On-Call and Incident Response](on-call-and-incident-response.md) | Rotation load limits, severity definitions, COE process |
| [Documentation Standards](documentation-standards.md) | Which documents are mandatory, ownership, freshness |
| [Production Readiness Review (ORR)](production-readiness-review.md) | Launch gate, scoring, sign-off |
| [Technical Debt Management](technical-debt-management.md) | Debt register, capacity allocation, paydown prioritization |

## Related sections

- [Engineering Tenets](../engineering-tenets.md) for the company-wide principles these practices implement.
- [Scaling and Reliability](../03-scaling-and-reliability/_index.md) for the design patterns that make the SLOs achievable.
- [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md) for the guardrails that verify several standards here.
- [Architecture Governance and Bar Raising](../06-architecture-governance/_index.md) for how exceptions and reviews are run.
- [Templates](../09-templates/_index.md) for the COE and ORR templates referenced throughout.
