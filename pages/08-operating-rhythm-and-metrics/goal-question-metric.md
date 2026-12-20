---
title: Goal-Question-Metric (GQM)
labels: metrics, gqm, method, explainer
status: draft
owner: TBD
---

Most metric programmes start with the data that is easy to get and end up with dashboards nobody uses. Goal-Question-Metric (GQM) starts from the other end: decide what you are trying to achieve, ask the questions that would tell you whether you are achieving it, and only then choose the measures that answer those questions. It was developed by Victor Basili and colleagues in software engineering research in the 1980s and 1990s and is still the most practical way to choose a metric. This page explains the method step by step, with two worked engineering examples, and shows how it connects to the [Team Scorecard](team-scorecard.md).

**A note on terminology.** When people say "the G metric", they are almost always referring to GQM, the Goal-Question-Metric method described on this page. "The G metric" is not a separate, standard metric. If someone uses the phrase, ask them whether they mean GQM. If they mean something else (a goal metric, a gross figure, a Google-specific measure), ask them to define it with the same rigour as any other metric: formula, source, owner. See [Metric Definitions](metric-definitions.md).

> **Tenet:** No metric without a goal and a question. If you cannot say which decision a number will change, do not collect it.

## In 60 seconds

- **Why it matters:** A team tracked coverage because the tool offered it. The number rose, defects did not fall, and nobody knew what it was for.
- **What you do:**
    1. Write the goal in one line: purpose, issue, object, viewpoint, context.
    2. List 3 to 5 questions, including one about quality or risk.
    3. Choose the fewest metrics that answer them, each with a pair.
    4. Take an 8 to 12 week baseline before setting any target.
    5. Write a decision rule and a review date.
- **Start with:** [DORA Metrics Explained](dora-metrics-explained.md), for ready-made delivery metrics to choose from.

## Why this matters

A team adds a "code coverage" dashboard because the tool offers one. Coverage rises to 85 percent, escaped defects do not fall, and nobody can say what decision the number was supposed to drive. Another team is asked to "improve quality" and tracks 14 metrics. Each month the review argues about which of the 14 moved and why.

GQM fixes both. The goal tells you why you are measuring. The questions turn a vague wish into things that can be answered. The metrics are the smallest set of numbers that answer them, and when the goal is met or changes, you retire the metrics.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every new scorecard metric and every metric in a team or improvement proposal names its goal and the question it answers, using the GQM template on this page | Metric registry entry; proposal review |
| Should | Each goal records a decision rule: what we will do if the metric moves one way or the other, and a review date at which the metric is kept, changed or retired | Metric registry; WBR action log |
| Should | Goals are stated in terms of the team's outcomes (customers, reliability, flow, health), not in terms of a measure's own value | Proposal review; Bar Raiser check |

## How it works

### The three levels

| Level | What it is | Example |
|-------|-----------|---------|
| Goal (conceptual) | What you want, for whom, in what context | Reduce the time customers wait for fixes to reach them, for the checkout service, this half |
| Question (operational) | A question that would show whether you are getting there | How long does a fixed defect take to reach production? Where does the time go? |
| Metric (quantitative) | The data that answers the question | Median and p90 hours from defect-fix commit to production; time in each stage |

The relationship is a tree, not a line. One goal has several questions; one question may need several metrics; a metric can serve more than one question.

```diagram
title: GQM: from why to what to measure
stages: Goal ~ why we care | Questions ~ what we need to know | Metrics ~ the data that answers
band: Decision rule: what we do when the numbers move
band: Review date: keep, change or retire the metric
```

### The goal template

Basili's original template has five parts. Fill each in one line:

| Part | Meaning | Example |
|------|---------|---------|
| Purpose | What you are trying to do (improve, understand, monitor, control) | Improve |
| Issue | The aspect you care about | Time for a fix to reach production |
| Object | The thing being measured (process, product, service) | Checkout service delivery pipeline |
| Viewpoint | Whose perspective | The checkout team and its on-call engineers |
| Context | The conditions and constraints | Next two quarters, 8 engineers, GitHub Actions |

