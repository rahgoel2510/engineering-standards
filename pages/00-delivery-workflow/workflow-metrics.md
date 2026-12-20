---
title: Delivery Workflow Metrics
labels: delivery-workflow, metrics, flow
order: 10
status: draft
owner: TBD
---

Metrics show whether the delivery flow is working. This page defines five flow metrics: EWR-to-launch lead time, ROM accuracy, carry-over rate, validation pass rate and escaped defects. Each metric has a plain definition, a way to measure it and a way it can mislead. The metrics are for learning and improving the flow. They are not for ranking people.

> **Tenet:** Measure the flow, not the person. A metric used to judge individuals will be gamed.

## In 60 seconds

- **Why it matters:** Without numbers, a slow team works harder on the wrong stage. A metric used to rank people gets gamed.
- **What you do:**
    1. Record five metrics each quarter: lead time, ROM accuracy, carry-over, validation pass rate, escaped defects.
    2. Report by team and capability, never by person.
    3. Add a note on what changed next to each number.
    4. Set a baseline first; set targets later.
    5. Bring the longest wait to PI planning.
- **Start with:** [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) to see where these numbers get reviewed.

## Why this matters

A team feels slow. Leaders ask for faster delivery. Without metrics, the team guesses. With metrics, it learns that EWRs wait three weeks in triage and that validation takes almost as long as the build. The fix is a faster triage, not more code. Without the numbers, the team would have worked harder on the wrong stage.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each team records the five flow metrics in this page every quarter, using the definitions here. | Metrics slide in the PI planning pack |
| Must | Metrics are reported by team and capability, never by individual. | Dashboard configuration review; see [Engineering Metrics Anti-Patterns](../08-operating-rhythm-and-metrics/engineering-metrics-anti-patterns.md) |
| Must | Each metric is read together with a note of what changed. A number with no story is not accepted. | Commentary field on the metrics slide |
| Should | Each metric has a baseline from the first quarter measured, and later targets are set from that baseline. Targets are TBD. | Baseline recorded in the team scorecard |
| Should | Delivery metrics are read alongside the DORA measures in [DORA Metrics Explained](../08-operating-rhythm-and-metrics/dora-metrics-explained.md). | Scorecard layout |

## The five metrics

The five metrics each watch a different point on the path from EWR to production, and lead time spans all of it.

```flow
title: Where each metric sits in the flow
caption: Lead time runs across the whole flow, and each of the other four metrics is read at one stage.
stage: EWR accepted
  icon: inbox
  purpose: EWR-to-launch lead time starts when an EWR is accepted.
  owner: Program team and triage
  artifact: Date on the EWR record
  link: 00-delivery-workflow/ewr-intake-and-triage.md
stage: EWP and ROM
  icon: estimate
  purpose: ROM accuracy compares the final effort with the estimated low-to-high range.
  owner: SA and SE
  artifact: Share of EWPs inside the range
  link: 00-delivery-workflow/design-documents-and-rom-estimates.md
stage: Build under a capability
  icon: build
  purpose: Carry-over rate is the share of committed work not finished by quarter end.
  owner: Engineering manager and TPM
  artifact: Open items divided by committed items
  link: 00-delivery-workflow/quarterly-cadence-and-pi-planning.md
stage: Validate
  icon: test
  purpose: Validation pass rate is the share of work items that pass validation the first time.
  owner: SRE and validation owner
  artifact: Items passed without being sent back
  link: 00-delivery-workflow/validation-and-launch-readiness.md
stage: Live
  icon: run
  purpose: Escaped defects are production defects that validation should have caught.
  owner: Engineering team
  artifact: Count of defects traced to a release, with the stage that could have caught each
  detail: Lead time ends when the work goes live. Break it into stage times to see where the time goes.
```

Read each number with a note on what changed, and report by team and capability, never by person.

### 1. EWR-to-launch lead time

**What it is.** The time from when an EWR is accepted to when its work goes live.

**How to measure.** Take the date on the EWR record and the date on the release record. The trace in [Capabilities and Work Items](capabilities-and-work-items.md) makes this possible.

**Why it helps.** The safe agile way builds in one quarter and validates in the next. So lead time will be long by design. The useful question is where the time goes: triage, design, build, validation or launch. Break it into stage times.

**How it misleads.** Splitting one EWR into many shortens the average without helping anyone. Always read with the count of EWRs and their size.

### 2. ROM accuracy

**What it is.** How close the final effort came to the estimated range. See [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md).

**How to measure.** For each finished EWP, record whether actual effort landed below, inside or above the low-to-high range. Report the share inside the range. The first report sets a baseline.

