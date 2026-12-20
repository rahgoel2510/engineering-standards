---
title: Operating Rhythm and Team Metrics
labels: operating-rhythm, metrics, index
status: draft
owner: TBD
---

Standards only matter if we inspect them on a cadence. This section defines the recurring meetings and reports that keep engineering honest (weekly, bi-weekly, monthly), the scorecard each team uses to see its own health, the precise definitions behind every number, and how we track adoption of Must standards and the health of the people doing the work.

> **Tenet:** Metrics exist to help teams find and fix problems, not to rank people. Every number has a definition, an owner, a data source and a paired metric.

## The cadence

| Rhythm | Page | Audience | Purpose |
|--------|------|----------|---------|
| Weekly | [Weekly Business Review](weekly-business-review.md) | Engineering leadership and team leads | Inspect metrics, find variance, assign actions |
| Weekly | [Weekly Status Report](weekly-status-report.md) | Executives (summary) and stakeholders (detail) | Communicate progress, risk and asks |
| Bi-weekly | [Bi-weekly Project Update](biweekly-project-update.md) | Project stakeholders | Milestones, scope, risk and decisions per project |
| Monthly or as scheduled | [Architecture Committee](architecture-committee.md) | Principal engineers, architects, tech leads | Decide on one-way doors, review pilots, showcase ideas |

## The measurement system

| Page | What it defines |
|------|-----------------|
| [Team Scorecard](team-scorecard.md) | The per-team layout across delivery, flow, reliability, load, quality, security, cost, standards, health and AI |
| [Metric Definitions](metric-definitions.md) | Formula, data source, frequency, owner and pitfalls for each metric |
| [Standards Adoption Tracking](standards-adoption-tracking.md) | How Must-standard compliance is computed and how exceptions age |
| [Team Health and Engagement](team-health-and-engagement.md) | Surveys, on-call health, attrition and acting on results |

## How the pieces connect

```diagram
band: Data sources: Git, CI/CD, Jira, PagerDuty, CloudWatch, Security Hub, Cost Explorer
band: Defined by Metric Definitions
stages: Team Scorecard | Weekly Business Review | Actions, owners, dates
band: Weekly Business Review also feeds
cols: Weekly Status Report | Bi-weekly Project Update
band: Team Scorecard also feeds
cols: Standards Adoption Tracking | Team Health
band: Architecture Committee (decisions)
```

## Related sections

- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) for reliability targets.
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md) for how standards and exceptions are governed.
- [AI Engineering](../07-ai-engineering/_index.md) for AI adoption policy and pilots.
- [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md) for the cost allocation behind the cost metrics.
