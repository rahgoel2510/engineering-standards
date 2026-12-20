---
title: Operating Rhythm and Team Metrics
labels: operating-rhythm, metrics, index
status: draft
owner: TBD
---

Standards only matter if we inspect them on a cadence. This section defines the recurring meetings and reports that keep engineering honest (weekly, bi-weekly, every two weeks for the Architecture Committee, and quarterly), the scorecard each team uses to see its own health, the precise definitions behind every number, and how we track adoption of Must standards and the health of the people doing the work.

> **Tenet:** Metrics exist to help teams find and fix problems, not to rank people. Every number has a definition, an owner, a data source and a paired metric.

## In 60 seconds

- **Why it matters:** Without a regular rhythm, standards slip quietly. Teams pick metrics that flatter them, and problems surface only after customers feel them.
- **What you do:**
    1. Join the weekly and bi-weekly reviews that fit your role; see the cadence table below.
    2. Pick your team's metrics by starting from a goal, not a dashboard.
    3. Use the shared definitions, so one number means the same thing everywhere.
    4. Treat metrics as a way to find problems, never to rank people.
- **Who it is for:** team leads and engineers who set or read metrics, and leaders who run the reviews.
- **Reading order:** [Goal-Question-Metric](goal-question-metric.md), then [DORA Metrics Explained](dora-metrics-explained.md), then [SPACE Framework](space-framework.md).
- **Start with:** [Goal-Question-Metric](goal-question-metric.md), to learn why you measure before choosing what.

## The cadence

| Rhythm | Page | Audience | Purpose |
|--------|------|----------|---------|
| Weekly | [Weekly Business Review](weekly-business-review.md) | Engineering leadership and team leads | Inspect metrics, find variance, assign actions |
| Weekly | [Weekly Status Report](weekly-status-report.md) | Executives (summary) and stakeholders (detail) | Communicate progress, risk and asks |
| Bi-weekly | [Bi-weekly Project Update](biweekly-project-update.md) | Project stakeholders | Milestones, scope, risk and decisions per project |
| Every 2 weeks, plus an ad hoc slot for urgent decisions | [Architecture Committee](architecture-committee.md) | Principal engineers, architects, tech leads | Decide on one-way doors, review pilots, showcase ideas |

### Who attends and who owns

Only facts stated on the linked pages are shown. TBD means the page does not say.

| Meeting or report | Who attends or reads | Who owns or runs it | Cadence |
|---|---|---|---|
| [Weekly Business Review](weekly-business-review.md) | Engineering director (chair), team leads or managers, SRE or operations lead, security partner, product partner as needed | Chair is the engineering director; facilitator rotates among managers each quarter; scribe rotates weekly | Weekly, 60 minutes |
| [Weekly Status Report](weekly-status-report.md) | Executives (summary) and stakeholders (detail) | Each team publishes its own; named owner TBD | Weekly, default Friday noon local |
| [Bi-weekly Project Update](biweekly-project-update.md) | Project stakeholders, sponsor, dependent teams, product partners | The project owner (owner TBD per project) | Every two weeks |
| Scorecard check ([Team Scorecard](team-scorecard.md)) | The team; leadership sees the same page | Tech Lead runs the weekly check; PM/TPM runs the monthly review | Weekly 15 minutes; monthly 45 minutes |
| [Architecture Committee](architecture-committee.md) | 5 to 9 voting members, security partner, operations or SRE partner, secretary; presenters and guests as needed | Chair rotates every 6 months (TBD); secretary keeps agenda, notes and ADRs | Every 2 weeks, 60 minutes (TBD) |

### How the metrics follow the quarter

The quarter here is the program increment (PI) quarter described in [Quarterly Cadence and PI Planning](../00-delivery-workflow/quarterly-cadence-and-pi-planning.md), and the timeline shows the four rhythms from the shortest to the longest.

```timeline
title: Four rhythms, one quarter
caption: The shortest loop inspects the scorecard and the longest resets it each program increment quarter.
quarter: Every week | Inspect | Scorecard metrics against their bands in the weekly review, the weekly scorecard check and the weekly status report.
quarter: Every two weeks | Decide | Project milestones, forecast, risks and decisions, plus architecture decisions and exceptions.
quarter: Every month | Review | Monthly scorecard metrics, such as the DORA four, standards adoption and cost, in the 45-minute review.
quarter: Each PI quarter | Reset | Team health pulse survey, and a scorecard reset with leadership using bands replaced from baseline.
```

The table below says where each rhythm is reviewed.

| When | What is reviewed | Where |
|---|---|---|
| Every week | Delivery, flow, reliability, on-call load and other scorecard metrics against their bands; open actions | [Weekly Business Review](weekly-business-review.md), the weekly scorecard check, and the [Weekly Status Report](weekly-status-report.md) |
| Every two weeks | Project milestones, forecast, risks and decisions; architecture decisions and exceptions | [Bi-weekly Project Update](biweekly-project-update.md) and the [Architecture Committee](architecture-committee.md) |
| Every month | Monthly scorecard metrics (the DORA four, standards adoption, cost and others) in the 45-minute review | [Team Scorecard](team-scorecard.md) |
| Each PI quarter | Team health pulse survey; scorecard reset with leadership and bands replaced from baseline; the metrics that PI work is expected to move (PI-to-metric link: owner TBD) | [Team Health and Engagement](team-health-and-engagement.md), [Team Scorecard](team-scorecard.md), [Standards Adoption Tracking](standards-adoption-tracking.md) |

How PI planning chooses which metrics a quarter's work should move, and who records that, is not stated elsewhere (TBD).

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
