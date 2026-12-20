---
title: DORA Metrics Explained
labels: metrics, dora, delivery, explainer
status: draft
owner: TBD
---

DORA is the research programme behind the "four keys" that most engineering organisations now use to talk about delivery performance. People quote the four numbers all the time and define them differently. This page explains what each key means in plain language, how to compute it precisely from GitHub, Azure DevOps, Jira and incident tools, what to count as a deployment or a failure, and where the numbers go on our [Team Scorecard](team-scorecard.md). The exact formulas we compute live in [Metric Definitions](metric-definitions.md); this page is the explainer behind them.

> **Tenet:** DORA metrics describe how well a delivery system works. They are a mirror for the team, not a league table for the organisation. Read speed and stability together or not at all.

## In 60 seconds

- **Why it matters:** Two teams count deployments differently. One looks seven times better, and nobody learns anything true.
- **What you do:**
    1. Count only successful production deployments, per service.
    2. Measure lead time from first commit to production; report median and the 90th percentile.
    3. Link every incident to the change that caused it.
    4. Show the four keys as two pairs: speed beside stability.
    5. Compare a team with its own trend, never with another team.
- **Start with:** [Metric Definitions](metric-definitions.md), for the exact formulas behind each key.

## Why this matters

A manager asks two teams for their "deployment frequency". Team A answers 40 a week because it counts every pipeline run, including re-runs and deploys to test environments. Team B answers 6 a week because it counts only production releases of its one service. The manager concludes that Team A is seven times better. It is not. Team A has no real definition and Team B has a good one.

DORA metrics are only useful when everyone counts the same way. They are also easy to misuse: once a single number becomes a target, people optimise the number instead of the system. This page gives you the shared definitions, the data sources and the guardrails so the numbers stay honest.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Teams compute deployment frequency, lead time for changes, change failure rate and time to restore using the definitions on this page and in [Metric Definitions](metric-definitions.md), from systems of record | Scorecard generator; metric registry |
| Must | The four keys are always shown as two pairs: throughput (deployment frequency with lead time) beside stability (change failure rate with time to restore). No key is reported or targeted alone | Scorecard template; WBR review |
| Must | Every production deployment carries a service name, a commit SHA and a change identifier so a failure can be traced back to the change that caused it | Deploy pipeline template; deployment event schema check |
| Should | Performance bands are used only as a conversation starter and are checked against the current DORA report before they appear in any slide or target | WBR review; doc review |

## How it works

### Where the four keys came from

DORA stands for DevOps Research and Assessment. Over several years of annual surveys of thousands of engineers, the research team looked for measures of software delivery that predict good organisational outcomes (profitability, customer satisfaction, healthy teams) and found that a small set of measures hold together. The model groups them into two ideas:

| Idea | Question it answers | Measures |
|------|--------------------|----------|
| Throughput | How fast and how often does a change reach users? | Deployment frequency, lead time for changes |
| Stability | When we change things, how often does it hurt, and how fast do we recover? | Change failure rate, time to restore service |

The key finding, repeated across reports, is that throughput and stability are not a trade-off. Teams that ship small changes often tend to also break less and recover faster, because small changes are easy to test, review, roll back and diagnose. This is the reason we never show one half without the other.

```diagram
title: The four keys as two pairs
band: Software delivery performance
cols: Throughput | Stability
cols: Deployment frequency | Lead time for changes | Change failure rate | Time to restore service
band: Reliability and rework are read alongside, from SLOs and unplanned-fix labels
```

### The four keys, one at a time

#### 1. Deployment frequency

**Plain language:** how often you successfully release changes to production.

**Formula:** count of successful production deployments of a service, divided by the number of weeks in the period.

**Example:** a service had 31 successful production deployments in the last 8 weeks. Frequency is 31 / 8 = 3.9 per week.

**What counts as a deployment.** Be strict, and write your rule down:

- Count a change to a production environment that alters the code or the configuration of a service.
- Count rollbacks and roll-forward fixes. They are deployments and they carry risk.
- Do not count re-runs of a pipeline that deployed the same artifact, deployments to test or staging, or a deployment that failed before reaching production.
- Count per service, not per repository or per team. A monorepo that deploys 12 services on one merge is 12 deployments of 12 services. Report the team figure as the median or sum across its services and say which.
- A feature flag change is a release, not a deployment. If you use flags, track deployments here and flag-enabled releases as a second figure.

**How to collect it:**

| System | Source of truth |
|--------|-----------------|
| GitHub Actions | The `deployment` and `deployment_status` events (environment `production`, state `success`), or the Deployments API |
| Azure DevOps | Release or pipeline stage runs for the production environment, from the Environments deployment history or the Release API |
| Argo CD, Flux or other GitOps | Sync events that moved the production application to a new revision |
| Anything else | Emit one deployment event per production release into one table, and stop scraping pipelines |

**Pitfalls:** counting build runs rather than deployments; counting pipeline retries; splitting one release into many tiny no-op deploys to look busy; ignoring services that deploy rarely because they are stable. A low number for a stable internal tool is not a defect. Compare a service with its own history.

#### 2. Lead time for changes

**Plain language:** how long a finished change takes to get from the developer to production.

**Formula:** for each change that reached production, deployment time minus the start time. Report the median and the 90th percentile over the period.

**Pick the start point and keep it.** DORA describes lead time as the time from code committed to code running in production. Teams pick one of these, and only one:

| Start point | Meaning | Use when |
|-------------|---------|----------|
| First commit on the branch | Code-writing time is included | Default for our scorecard |
| PR opened | Review and delivery only | You want to isolate review and pipeline delay |
| PR merged | Pipeline and release delay only | You want to isolate the delivery pipeline |

The default on our scorecard is first commit to production, matching [Metric Definitions](metric-definitions.md). Ticket creation to production is a different measure (usually called cycle time or lead time for a work item) and must not be labelled as a DORA metric. See the glossary in the [section index](_index.md).

**Example:** five changes reach production with these durations: 3 hours, 5 hours, 8 hours, 26 hours, 90 hours. The median is 8 hours and the mean is 26.4 hours. Report 8 hours, and look at the 90 hour change. The median says what is typical, and the tail says where the process is stuck.

**How to collect it:**

- GitHub: take the PR's first commit timestamp, then join the merge commit SHA to the production deployment event for the same SHA.
- Azure DevOps: use the pull request first commit time and join to the release or pipeline run that deployed the merge commit.
- Jira: do not use ticket timestamps for DORA lead time. Use Jira only when you want to measure a different thing, such as the idea-to-production time, and name it differently.
- Squash merges discard the original commit times. Read the first commit from the PR's commit list, not from the squashed commit.

**Pitfalls:** long-lived branches (the wait is real, so leave it in and fix the branching), bot and dependency commits that never reach production, changes that wait for a release train (include the wait), and averaging instead of using the median.

#### 3. Change failure rate

**Plain language:** the share of deployments that cause a problem needing a fix.

**Formula:** deployments that led to a failure, divided by total deployments, for the same service and period.

**Example:** 40 production deployments in a month; 3 were rolled back and 1 triggered an incident with a hotfix. Failures = 4. Rate = 4 / 40 = 10 percent.

**What counts as a failure.** DORA defines it as a change to production that results in degraded service and needs remediation, such as a hotfix, a rollback, a fix-forward or a patch. Our working rule:

- A deployment is a failure if it was followed within a defined window (illustrative, set your own: 7 days) by a rollback, a hotfix deployment linked to it, or an incident whose cause is linked to that change.
- A deployment that was rolled back automatically by a canary before customers noticed counts as a caught failure. Record it, but show it separately: it shows the safety net working, and teams should not fear it.
- Do not count a change that merely failed its pipeline before production.
- A problem found in production after a change but caused by a dependency, a cloud outage or traffic spike is not a change failure. Mark it so in the incident record.

