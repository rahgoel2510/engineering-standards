---
title: SPACE Framework
labels: metrics, space, productivity, explainer
status: draft
owner: TBD
---

Developer productivity cannot be captured by one number. The SPACE framework, published by researchers from GitHub, Microsoft and the University of Victoria in 2021, gives a vocabulary for why, and a checklist for choosing a balanced set of measures. SPACE stands for Satisfaction and well-being, Performance, Activity, Communication and collaboration, and Efficiency and flow. This page explains each dimension, the three levels at which you can measure, example metrics, how to collect them, and why one dimension alone always misleads. It also shows how SPACE shapes what is on our [Team Scorecard](team-scorecard.md).

> **Tenet:** Productivity is a multi-dimensional property of a team and its system. Pick measures from at least three dimensions, include one perceptual measure, and never use any of them to rank an individual.

## In 60 seconds

- **Why it matters:** Counting pull requests said an AI tool worked. Review queues doubled and engineers felt on a treadmill.
- **What you do:**
    1. Cite measures from at least three of the five SPACE dimensions.
    2. Include one perceptual measure, such as a survey item.
    3. Never use activity counts alone, and never per person.
    4. Measure at team or system level.
    5. Read the measures together as a set.
- **Start with:** [Goal-Question-Metric](goal-question-metric.md), to choose the question before the measures.

## Why this matters

A director wants to know whether the new AI coding assistant is working. The easy answer is a count: pull requests merged per engineer is up 20 percent. But review queues have doubled, the defect escape rate has crept up, and two engineers say in a survey that they feel they are on a treadmill. Activity went up. Performance, satisfaction and flow went down. Looking at activity alone, the rollout looked like a clear win.

SPACE exists to stop that mistake. It says: a claim about productivity needs evidence from several dimensions, and at least one of them should come from asking people, not from counting events.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Any claim about team productivity or about the effect of a tool or process change cites measures from at least three SPACE dimensions, including one perceptual measure | Proposal and WBR review; Bar Raiser check |
| Must | Activity measures (counts of commits, PRs, tickets, messages) are never used alone and never at individual level | Scorecard template; data access policy |

## How it works

### The five dimensions

| Dimension | What it asks | Example metrics | Typical source |
|-----------|-------------|-----------------|----------------|
| Satisfaction and well-being | How fulfilled, healthy and supported are people? Do they feel the tools and work are good? | Developer satisfaction score, burnout risk, would-recommend-the-team, tool satisfaction | Surveys; see [Team Health and Engagement](team-health-and-engagement.md) |
| Performance | Did the work achieve its outcome? | Change failure rate, SLO attainment, customer-reported defects, feature adoption, reliability | Incident tool, monitoring, product analytics |
| Activity | How much of what work is done? | Deployments, PRs merged, tickets closed, incidents handled, design docs written | Git, CI/CD, Jira |
| Communication and collaboration | How well do people and teams work together and find information? | Review turnaround time, time to first review, onboarding time to first merged change, documentation findability, cross-team dependency wait | Git review data, surveys, dependency boards |
| Efficiency and flow | Can people complete work with little delay and few interruptions? | Lead time, handoff count, time in each workflow state, share of focus time, interruptions per day | CI/CD and Git timestamps, Jira, calendar and survey data |

Two points that surprise people:

- Performance in SPACE means outcomes, not output. Shipping a feature nobody uses is high activity and low performance.
- Several well-known metrics sit in more than one dimension depending on how you use them. Lead time is efficiency and flow. Change failure rate is performance. Review time is communication and also flow.

```diagram
title: SPACE: five dimensions, three levels
stages: Satisfaction and well-being | Performance | Activity | Communication and collaboration | Efficiency and flow
band: Measured at three levels: individual, team or group, system
band: Pick at least three dimensions, one of them perceptual
```

### The three levels

SPACE reminds us to say at what level a measure applies:

| Level | Meaning | Our position |
|-------|---------|--------------|
| Individual | One person's experience or output | Allowed only as the person's own self-reported feedback, for their own use. Never as a managed or ranked figure |
| Team or group | A team, or a group of people working together | The main unit for our scorecard |
| System | The pipeline, platform or process the people work in | The right place to look when a measure is bad. Fix the system before blaming people |

The framework itself warns that individual-level productivity measures are easily gamed and demoralising, and that people work in teams, so measure at the team and system levels. Our team scorecard standard makes that a rule.

### Why you must never use one dimension alone

Every dimension has a failure mode when it stands alone:

| Alone | What goes wrong | Example |
|-------|-----------------|---------|
| Satisfaction | Happy people may still ship the wrong thing, or hide problems | A comfortable team with a slow, brittle pipeline that nobody questions |
| Performance | Outcomes lag and are noisy; you find out too late | A customer-impact trend that looks fine until the quarter ends, while burnout builds |
| Activity | Easy to count, easy to game, blind to value | Splitting PRs into tiny pieces to raise counts |
| Communication | Lots of meetings and messages look like collaboration | A team in constant sync that cannot finish anything |
| Efficiency | Speed with no check on direction or quality | Fast flow to the wrong features, or to broken ones |

Pairs catch the lie in each. A rise in activity with a fall in satisfaction is a warning. A rise in speed with a rise in failures is a warning. The scorecard's "pair" column applies the same idea.

### How to pick a balanced set

1. State the question. For example: "Is our review process slowing us down?" (See [Goal-Question-Metric](goal-question-metric.md).)
2. Choose one measure from at least three dimensions that relate to the question.
3. Make sure one is perceptual (a survey item or interview) and one is from a system of record.
4. Decide the level (team or system) and write it down.
5. Read the measures together, as a set, and agree what a healthy pattern looks like before you collect.

**Example: the review process question.**

| Dimension | Measure | Source |
|-----------|---------|--------|
| Efficiency and flow | Median time from PR opened to merged | GitHub or Azure DevOps API |
| Communication | Median time to first review; share of PRs reviewed by more than one person | Same |
| Performance | Defects escaping to production per release | Incident tool plus release data |
| Satisfaction | Survey item: "Code review helps me ship better software" | Pulse survey |
| Activity (context only) | PRs merged per week | Git |

If PRs merge faster and escaping defects rise, review got shallower, not better. If time to first review is short but the survey says reviews are shallow, the metric is being met and the intent is not.

### Collecting each dimension from real systems

| Dimension | GitHub | Azure DevOps | Jira | Incident tools | Surveys |
|-----------|--------|--------------|------|----------------|---------|
| Satisfaction | Not available | Not available | Not available | On-call load figures | Pulse and engagement survey |
| Performance | Release and deployment events | Release and work item data | Bug counts by severity | Incident count, impact minutes | Customer satisfaction link |
| Activity | Commits, PRs, deployments | Commits, PRs, pipeline runs | Issues closed | Incidents handled | Not needed |
| Communication | Review events: requested, first review, approvals | Review and comment timestamps | Comment and blocker links | Handover notes | Collaboration items |
| Efficiency and flow | PR cycle timestamps | Pipeline durations, work item state changes | Status transition history | Time to acknowledge and restore | Focus-time and interruption items |

Collect system data automatically and aggregate to the team. Collect survey data with the anonymity rules in [Team Health and Engagement](team-health-and-engagement.md): no group below 5 respondents, and no use in individual evaluation.

### Perceptual measures are data

Engineers sometimes dismiss surveys as soft. SPACE argues the opposite for several dimensions: people know things about friction, focus and trust that no log records. A survey item is cheap, sensitive and catches problems early. Treat it as a first-class measure, with the same discipline as a system metric: a defined question, a scale, a response rate and a trend.

Good survey practice in brief: use a consistent 5-point scale, report percent favourable, track change over time, keep it short, and act visibly on the answers.

### How SPACE feeds the Team Scorecard

