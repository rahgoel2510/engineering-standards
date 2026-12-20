---
title: Engineering Metrics Anti-Patterns
labels: metrics, anti-patterns, goodhart, explainer
status: draft
owner: TBD
---

Metrics change behaviour. Used well, they help a team find friction. Used badly, they teach people to protect themselves, hide problems and optimise the number instead of the work. This page explains the main ways engineering metrics go wrong (Goodhart's law, individual versus team measures, gaming, vanity metrics, stack ranking), gives a catalogue of anti-patterns with a better alternative for each, and states plainly what we will never measure. It is the counterweight to the rest of the metrics pages and it backs the rules in the [Team Scorecard](team-scorecard.md).

> **Tenet:** We measure systems and outcomes to improve them. We never measure people to rank them. If a metric could be used against an individual, assume it will be.

## In 60 seconds

- **Why it matters:** A leaderboard of pull requests per engineer rewards volume. Mentors who unblock others sink to the bottom, and delivery does not improve.
- **What you do:**
    1. Measure teams and systems, never individuals.
    2. Pair every metric with one that exposes gaming.
    3. Use trends from a baseline instead of fixed targets.
    4. Never collect per-person counts, activity tracking or leaderboards.
    5. Ask how a new metric could be gamed before you ship it.
- **Start with:** [Goal-Question-Metric](goal-question-metric.md), to pick metrics that drive a real decision.

## Why this matters

A manager, with good intentions, publishes a weekly leaderboard of PRs merged per engineer "to celebrate contributors". Within a month PRs are smaller and more numerous, reviews are rubber-stamped to keep the numbers moving, an engineer who spent the week unblocking three teammates appears at the bottom, and the quietest, most senior mentors stop mentoring. Output counts went up. Delivery did not.

Nothing in that story required bad intent. The metric simply rewarded one visible behaviour and ignored everything else. The patterns below are the ones to recognise early.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | The measures listed under "What we will never measure" below are not collected, computed, displayed or requested by any team, manager or tool | Data access policy; dataset schema review; Bar Raiser review |
| Must | Any new metric proposal states how it could be gamed and names the pair metric that exposes gaming | Metric registry entry; proposal review |
| Must | Metrics are not used as individual goals, individual performance ratings, bonuses or ranking inputs, and teams are not stack-ranked against each other on scorecard values | Performance-process policy; compensation guidelines review |
| Should | Teams review each metric they use at least every 6 months for gaming, drift and usefulness, and retire those that no longer change a decision | Metric registry review date; WBR record |

## How it works

### Goodhart's law

Goodhart's law is usually quoted as: when a measure becomes a target, it ceases to be a good measure. The original observation (by the economist Charles Goodhart, about monetary policy) is more precise, and the popular form is attributed to the anthropologist Marilyn Strathern. The point for engineers is practical: a metric is a proxy for something you care about. The moment people are rewarded or punished for the proxy, they find the cheapest way to move it, and the link between proxy and goal breaks.

| Target set on | The cheap way to hit it | What you actually wanted |
|---------------|------------------------|--------------------------|
| Code coverage at 90 percent | Tests with no assertions | Confidence that behaviour is right |
| Tickets closed per sprint | Split tickets, close trivial ones | Customer problems solved |
| Deployment frequency per day | Empty or config-only deploys | Small, safe, valuable changes |
| Zero Sev-1 incidents | Downgrade severity, avoid declaring | Reliable service |
| Mean time to restore under 30 minutes | Close the ticket early | Customers recovered fast |
| Lines of code | Verbose code, copy and paste | Maintainable solutions |

Defences, in order of strength:

1. **Measure outcomes with pairs.** Speed beside quality, output beside outcome.
2. **Use trends and baselines**, not fixed targets, as the first tool.
3. **Keep the metric for learning**, not for reward.
4. **Look for the gaming**: sudden step changes, suspiciously round values, a metric that improves while its pair worsens.
5. **Review and retire** metrics on a schedule.

```diagram
title: How a good metric turns bad
stages: Metric tracks a goal | Metric becomes a target | People optimise the proxy | Proxy and goal drift apart
band: Defence: pair it, trend it, review it, keep it for learning
```

### Individual versus team metrics

Software delivery is a team activity. A change reaches production because someone wrote it, someone reviewed it, someone built the pipeline, someone wrote the tests two years ago, and someone is on call. Attributing the outcome to one person is both inaccurate and harmful.

| Level | Is it fair to measure? | Why |
|-------|------------------------|-----|
| System (pipeline, platform, process) | Yes | The thing you can fix |
| Team | Yes, with pairs and trends | People are responsible together for outcomes |
| Individual output counts (commits, PRs, lines, tickets, reviews) | No | Reward visible activity, penalise invisible work such as mentoring, design, unblocking and incident response |
| Individual self-reported feedback for the person's own use | Yes | It belongs to them |

This is the rule behind the team scorecard standard: per-person cuts of scorecard metrics are prohibited. The [SPACE Framework](space-framework.md) makes the same point from research.

### Gaming, and how to spot it

Gaming is usually not dishonesty. It is people responding rationally to what is rewarded. Treat it as feedback about the metric. Signals:

| Signal | What it often means |
|--------|---------------------|
| One metric improves sharply, its pair does not | Optimising the metric, not the goal |
| Values cluster just inside the target | Target is shaping behaviour |
| Work is split or merged to change counts | Counting unit is wrong |
| Incidents are renamed, downgraded or never declared | Fear of the number |
| Data quality falls (missing fields, late updates) | People stop caring about accuracy |
| Teams stop sharing problems in review | Metrics have become a threat |

Response: do not hunt for the culprit. Ask what the metric incentivised, fix the metric or remove the pressure, and say so openly.

### Vanity metrics

A vanity metric looks good, goes up easily, and does not tell you what to do next.

| Vanity metric | Why it misleads | Better |
|---------------|-----------------|--------|
| Total commits or PRs | Rewards volume | Lead time and rework rate |
| Lines of code | More is not better | Change failure rate; maintainability trend |
| Number of deployments, uncontextualised | Includes trivial or failed changes | Deployment frequency per service, with change failure rate |
| Test count | Says nothing about meaningful behaviour | Escaped defect rate; mutation or contract coverage where used |
| Velocity or story points as a cross-team comparison | Points are not comparable | Cycle time and throughput for the team's own trend |
| Hours worked or "online time" | Rewards presence | Outcomes and sustainable load |
| Number of dashboards | Output of a metrics programme | Decisions changed because of a metric |
| Total incidents, with no severity or customer-impact context | Penalises honest reporting | Customer-impact minutes against SLO and error budget |

### Stack ranking and rating by metrics

Forcing a ranking of engineers, or ranking teams from best to worst on scorecard values, is the most damaging use of metrics:

- It turns collaboration into competition: why help a teammate if your rank is relative?
- It punishes teams with harder problems (legacy systems, regulated domains, on-call heavy services).
- It encourages gaming, because the reward is relative.
- It makes honest reporting, especially of incidents and failed changes, a personal risk.

We do not stack-rank people or teams on these metrics. Calibration of individuals is a separate HR process based on impact, behaviours and judgement, not on scorecard figures. Teams compare themselves with their own trend, and leadership uses the scorecard to decide where to help.

### What we will never measure

These are not collected, computed, stored or displayed:

| Never | Why |
|-------|-----|
| Per-person commit counts, lines of code, PR counts, ticket counts, review counts or story points | Activity is not impact, and it is trivially gamed |
| Per-person deployment frequency, change failure rate, lead time or time to restore | These are team and system properties |
| Keystrokes, mouse activity, screen time, "active time", idle time or screenshots | Surveillance, not measurement; it destroys trust and tells you nothing about outcomes |
| Hours worked, badge or login times, chat response times | Rewards presence over results, and encourages overwork |
| Individual rankings, leaderboards or "top contributor" lists drawn from system data | Stack ranking in disguise |
| Individual survey responses or de-anonymised answers | Breaks the anonymity promise in [Team Health and Engagement](team-health-and-engagement.md) |
| AI tool usage or accepted-suggestion counts per person as a performance input | Rewards usage, not value; see [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md) for the allowed team-level view |
| Number of incidents caused by a named person | Blame instead of learning; reviews are blameless |

Aggregates at team level, or below five people where data could identify someone, are suppressed.

### Catalogue of anti-patterns

| Anti-pattern | Symptom | Better practice |
|--------------|---------|-----------------|
| Target without baseline | Arbitrary number, argued about | Baseline for 8 to 12 weeks, then a trend goal |
| Single metric | One number tells the story | Pairs; at least three dimensions (SPACE) |
| Mean instead of median | One outlier moves the story | Median and p90 |
| Metric with no decision | Nobody can say what changed | GQM decision rule |
| Hand-collected numbers | Late, inconsistent, argued | Computed from systems of record |
| Comparing unlike teams | Platform versus consumer app | Compare to own history; see [Choosing Metrics by Team Type](choosing-metrics-by-team-type.md) |
| Hiding unknowns | Missing data shown as green | Unknown counts as Amber |
| Surveys without action | Falling response rate | Share results, agree actions in 2 weeks |
| Metrics in performance reviews | Gaming and fear | Keep for learning; use impact and behaviours |
| Never retiring metrics | Dashboard sprawl | Review dates and retirement |

### A quick test for any proposed metric

1. Would a rise in it, by itself, make anyone's day better, and whose?
2. How could it be gamed, and what would show the gaming?
3. Is it at team or system level?
4. Which decision will it change? (See [Goal-Question-Metric](goal-question-metric.md).)
5. What is its pair?
6. Who might use it against someone, and what stops them?

If you cannot answer 2, 3 and 6, do not ship the metric.

## Trade-offs and decisions

| Decision | Option A | Option B | Default |
|----------|----------|----------|---------|
| Public leaderboard for motivation | Show it | Do not show it | Do not show it; share team trends |
| Targets | Fixed targets | Trend goals from baseline | Trend goals; targets only for hard limits such as SLOs and security SLAs |
| Hard limits (for example the SLO, vulnerability SLA) | Treat as metrics to optimise | Treat as constraints | Constraints; they are safety, not productivity |
| Detecting gaming | Audit individuals | Examine metric design | Examine metric design |

## Worked example

A director asks for a monthly list of "engineers with the lowest commit counts" to identify underperformers. The Engineering Manager declines the request and offers an alternative using the same underlying question: "Are there people who are struggling or blocked?"

The alternative: look at team flow (are items waiting for review, for approval, for an answer?), team health survey items on workload and support, and one-to-ones. Within a month the team finds a single reviewer is the bottleneck for three services, review times are 3 days at the median, and two engineers who looked "low" on commits are the ones doing the reviews. The fix is a review rota and a rule for first response within 4 hours. The leaderboard would have penalised the people doing the most valuable work.

## Review questions a Bar Raiser will ask

- Does any dashboard, report or query break down a scorecard metric by person?
- How could this metric be gamed, and what would you see if it were?
- What is the pair metric, and is it shown beside it?
- Is this being used for rewards, ratings or ranking, even informally?
- When was this metric last reviewed, and what decision did it change?

## Related pages

- [Team Scorecard](team-scorecard.md) and [Metric Definitions](metric-definitions.md) for the rules this page backs.
- [DORA Metrics Explained](dora-metrics-explained.md), [SPACE Framework](space-framework.md) and [Developer Experience and DX Core 4](devex-and-core-4.md).
- [Goal-Question-Metric](goal-question-metric.md) for choosing a metric with a decision.
- [Team Health and Engagement](team-health-and-engagement.md) for anonymity rules.
- [Standards Adoption Tracking](standards-adoption-tracking.md).