Combined: "Improve the time for a fix to reach production, for the checkout delivery pipeline, from the viewpoint of the checkout team, over the next two quarters."

### Step by step

1. **Name the stakeholder and the problem.** Who is asking, and what is hurting? Write one sentence. "On-call keeps getting paged for the same alert" is a problem. "We need more metrics" is not.
2. **Write the goal** with the five-part template. Keep it about an outcome, not a number. Avoid a target in the goal; targets come after you have a baseline.
3. **List 3 to 5 questions.** Ask what you would need to know to say whether the goal is met, and what would explain why not. Include a quality or risk question so you do not gain speed blindly.
4. **Choose metrics for each question.** Prefer measures already computed from systems of record. For each, record the formula, the data source, the owner and a pair metric. Use [Metric Definitions](metric-definitions.md) if one exists.
5. **Check the metric against three tests.**
   - Would a change in this number make me act differently?
   - Can it be gamed without helping the goal? If yes, pair it.
   - Can I collect it automatically at team level without per-person data?
6. **Take a baseline** of 8 to 12 weeks. Only then set a target, if you need one (illustrative, set your own).
7. **Write the decision rule.** "If p90 stays above 24 hours for 4 weeks, we will review the approval step." A metric with no decision rule is decoration.
8. **Review.** At the review date, decide to keep, change or retire the metric. Retire a metric when the goal is met or no longer matters.

### A reusable template

```text
Goal
  Purpose:    <improve | understand | monitor | control>
  Issue:      <aspect>
  Object:     <service, process or product>
  Viewpoint:  <whose view>
  Context:    <time, size, constraints>

Questions
  Q1: ...
  Q2: ...
  Q3 (risk or quality): ...

Metrics
  Q1 -> metric, formula, source, owner, pair
  Q2 -> ...
  Q3 -> ...

Decision rule:   <if X for N weeks, we will Y>
Baseline window: <8 to 12 weeks, start date>
Review date:     <date>
```

### Worked example 1: reduce the time to ship a fix

**Goal.** Improve the time for a fix to reach production, for the checkout delivery pipeline, from the checkout team's viewpoint, for the next two quarters.

| Question | Metric | Source | Pair |
|----------|--------|--------|------|
| How long does a change take from first commit to production? | Median and p90 lead time for changes | Git plus CI/CD deploy events | Change failure rate |
| Where does the time go? | Median hours in each stage: PR open to first review, review to merge, merge to production | PR events and deploy events | Review quality survey item |
| How often do fixes need a fix? | Rework rate: unplanned-fix deployments divided by total deployments | CI/CD with change labels | Median time to restore |
| Do engineers feel the pipeline is a drag? | Survey item: "I can ship a change with confidence and little waiting" | Pulse survey | Lead time |

Numbers from the baseline: median 52 hours, p90 140 hours; stage medians: 9 hours to first review, 11 hours in review, 29 hours merge to production waiting for a manual approval; rework 14 percent; survey 52 percent favourable.

**Decision rule.** If merge-to-production wait exceeds 12 hours at the median for 4 weeks, review the approval step and propose an automated policy check.

**Outcome.** The manual approval is replaced by automated checks. Median lead time falls to 14 hours, p90 to 48, rework stays at 13 percent (so quality was not traded for speed), survey rises to 74 percent. The metric set is then reduced to lead time and rework, and the stage breakdown is kept in the team's own dashboard.

### Worked example 2: make on-call sustainable

**Goal.** Improve the on-call load, for the payments service rota, from the on-call engineers' viewpoint, for this quarter.

| Question | Metric | Source | Pair |
|----------|--------|--------|------|
| How much are people paged? | Pages per on-call shift; out-of-hours pages per shift | PagerDuty or Opsgenie | Time to restore |
| Are the pages worth waking up for? | Share of pages that needed human action (actionable ratio) | Incident or alert annotation | Missed-incident count |
| How long do people spend recovering from bad shifts? | Hours of compensatory time taken; survey item "On-call is manageable and fairly shared" | Rota records; pulse survey | Pages per shift |
| Are we fixing causes, not symptoms? | Count of repeat alerts (same alert more than 3 times in 30 days) and how many have a ticketed fix | Alert history and Jira | Alert volume |

