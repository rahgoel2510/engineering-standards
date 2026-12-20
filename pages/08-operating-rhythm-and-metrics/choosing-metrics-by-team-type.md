---
title: Choosing Metrics by Team Type
labels: metrics, team-types, scorecard, explainer
status: draft
owner: TBD
---

The same four delivery numbers do not mean the same thing for a payments product team, a data platform, an SRE group and a mobile app team. A mobile team cannot deploy to users daily because app stores gate its releases. A platform team's customers are other engineers. An SRE team's work is mostly invisible when it goes well. This page gives a starting set of 4 to 6 metrics for five common team types (platform, product, data, SRE, mobile), explains why each fits, and shows how to adapt the standard [Team Scorecard](team-scorecard.md) without breaking comparability of definitions.

> **Tenet:** Same definitions everywhere, different emphasis by team type. Compare a team with its own trend and with its own mission, never with a team that does different work.

## In 60 seconds

- **Why it matters:** Judge a platform team by a checkout team's numbers and it will deploy too often or hide its real value.
- **What you do:**
    1. Name your team type and your customer.
    2. Write one goal for the half in Goal-Question-Metric form.
    3. Pick 4 to 6 metrics for your type, covering at least three SPACE dimensions.
    4. Keep the common core on your scorecard; types add to it.
    5. Baseline for 8 to 12 weeks; never compare against a different type.
- **Start with:** [Goal-Question-Metric](goal-question-metric.md), to turn your goal into questions and metrics.

## Why this matters

A platform team is asked why its "deployment frequency" is lower than the checkout team's. The platform team runs the shared Kubernetes layer; each change is risky and gated, and the real question is whether its customers (other engineers) are happy and unblocked. If it is judged on the checkout team's metrics, it will deploy more often than is safe, or hide its real value. Choosing metrics to fit the work keeps the numbers honest and keeps the right conversation going.

All teams still keep the common core on the scorecard. The sets on this page are what each type adds or emphasises.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each team declares its team type and picks its 4 to 6 emphasised metrics from this page (or records a reason for a different set) at the start of each half | Scorecard header; metric registry |
| Must | Team-type sets add to, and never replace, the common scorecard core (delivery pairs, reliability, health) | Scorecard template check |
| Should | Teams do not compare their emphasised metrics against teams of a different type; cross-team views group by type | WBR template; dashboard configuration |

## How it works

### Start from the common core

Every team shows these on its scorecard regardless of type (see [Team Scorecard](team-scorecard.md)):

- The four delivery keys, each beside its pair ([DORA Metrics Explained](dora-metrics-explained.md)).
- Reliability against SLOs, for any team that runs a service.
- Team health and on-call load ([Team Health and Engagement](team-health-and-engagement.md)).

Then each team type adds its emphasis. Thresholds below are illustrative, set your own after a baseline.

```diagram
title: Common core plus team-type emphasis
band: Common core: delivery keys with pairs, SLO attainment, team health
cols: Platform | Product | Data | SRE | Mobile
band: Each adds 4 to 6 metrics, chosen with Goal-Question-Metric
```

### How to choose

1. Name your team type and your customer (end users, other engineers, analysts, the business).
2. Write one goal for the half in GQM form ([Goal-Question-Metric](goal-question-metric.md)).
3. Pick 4 to 6 metrics from the set for your type that answer the goal's questions, with at least three SPACE dimensions covered and one perceptual ([SPACE Framework](space-framework.md)).
4. Take a baseline for 8 to 12 weeks. Review at half-year.

### Platform teams

**Customer:** other engineering teams. **Mission:** make the paved road faster, safer and easier than any alternative.

| Metric | Why it fits | Source |
|--------|-------------|--------|
| Developer satisfaction with the platform (survey item or NPS-style) | The platform's customers are engineers; their view is the outcome | Pulse survey |
| Time to first deploy for a new service or new joiner | Shows the real onboarding cost of the platform | Template or scaffold logs; PR data |
| Adoption of the paved road: share of services on the golden path | A platform nobody uses delivers nothing | Service catalog; tag policy |
| Platform reliability (SLO attainment, error budget) | Failures cascade to every customer | Monitoring |
| Support load: tickets and questions per consuming team, time to first response | Cognitive load and friction handed to the platform | Ticketing; chat tags |
| Change failure rate of platform releases | A platform failure hits every consumer | Deploy and incident data |