**How to collect it:** this one needs a link between two systems. Put a change identifier (commit SHA or release tag) in the incident record. In PagerDuty, Opsgenie, ServiceNow or Jira Service Management, add a required "causing change" field at incident close. Join incidents to deployments on that field. Add a `rollback` or `hotfix` label in the pipeline so reversions are detected without a human remembering.

**Pitfalls:** with no link between incidents and deployments the metric silently reads zero, and a zero from missing data is worse than no metric. Treat a missing link as a data-quality finding in the weekly review. Also beware of the reverse trap: if people fear a high rate, they stop declaring incidents. Never put the rate in an individual's review.

#### 4. Time to restore service

**Plain language:** how long it takes to recover when a change or an event breaks service for users.

**Formula:** for each qualifying incident, the time service was restored minus the time customer impact started. Report the median and the 90th percentile.

**Example:** four incidents last quarter with impact durations 12, 25, 40 and 300 minutes. Median 32.5 minutes; the 300 minute incident is the one to study.

**Rules:**

- Start the clock at impact start (the first alarm or the first customer report, whichever is earlier), not at the page and not when someone opened the ticket.
- Stop the clock when customer impact ended, not when the ticket was closed or the post-incident review was held.
- Count only incidents that affected users, per the severity rubric in [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md).
- Keep incidents that were caused by a change separate from those caused by infrastructure events, but report both.

**How to collect it:** PagerDuty, Opsgenie and ServiceNow all store incident timestamps. Use "impact start" and "resolved" fields that humans confirm during the incident. If your tool only has "triggered" and "resolved", document that bias. Pull the data through the tool's API into the same dataset as deployments.

**Pitfalls:** closing tickets early to look fast; counting the page time as the start; one huge outlier dragging the mean (use the median and show the tail); very small samples (with only 2 incidents a quarter, a median means nothing, so list them).

### What DORA now says beyond the original four

DORA's thinking has evolved. Earlier reports added a fifth measure of operational performance, reliability, meaning whether a service meets the expectations users have of it (availability, latency, and similar). More recent reports have also emphasised that the stability half should include rework, the share of work that is unplanned fixing after a release, and have relabelled recovery time as the time to recover from a failed deployment specifically. The precise names and groupings change between report years, so verify the current wording in the latest DORA report before quoting it.

How we handle this:

| Extension | What it is | Where we measure it |
|-----------|-----------|---------------------|
| Reliability | Does the service meet its SLOs? | SLI and SLO attainment and error budget, see [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) |
| Rework rate | Unplanned fix deployments divided by total deployments | Defined in [Metric Definitions](metric-definitions.md), from a change label in the pipeline |

Rework is the useful addition. A team can have a low change failure rate because it counts only big incidents while quietly shipping three small follow-up fixes after every release. Rework rate catches that.

### Performance bands

DORA reports have grouped teams into performance levels (historically labelled elite, high, medium and low). The research team has changed how it forms and labels these groups between years, and the cut-off values move with each survey. Treat the bands as follows:

- They are indicative of where an organisation sits against the surveyed population, not a standard you must meet.
- Verify against the current DORA report before you put any band label or threshold in a slide, a target or a performance conversation. We do not copy benchmark numbers into this handbook.
- Your own trend over 8 to 12 weeks tells you more than a band. A team that moves from a weekly to a daily release rhythm with a stable failure rate has improved, whatever band it is in.

If you need illustrative targets for a first conversation, use "illustrative, set your own" values agreed with the team after you have a baseline, as [Team Scorecard](team-scorecard.md) requires.

### How the four keys feed the Team Scorecard

```diagram
stages: Git and PRs | CI/CD deploy events | Incident tool | Change labels
band: Metric registry and nightly job (Metric Definitions)
stages: Four keys plus rework | Paired display | Team Scorecard | Weekly Business Review
caption: Computed by machine | Throughput beside stability | Team sees it first | Actions, owners, dates
```

On the scorecard the delivery section shows the four keys, plus rework, each with its pair. Teams read them as follows:

| Signal | What it suggests | First question |
|--------|-----------------|----------------|
| Frequency up, failure rate up | Speed bought with risk | Are tests and canaries keeping up with the pace? |
| Frequency flat, lead time long | Work waits in a queue | Where does the time go: review, build, approval or release train? |
| Failure rate low, time to restore long | Rare but painful incidents | Is rollback fast and practised? |
| Everything good, SLO missed | Delivery is healthy but the service is not | Are we measuring the right user journey? |

### Collecting it in practice: a minimal pipeline

1. Standardise a deployment event: `service`, `environment`, `commit_sha`, `deployed_at`, `status`, `change_id`, `is_rollback`.
2. Emit it from the deploy job in GitHub Actions or Azure Pipelines, or from your GitOps controller, into one store (for example a table queried by Athena or a warehouse).
3. Join to Git data on `commit_sha` to get first commit time and PR number.
4. Join to the incident tool on `change_id` to get failures and recovery times.
5. Run one scheduled job that produces the scorecard rows. Review the definitions when the job changes, and log the change as [Metric Definitions](metric-definitions.md) requires.

## Trade-offs and decisions

| Decision | Option A | Option B | Our default |
|----------|----------|----------|-------------|
| Lead time start | First commit | PR opened | First commit; record the choice |
| Averages | Mean | Median plus 90th percentile | Median and 90th percentile |
| Failure window | Short (hours) | Long (a week) | Set per service tier and write it down (illustrative: 7 days) |
| Unit of counting | Per team | Per service | Per service, rolled up to the team |
| Data capture | Reconstruct from logs | Emit events at deploy time | Emit events at deploy time |

## Anti-patterns

> **Anti-pattern:** Setting a deployment frequency target ("everyone deploys daily"). A target on one key invites meaningless deploys. Set outcomes and read the keys for diagnosis.

> **Anti-pattern:** Comparing teams on the four keys. A payments ledger and a marketing site have different risk and different release needs. Compare each team with its own history.

> **Anti-pattern:** Reporting change failure rate with no incident link. A zero from missing data hides your real failures.

> **Anti-pattern:** Treating the DORA band as a grade. Bands come from a survey population, and they change between reports.

> **Anti-pattern:** Using individual commit counts or per-person deployment counts as a DORA proxy. DORA measures a delivery system, and per-person cuts are prohibited by our team scorecard standard.

## Worked example

A payments team starts the quarter with these figures from 12 weeks of data: deployment frequency 1.5 a week, median lead time 52 hours, change failure rate 18 percent, median time to restore 95 minutes. The leader's first instinct is "deploy more". The team looks at the pair first: a high failure rate and slow restore suggest more speed would add risk.

The lead time breakdown shows 31 of the 52 hours is waiting for a manual change approval. The failure analysis shows 6 of 8 failures had no canary stage. The team adds an automated canary with auto-rollback, replaces the manual approval with an automated policy check, and keeps the batch sizes small. Twelve weeks later: 4 deployments a week, median lead time 9 hours, failure rate 8 percent, median restore 22 minutes. Nobody set a target on any single number. The scorecard shows throughput and stability moving together, which is what the research predicts.

## Review questions a Bar Raiser will ask

- What exactly counts as a deployment for this service, and is the rule written down?
- Which start time does your lead time use, and does it include the wait for release?
- How does an incident get linked to the change that caused it? What share of incidents have the link?
- Do you show the median and the tail, or only the mean?
- Is any individual's name attached to any of these numbers?
- Where did you get your performance band, and did you check it against the current DORA report?
- What did you change last quarter because of these numbers?

## Related pages

- [Metric Definitions](metric-definitions.md) for the formulas and queries we compute.
- [Team Scorecard](team-scorecard.md) for where the four keys appear.
- [SPACE Framework](space-framework.md) and [Developer Experience and DX Core 4](devex-and-core-4.md) for the people-side view.
- [Engineering Metrics Anti-Patterns](engineering-metrics-anti-patterns.md) for the traps.
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md) and [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md) for the practices behind the numbers.
