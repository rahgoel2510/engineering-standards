---
title: Developer Experience and DX Core 4
labels: metrics, devex, core-4, explainer
status: draft
owner: TBD
---

Developer experience (DevEx) is what it is actually like to build software in your organisation: how quickly you get feedback, how long you can stay in flow, and how much you must hold in your head. It matters because friction in the daily loop costs more than almost any single technical decision. This page explains the three core dimensions of DevEx research (flow state, feedback loops, cognitive load), the DX Core 4 framework that groups measures into speed, effectiveness, quality and impact, and how to combine survey data with system data. It also shows where each piece lands on our [Team Scorecard](team-scorecard.md).

> **Tenet:** The best source on friction is the person experiencing it. Ask, then confirm with system data, then remove the friction. Never turn a developer experience score into a ranking of teams or people.

## In 60 seconds

- **Why it matters:** A 38-minute pipeline can cost a team a day a week in lost focus. Delivery numbers alone looked fine.
- **What you do:**
    1. Measure developer experience with one survey measure and one system measure.
    2. Ask about feedback loops, cognitive load and flow state.
    3. Run a short survey each quarter, 8 to 12 items.
    4. Agree 1 to 3 actions within 2 weeks, and tell people what changed.
    5. Never use scores to rank teams or people.
- **Start with:** [Team Health and Engagement](team-health-and-engagement.md), which shares the survey rules.

## Why this matters

A team's pipeline takes 38 minutes on average. Nobody has complained loudly. A short survey shows 70 percent of engineers say they "often switch to something else while waiting for CI", and the system data shows a re-run rate of 22 percent from flaky tests. The cost is not 38 minutes; it is the lost context every time someone switches away and the half hour to rebuild it. The delivery metrics looked acceptable. The experience was costing the team a day a week.

DevEx metrics find that kind of friction. They also give platform and tooling teams a way to show the value of removing it, in terms engineers recognise.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each team that owns a developer-facing platform, pipeline or tool measures developer experience with at least one perceptual measure and one system measure, reviewed quarterly | Scorecard developer-experience section; WBR review |
| Must | DevEx survey results are reported at team level and above, below the 5-respondent threshold they are suppressed, and they are not used in individual evaluation or to rank teams | Survey tool configuration; policy |
| Should | Every DevEx finding that is acted on records the friction, the fix, and the before and after measure | Action log; platform team roadmap |

## How it works

### The three dimensions of developer experience

Research on developer experience (notably the 2023 ACM Queue article "DevEx: What Actually Drives Productivity" by Noda, Storey, Forsgren and Greiler) identifies three core dimensions that developers themselves name when they describe good and bad days.

| Dimension | Plain language | Good looks like | Friction looks like |
|-----------|---------------|-----------------|---------------------|
| Feedback loops | How fast you learn whether your change works | Local tests in seconds, CI in minutes, review within hours, quick answers to questions | Slow builds, flaky tests, slow review, waiting for approvals |
| Cognitive load | How much you must understand and juggle to do the task | Clear code, good docs, one obvious way to deploy, simple tooling | Tangled services, missing docs, many tools for one job, unclear ownership |
| Flow state | Whether you can get into and stay in focused work | Long uninterrupted blocks, autonomy, meaningful tasks | Constant interruptions, meetings in the middle of the day, unplanned work |

Each dimension has a perception side (how it feels) and a workflow side (what the system records). The research recommends capturing both.

```diagram
title: DevEx: three dimensions, two ways to see each
stages: Feedback loops | Cognitive load | Flow state
band: Perceptions: surveys and interviews
band: Workflows: pipeline, review and incident data
```

### Examples of each type of measure

| Dimension | Perceptual measure (survey) | Workflow measure (system) |
|-----------|----------------------------|---------------------------|
| Feedback loops | Satisfaction with build and test speed; "I get timely code review" | CI duration p50 and p90; flaky-test re-run rate; time to first review |
| Cognitive load | "It is easy to understand how a service works"; "Documentation helps me do my job" | Time to first merged change for a new joiner; number of tools or steps in the release path; docs freshness |
| Flow state | "I have enough uninterrupted time"; "My work is meaningful" | Focus-time blocks from calendar aggregates; interruptions or pages per week; unplanned work share |

### The DX Core 4

The DX Core 4 is a framework from the developer-intelligence company DX that combines DORA, SPACE and DevEx into a single small set so that organisations do not have to choose among them. It groups measures into four balanced dimensions, each with a key metric and supporting ones. Verify the exact metrics against the current published description before you quote them, because the framework is new and the details may evolve.