Pitfall: counting features shipped. Count removed friction and adoption instead.

### Product teams

**Customer:** end users and the business. **Mission:** ship changes that improve outcomes safely and quickly.

| Metric | Why it fits | Source |
|--------|-------------|--------|
| Deployment frequency and lead time (the throughput pair) | Small, frequent change reduces risk | CI/CD |
| Change failure rate and time to restore (the stability pair) | Speed must not cost customers | CI/CD and incident tool |
| Outcome metric tied to the goal (adoption, conversion, task success, retention) | Shipping is not the goal; effect is | Product analytics |
| SLO attainment for the user journey | The user's experience of reliability | Monitoring |
| Share of work by type: new capability, maintenance, unplanned | Shows what the time is spent on | Jira issue types |
| Satisfaction with the team's tooling and focus time | Flow protects delivery | Pulse survey |

Pitfall: velocity or story points as the headline. Use cycle time and outcomes.

### Data teams (pipelines, analytics, ML platforms)

**Customer:** analysts, data scientists, downstream services, the business. **Mission:** trustworthy, timely data and models.

| Metric | Why it fits | Source |
|--------|-------------|--------|
| Data freshness: share of tables or datasets meeting their freshness SLO | Late data is broken data to consumers | Pipeline scheduler; data catalogue |
| Data quality check pass rate (completeness, validity, duplicates) | Trust is the product | Data quality tool (for example Great Expectations or built-in checks) |
| Pipeline success rate and time to recover a failed run | Reliability of the data path | Orchestrator (Airflow, Step Functions, Dagster) |
| Lead time for a data change (schema or transformation) to production | Delivery speed for the data team | Git plus orchestrator deploy events |
| Consumer satisfaction (survey of data users) | Perception of trust and usability | Survey |
| Cost per unit of data processed (illustrative: per TB or per pipeline run) | Data cost grows quietly | Cost Explorer with tags |

For ML teams, add: model quality against an agreed evaluation set, and the share of models with monitoring in production. See [LLM Application Engineering and Evals](../07-ai-engineering/llm-application-engineering.md).

Pitfall: counting dashboards or tables created. Measure whether consumers trust and use what exists.

### SRE and reliability teams

**Customer:** service teams and, indirectly, end users. **Mission:** reliable services at sustainable load, with learning from failure.

| Metric | Why it fits | Source |
|--------|-------------|--------|
| SLO attainment and error budget remaining, across supported services | The core outcome | Monitoring; see [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) |
| Time to detect and time to restore | How quickly impact is seen and ended | Incident tool |
| Toil share: percent of time on repetitive manual work (illustrative cap: 50 percent) | Engineering time must go to making the system better | Time sampling or survey |
| On-call load: pages per shift, actionable ratio, out-of-hours load | Sustainability | PagerDuty or Opsgenie |
| Follow-through on post-incident actions: share closed by due date | Learning must turn into change | Jira; COE records |
| Share of services with a current ORR and tested runbooks | Preventive readiness | ORR records; see [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md) |

Pitfall: rewarding low incident counts. That punishes honest reporting; use customer-impact minutes and detection quality.

### Mobile teams

**Customer:** end users on devices you do not control, behind app-store release gates. **Mission:** ship stable, fast apps through a slower release channel.

| Metric | Why it fits | Source |
|--------|-------------|--------|
| Crash-free sessions and crash-free users | The mobile equivalent of availability | Crashlytics, Sentry, App Store and Play consoles |
| App start time and key interaction latency (p50 and p90) | Perceived performance on real devices | Real-user monitoring |
| Release cadence: time from code complete to store availability, including review wait | The real lead time for mobile | CI/CD plus store submission timestamps |
| Adoption of the latest version after N days (illustrative, set your own) | Old versions keep old bugs alive | Analytics |
| Rollback or hotfix rate per release (staged rollout halts count) | Mobile cannot roll back instantly; staged rollout is the safety net | Release records |
| Store rating and share of reviews citing quality issues | Customer perception, with caution | Store consoles |

Adapt the DORA definitions: a deployment is a release to the store at 100 percent rollout, and a halted staged rollout counts as a caught failure, not a silent one. Also track feature-flag releases separately, since they ship independently of the store.