**Why it helps.** If most work lands above the high value, assumptions are too hopeful. If most lands far below the low value, the ranges are padded.

**How it misleads.** Pressure to "hit the number" leads to padded estimates. Remember the aim is calibration.

### 3. Carry-over rate

**What it is.** The share of committed work not finished by the end of the quarter. See [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md).

**How to measure.** Count committed items at PI planning and the items still open at quarter end. Divide the open ones by the committed ones.

**Why it helps.** A high rate means over-commitment, hidden dependencies or unstable scope. A rate of zero, quarter after quarter, may mean commitments are too safe.

**How it misleads.** Teams can lower it by committing to less. Read it with the throughput of finished items.

### 4. Validation pass rate

**What it is.** The share of work items that pass validation the first time.

**How to measure.** Count items entering validation and the items that passed without being sent back. Use the validation plan from [Validation and Launch Readiness](validation-and-launch-readiness.md).

**Why it helps.** A low rate means gates in the build stage are letting problems through. Look at which checks failed and move those checks earlier. See [Build and Quality Gates](build-and-quality-gates.md).

**How it misleads.** Weak validation produces a high pass rate. Pair it with escaped defects.

### 5. Escaped defects

**What it is.** Defects found in production that validation should have caught.

**How to measure.** Count production defects that trace back to a release from this flow. Record the stage where the defect could have been caught. Use the post-launch review.

**Why it helps.** Each escaped defect points at a gap in a gate. Fix the gate, not the person.

**How it misleads.** Fewer reported defects may mean less reporting. Keep reporting easy and blame-free.

## Reading the metrics together

| Pattern | What it may mean | What to try |
|---------|------------------|-------------|
| Long lead time, high pass rate | Time lost in waiting, not in quality | Look at triage and launch queues |
| Low ROM accuracy, high carry-over | Estimates are too hopeful | Improve assumptions and triggers |
| Low pass rate, low escaped defects | Validation is catching issues | Move those checks earlier into build |
| High pass rate, high escaped defects | Validation is too light | Strengthen the readiness review |
| High carry-over, long triage | Intake is letting vague work through | Tighten the definition of ready |

## Related measures elsewhere in the handbook

- DORA measures of delivery speed and stability: [DORA Metrics Explained](../08-operating-rhythm-and-metrics/dora-metrics-explained.md).
- Exact definitions used across teams: [Metric Definitions](../08-operating-rhythm-and-metrics/metric-definitions.md).
- How to choose measures for a team: [Choosing Metrics by Team Type](../08-operating-rhythm-and-metrics/choosing-metrics-by-team-type.md) and [Goal, Question, Metric](../08-operating-rhythm-and-metrics/goal-question-metric.md).
- The scorecard where these appear: [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md).
- What not to do: [Engineering Metrics Anti-Patterns](../08-operating-rhythm-and-metrics/engineering-metrics-anti-patterns.md).

Where the tools do not yet capture the dates, begin with a manual log. A spreadsheet with a row per EWR is enough to start. Tool support is TBD.

## Using AI with metrics

Kiro and Copilot can summarise trends and draft the commentary. They cannot decide what a number means for your team. A person writes the final note. Never feed customer data into a tool that is not approved. See the [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md).

## Worked example

At CY26 Q4 planning, a team reviews its first full set. Lead time is long, but stage times show that validation takes the most. Validation pass rate is moderate, and the failures are mostly missing evidence, not bugs. The team adds an evidence link field to its pull request template, as described in the build gates page. ROM accuracy shows most items landing above the high value, which the team traces to an unstated assumption about access. Next quarter, that assumption is listed in every ROM. The numbers are examples and not Cubic data.

## Try it

1. Pick the last three EWRs your team launched.
2. Write the date at each stage: accepted, plan approved, build done, validated, live.
3. Note the longest wait. Bring it to the next PI planning.

## Anti-patterns

> **Anti-pattern:** Putting lead time on a wall chart by engineer and asking people to improve it.

- Setting a target before measuring a baseline.
- Comparing teams with very different kinds of work.
- Adding a metric because it is easy to collect.
- Reporting averages only, and hiding the slowest items.
- Treating a falling carry-over rate as success, when scope is shrinking.

## Review questions

- Which stage takes the most time, and do we know why?
- What does our ROM accuracy tell us about our assumptions?
- Which escaped defect would a gate have caught?
- Which metric are we tempted to game?
- What decision will this number change?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md)
- [Validation and Launch Readiness](validation-and-launch-readiness.md)
- [DORA Metrics Explained](../08-operating-rhythm-and-metrics/dora-metrics-explained.md)
- [Metric Definitions](../08-operating-rhythm-and-metrics/metric-definitions.md)
- [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md)
