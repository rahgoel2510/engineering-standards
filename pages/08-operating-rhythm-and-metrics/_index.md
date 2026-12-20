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
| [DORA Metrics Explained](dora-metrics-explained.md) | The four keys, how to measure each precisely, and how they feed the scorecard |
| [SPACE Framework](space-framework.md) | Five dimensions and three levels of developer productivity, and why one dimension is never enough |
| [Developer Experience and DX Core 4](devex-and-core-4.md) | Flow, feedback loops and cognitive load; speed, effectiveness, quality and impact; surveys with system data |
| [Goal-Question-Metric (GQM)](goal-question-metric.md) | The method for choosing a metric from a goal; what people mean by "the G metric" |
| [Choosing Metrics by Team Type](choosing-metrics-by-team-type.md) | Starting sets of 4 to 6 metrics for platform, product, data, SRE and mobile teams |
| [Engineering Metrics Anti-Patterns](engineering-metrics-anti-patterns.md) | Goodhart's law, gaming, vanity metrics, stack ranking, and what we never measure |

## Reading order for metrics frameworks

1. [Goal-Question-Metric (GQM)](goal-question-metric.md): start with the goal and the question, not the dashboard.
2. [DORA Metrics Explained](dora-metrics-explained.md): the delivery measures every team shares.
3. [SPACE Framework](space-framework.md): why a balanced set spans several dimensions.
4. [Developer Experience and DX Core 4](devex-and-core-4.md): friction, surveys and the Core 4 grouping.
5. [Choosing Metrics by Team Type](choosing-metrics-by-team-type.md): pick your 4 to 6.
6. [Engineering Metrics Anti-Patterns](engineering-metrics-anti-patterns.md): what can go wrong, and what we never measure.
7. Then [Metric Definitions](metric-definitions.md) and [Team Scorecard](team-scorecard.md) for the exact formulas and layout.

## Metrics glossary

| Term | One line |
|------|----------|
| DORA | DevOps Research and Assessment, the research programme behind the four delivery keys |
| SPACE | Satisfaction, Performance, Activity, Communication, Efficiency: a framework for measuring developer productivity across dimensions |
| DevEx | Developer experience: feedback loops, cognitive load and flow state as developers feel them |
| Core 4 | The DX Core 4 framework grouping measures into speed, effectiveness, quality and impact |
| GQM | Goal-Question-Metric, the method of deriving metrics from a goal through questions; "the G metric" usually means this |
| SLI | Service level indicator: a measured value of user-visible service behaviour, such as the share of successful requests |
| SLO | Service level objective: the target for an SLI over a period |
| Error budget | The allowed unreliability implied by the SLO (100 percent minus the target) that a team can spend on change and risk |
| Cycle time | Elapsed time to complete a unit of work from when work starts to when it is done; define the start and end points |
| Lead time | In DORA, the time from first commit to running in production; lead time for a work item runs from request to delivery, so name which one you mean |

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