Baseline: 14 pages per shift, 5 out of hours, 38 percent actionable, 9 repeat alerts, survey 41 percent favourable.

**Decision rule.** If the actionable ratio is below 50 percent at the monthly on-call review, the team spends the next sprint removing or fixing the top three noisy alerts before taking new feature work.

**Outcome.** After two sprints of alert clean-up: 6 pages per shift, 1.5 out of hours, 71 percent actionable, 2 repeat alerts, survey 66 percent favourable. See [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md) and [Team Health and Engagement](team-health-and-engagement.md) for the targets and rota rules.

### GQM and the other frameworks

GQM is a method for choosing measures. DORA, SPACE and DevEx are catalogues of candidate measures. They fit together:

| Question | Where to look |
|----------|---------------|
| What are we trying to improve? | GQM goal |
| Which measures might answer the question? | [DORA](dora-metrics-explained.md), [SPACE](space-framework.md) and [DevEx and Core 4](devex-and-core-4.md) |
| Do the measures cover enough dimensions? | SPACE check: at least three dimensions, one perceptual |
| Which of them are standard for our teams? | [Team Scorecard](team-scorecard.md) and [Choosing Metrics by Team Type](choosing-metrics-by-team-type.md) |

### How GQM feeds the Team Scorecard

The scorecard is the standing set of measures every team shares. GQM is how a team adds or removes a measure.

```diagram
stages: Team problem or leadership question | GQM goal and questions | Candidate metrics | Metric registry entry
band: Team Scorecard shows standing metrics; temporary GQM metrics live in the team improvement dashboard
band: Review date reached: keep, change or retire
```

Rules of thumb: a metric that every team needs becomes a scorecard metric after the Engineering Excellence owner approves it. A metric that serves one improvement goal stays on the team's dashboard and is retired when the goal is met.

## Trade-offs and decisions

| Decision | Option A | Option B | Default |
|----------|----------|----------|---------|
| Number of questions per goal | Many, for completeness | 3 to 5 | 3 to 5 |
| Targets in the goal | Include a number | Leave to after baseline | After baseline |
| Standing versus temporary metrics | Everything on the scorecard | Only what every team needs | Only what every team needs |
| Top-down or bottom-up goals | Leadership sets them | Team sets them | Team proposes, leadership agrees, using the same template |

## Anti-patterns

> **Anti-pattern:** Starting with the dashboard tool and working backwards to goals. The tool's default charts become your goals.

> **Anti-pattern:** A goal that is a number ("coverage at 90 percent"). The metric is a means; the goal is the outcome it stands for.

> **Anti-pattern:** Fourteen questions and thirty metrics. If you cannot read the set in one sitting, cut it.

> **Anti-pattern:** No decision rule and no review date. Metrics accumulate and nobody remembers why they exist.

> **Anti-pattern:** Calling something "the G metric" without a definition. Ask whether GQM is meant, and if not, require a definition.

## Review questions a Bar Raiser will ask

- What is the goal in one sentence, and who is it for?
- Which question does this metric answer, and what will you do differently if it moves?
- What is the pair for each speed measure?
- What is the baseline and when does the metric get reviewed or retired?
- Can this metric be gamed without helping the goal?

## Related pages

- [DORA Metrics Explained](dora-metrics-explained.md), [SPACE Framework](space-framework.md) and [Developer Experience and DX Core 4](devex-and-core-4.md) for candidate measures.
- [Choosing Metrics by Team Type](choosing-metrics-by-team-type.md) for starting sets.
- [Engineering Metrics Anti-Patterns](engineering-metrics-anti-patterns.md).
- [Team Scorecard](team-scorecard.md) and [Metric Definitions](metric-definitions.md).