| Scorecard section | SPACE dimension it serves |
|-------------------|---------------------------|
| Delivery (DORA keys) | Performance, and Efficiency and flow |
| Flow (cycle time, WIP, review time) | Efficiency and flow, Communication |
| Reliability and quality | Performance |
| Load (on-call, interrupts) | Satisfaction and well-being, Efficiency and flow |
| Team health | Satisfaction and well-being |
| Activity counts | Shown only as context beside outcome measures |

When a team proposes a new scorecard metric, the reviewer asks which dimension it adds. If the new metric is a third activity count and the scorecard has no communication or satisfaction signal, the answer is to add a different kind of measure, not another count.

```diagram
band: A question or goal from the team
stages: Choose measures across dimensions | Collect from systems and surveys | Read as a set | Decide and act | Re-check in 8 to 12 weeks
band: Scorecard shows the set, each speed measure beside its pair
```

## Trade-offs and decisions

| Decision | Option A | Option B | Default |
|----------|----------|----------|---------|
| Number of measures | One per dimension (five) | Three to five total, spanning dimensions | Three to five, spanning at least three dimensions |
| Perceptual versus system data | Surveys only | System data only | Both, with at least one of each |
| Level | Individual | Team and system | Team and system |
| Survey frequency | Monthly | Quarterly | Quarterly pulse, plus a short check at major changes |

Measuring all five dimensions for every question is a trap in the other direction: too many measures dilute attention. SPACE is a checklist for what you might be missing, not a mandate to track everything.

## Anti-patterns

> **Anti-pattern:** Picking only activity measures because they are easy to collect. The framework names this as the central error.

> **Anti-pattern:** Treating SPACE as a scoring model with a single combined productivity index. The dimensions are not meant to be summed.

> **Anti-pattern:** Individual dashboards of commits, PRs and reviews. Even when shown "for self-improvement", they become ranking tools the moment a manager can see them.

> **Anti-pattern:** A survey with no follow-up. The perceptual signal is valuable only when people see action. See [Team Health and Engagement](team-health-and-engagement.md).

> **Anti-pattern:** Reading a single dimension's improvement as a productivity win without checking the others.

## Worked example

A platform team introduces an AI code assistant to a pilot group of 20 engineers. The pilot proposal names its measures across SPACE before starting:

- Satisfaction: tool satisfaction and "I have enough time for deep work" survey items, before and after.
- Performance: change failure rate and escaped defects for the pilot services versus similar services.
- Activity (context): PRs merged per week, shown beside, not above.
- Communication: median time to first review (a flood of AI-generated PRs can swamp reviewers).
- Efficiency and flow: median PR open-to-merge time and lead time.

After 10 weeks: PRs merged up 18 percent, time to first review up from 5 to 11 hours, change failure rate flat, satisfaction up 12 points on tool items but flat on deep work. The reading: activity and flow are mixed, reviewers are the new bottleneck, and quality held. The decision is to keep the pilot and add a review-capacity action, not to declare an 18 percent productivity gain. Without the communication measure the pilot would have looked like a clean win.

## Review questions a Bar Raiser will ask

- Which SPACE dimensions do your measures cover, and which are missing on purpose?
- Is at least one measure perceptual, and at least one from a system of record?
- At what level is each measure, and can any be traced to one person?
- What pattern across the measures would tell you the change is not working?
- If activity rose, what do the other dimensions say?

## Related pages

- [DORA Metrics Explained](dora-metrics-explained.md) for the delivery-focused set that sits inside Performance and Efficiency.
- [Developer Experience and DX Core 4](devex-and-core-4.md) for a related, more prescriptive approach.
- [Goal-Question-Metric](goal-question-metric.md) for choosing the question before the measures.
- [Engineering Metrics Anti-Patterns](engineering-metrics-anti-patterns.md) for what we will never measure.
- [Team Scorecard](team-scorecard.md), [Metric Definitions](metric-definitions.md) and [Team Health and Engagement](team-health-and-engagement.md).