Pitfall: comparing deployment frequency with a web team's. Compare release cadence with the team's own history.

### Side-by-side summary

| Metric family | Platform | Product | Data | SRE | Mobile |
|---------------|:--------:|:-------:|:----:|:---:|:------:|
| Delivery pair (throughput) | Yes | Yes | Yes | Yes | Adapted |
| Stability pair | Yes | Yes | Yes | Yes | Adapted |
| SLO attainment | Yes | Yes | Freshness SLO | Yes | Crash-free |
| User or customer outcome | Adoption, satisfaction | Product outcome | Consumer trust | Customer impact | Rating, retention |
| Cost | Platform cost | Cost per transaction | Cost per unit | Cost of reliability | Build and release cost |
| Team health | Yes | Yes | Yes | Yes (on-call heavy) | Yes |

### How team-type sets feed the Team Scorecard

```diagram
stages: Declare team type | Pick 4 to 6 emphasised metrics | Baseline 8 to 12 weeks | Show on scorecard beside core
band: Cross-team views group teams by type, never rank across types
```

The scorecard generator reads the team type from the registry. The registry holds the definitions in [Metric Definitions](metric-definitions.md); a metric specific to one type (for example crash-free sessions) gets its own definition entry before it appears on a scorecard.

### Teams of mixed type

Many teams do two jobs: a product team that also runs a shared library, or a data team that also runs an on-call service. Declare the primary type for the scorecard, add up to two emphasised metrics from the second type, and keep the total at 6. If a team genuinely needs more, split the scorecard by service.

## Trade-offs and decisions

| Decision | Option A | Option B | Default |
|----------|----------|----------|---------|
| Same set for all teams | Simple comparison | Fit to work | Common core plus type emphasis |
| Number of emphasised metrics | Many, for coverage | 4 to 6 | 4 to 6 |
| Type declared by | Leadership | The team, with Engineering Excellence agreement | Team proposes, Excellence agrees |
| New type | Add metrics ad hoc | Add a section here and a registry entry | Add here and in the registry |

## Anti-patterns

> **Anti-pattern:** Forcing mobile or platform teams to hit web-product deployment frequency numbers.

> **Anti-pattern:** Picking six metrics all from one dimension, usually activity.

> **Anti-pattern:** Cross-team league tables, even grouped by type. Group by type to learn from similar teams, not to rank.

> **Anti-pattern:** Platform teams judged only by uptime and not by customer friction and adoption.

> **Anti-pattern:** Data teams measured on pipeline count while data quality and consumer trust are unmeasured.

## Worked example

An SRE team supports 22 services. It starts the half with 11 candidate metrics. Using GQM, the goal is "make on-call sustainable and recoveries fast for the supported services". The team picks five: SLO attainment across supported services, median time to restore, pages per shift with actionable ratio, toil share, and post-incident action follow-through. It keeps the common core (the delivery pair for its own tooling releases and the team health pulse).

Baseline: 17 of 22 services meet SLO, median restore 48 minutes, 12 pages per shift at 41 percent actionable, toil 62 percent, 58 percent of actions closed by due date. After a half: 20 of 22 meet SLO, restore 29 minutes, 7 pages at 68 percent actionable, toil 44 percent, 81 percent follow-through. The team never compares its numbers with the product teams'; it reports its own trend and its customers' satisfaction.

## Review questions a Bar Raiser will ask

- What is your team type, and who is your customer?
- Which 4 to 6 metrics did you choose, and which GQM question does each answer?
- Are at least three SPACE dimensions covered, with one perceptual measure?
- Have you adapted the DORA definitions where your release channel differs (for example app stores), and written down how?
- Is anyone comparing your emphasised metrics with a different type of team?

## Related pages

- [Team Scorecard](team-scorecard.md) and [Metric Definitions](metric-definitions.md).
- [DORA Metrics Explained](dora-metrics-explained.md), [SPACE Framework](space-framework.md), [Developer Experience and DX Core 4](devex-and-core-4.md) and [Goal-Question-Metric](goal-question-metric.md).
- [Engineering Metrics Anti-Patterns](engineering-metrics-anti-patterns.md).
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) and [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md).