| Dimension | What it asks | Typical key metric | Example secondary metrics |
|-----------|-------------|---------------------|---------------------------|
| Speed | How fast do we deliver? | Diffs or PRs per engineer (the framework's own choice, at team level) | Lead time, deployment frequency, perceived delivery rate |
| Effectiveness | Do developers have what they need to do good work? | Developer Experience Index (a composite of survey items) | Time to onboard, regretted attrition, ease of delivery |
| Quality | Is what we ship reliable? | Change failure rate | Time to restore, incident rate, security and technical-debt perception |
| Impact | Is the time spent on valuable work? | Share of time on new capabilities versus maintenance | Initiative progress, revenue per engineer (where meaningful), R&D spend ratio |

Our position on Core 4:

- We like the idea that four balanced dimensions, with speed always read beside quality and effectiveness, protect against gaming. This is the same principle as our scorecard pairs.
- We do not adopt output-per-engineer counts (diffs per engineer, revenue per engineer) as a management metric. They are per-person cuts that our team scorecard standard prohibits, and the people-level figures are exactly what Goodhart's law punishes. If a team wants to look at PR throughput, it uses the team total, in context, never ranked.
- We map Core 4 to our scorecard rather than replacing it:

| Core 4 dimension | Scorecard section |
|------------------|-------------------|
| Speed | Delivery: deployment frequency, lead time; Flow: cycle time, review time |
| Effectiveness | Developer experience survey items; onboarding time; Team health |
| Quality | Delivery: change failure rate, time to restore; Reliability and quality |
| Impact | Flow: share of work by type (feature, maintenance, unplanned); outcome measures from product |

### Surveys versus system data

You need both. Neither is enough.

| | Surveys | System data |
|---|---------|-------------|
| Strong at | Friction, trust, focus, cognitive load, "why" | Precise timing, volume, trends, no survey fatigue |
| Weak at | Precision on durations; recall bias; response fatigue | Cannot see meaning, context or how it feels; easy to game |
| Frequency | Quarterly, sometimes a short monthly pulse | Continuous |
| Risk | Survey with no follow-up destroys trust | Surveillance feel if it reaches individual level |
| Cost | Low per question | Needs pipeline and data engineering |

Use them together like this: survey to find where it hurts, system data to size it, a fix, and then both to prove the fix worked. Example: survey says "builds are too slow" for 65 percent of respondents, the CI data says the p90 is 41 minutes with a 22 percent re-run rate, the team fixes the top 10 flaky tests and parallelises, and both numbers improve next quarter.

### Collecting DevEx data from real systems

| Signal | Where it comes from |
|--------|---------------------|
| CI duration, queue time, flakiness | GitHub Actions run history; Azure Pipelines run and test history; test-result analytics from your test framework |
| Review responsiveness | GitHub and Azure DevOps PR event timestamps (opened, first review, merged) |
| Time to first merged change (onboarding) | HR start date joined to first merged PR, aggregated by cohort, never by person |
| Time waiting on approvals | Work item or change-request state history in Jira or ServiceNow |
| Unplanned work share | Jira issue type or label (feature, maintenance, unplanned) |
| Interruptions | Pages per shift from PagerDuty; survey items for interruptions |
| Focus time | Aggregated calendar data only if your privacy review approves; otherwise survey |

### Running a DevEx survey

1. Keep it short: 8 to 12 items, mixing the three dimensions, plus one open question ("What one thing would most improve your week?").
2. Use a 5-point agreement scale and report percent favourable per item.
3. Run it quarterly; align it with the pulse in [Team Health and Engagement](team-health-and-engagement.md) so people answer one survey, not two.
4. Share results with the team first, agree 1 to 3 actions within 2 weeks, and tell people what you changed.
5. Compare each team with its own trend. Do not publish a league table of teams.

### Reading the signal with the scorecard

```diagram
stages: Survey finds friction | System data sizes it | Platform or team fixes it | Both measures re-checked
band: Reported on the Team Scorecard under Developer experience, beside delivery metrics
```

## Trade-offs and decisions

| Decision | Option A | Option B | Default |
|----------|----------|----------|---------|
| Adopt Core 4 wholesale | Use as published | Map into our scorecard | Map into our scorecard, minus per-person outputs |
| Survey cadence | Quarterly | Monthly | Quarterly, with a short pulse after major tooling changes |
| Composite index | One DevEx score | A few separate items | Separate items; a composite is allowed for trend only and never as a target |
| Who owns the fix | Each team | A platform team | The platform team for shared tooling, the team for its own repo |

## Anti-patterns

> **Anti-pattern:** Treating a DevEx index as a target. People inflate answers when the score affects their team's standing. Use it to find friction.

> **Anti-pattern:** Running a survey and doing nothing. The second survey will get a lower response rate and less honest answers.

> **Anti-pattern:** Measuring developer experience with only system data, such as build time, and never asking. A fast pipeline can still be a miserable one to use.

> **Anti-pattern:** Reading Core 4 as a licence for per-engineer output counts. Speed per person is not a team health measure.

> **Anti-pattern:** Collecting calendar or chat data at individual level to measure focus. Aggregate or ask.

## Worked example

A platform team owns the shared CI pipeline used by 14 product teams. Their quarterly survey shows "build and test speed" at 41 percent favourable and "I trust test results" at 48 percent. System data shows CI p50 of 14 minutes, p90 of 37 minutes, 19 percent of runs re-run after a flaky failure, and median time to first review of 9 hours.

The team picks one finding: flaky tests. They publish the top 20 flaky tests by owning team, add a quarantine lane so flaky tests stop blocking merges, and cache dependencies. The Core 4 mapping puts this under Effectiveness (trust and speed) with a Quality check (change failure rate must not rise because tests were quarantined). Next quarter: re-run rate 6 percent, p90 17 minutes, "I trust test results" 71 percent favourable, change failure rate unchanged. The fix is recorded with before and after figures, and the platform team uses it to justify its next investment.

## Review questions a Bar Raiser will ask

- Which of the three DevEx dimensions does this measure, and is there both a perception and a workflow measure?
- What did the last survey tell you, and what did you change because of it?
- How do you prevent the DevEx score from being used to rank teams or people?
- Does any Core 4 metric you use reduce to a per-person output count?
- If you removed this friction, what would you expect to see in the delivery and quality measures?

## Related pages

- [DORA Metrics Explained](dora-metrics-explained.md) and [SPACE Framework](space-framework.md), which Core 4 draws on.
- [Goal-Question-Metric](goal-question-metric.md) for turning a friction into a measurable goal.
- [Team Health and Engagement](team-health-and-engagement.md) for the shared survey rules.
- [Team Scorecard](team-scorecard.md) and [Metric Definitions](metric-definitions.md).
- [Engineering Metrics Anti-Patterns](engineering-metrics-anti-patterns.md).
