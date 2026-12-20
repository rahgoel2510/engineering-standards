---
title: Quarterly Cadence and PI Planning
labels: delivery-workflow, pi-planning, cadence
order: 2
status: draft
owner: TBD
---

Cubic CTS plans and delivers work in quarters. Each quarter starts with PI planning, where teams agree what they will build next. This page explains how quarters are named, what happens inside each one, and how teams commit to work without over-promising. It also explains what to do with work that does not finish.

> **Tenet:** Every quarter proves the last one, builds the next one and holds PI planning. Capacity is shared, so say what you will not do.

## In 60 seconds

- **Why it matters:** Plan a quarter at full headcount and forget validation, and builders block on testers. Leadership hears "we are late" with no clear cause.
- **What you do:**
    1. Name the quarter as CYyy Qn, for example CY26 Q4.
    2. Split the plan into validate, build and PI planning streams.
    3. State capacity after leave, on-call and validation work.
    4. Mark each commitment High, Medium or Low confidence.
    5. Turn every Low item into a discovery task, not a commitment.
- **Start with:** [EWR Intake and Triage](ewr-intake-and-triage.md) to see what feeds your PI plan.

## Why this matters

A team plans CY27 Q1 at full capacity. They forget that CY26 Q3 work still needs validation. Two weeks in, testers are pulled onto validation, builders are blocked waiting for them, and nothing is on track. Leadership hears "we are late" with no clear cause.

The cause was a plan with one stream instead of three. Naming the three streams at PI planning makes the load visible before it hurts.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Quarters are named `CYyy Qn` (for example CY26 Q4) in every plan, work item and report. | Naming check in the PI planning template; tracker field values |
| Must | The PI plan has three sections: validate last quarter, build next quarter, plan the quarter after. Each has an owner and a capacity share. | PI planning output template; review by the TPM |
| Must | Each team states its capacity for the quarter, after holidays, leave, on-call and the validation stream. | Capacity field on the team plan; EM sign-off |
| Must | Each commitment carries a confidence level of High, Medium or Low, with a reason for anything below High. | Confidence column in the PI plan |
| Must | Total committed work does not exceed stated capacity. An illustrative default is to hold back a buffer; the buffer size is TBD. | Capacity check in the PI planning checklist |
| Should | Work that did not finish is listed as carry-over with a reason and a new owner or date. | Carry-over section of the next PI plan |
| Should | Every PI plan names its top risks and its dependencies on other teams, and each has an owner. | Risk and dependency tables in the PI plan; checked at the plan review |

## How quarters are named

The name is `CY`, then two digits for the year, then `Q` and the quarter number. CY26 Q4 means calendar year 2026, quarter 4. CY27 Q1 is the next quarter.

Use the name exactly. Do not write "Q4" alone. Teams that mix fiscal and calendar quarters lose weeks to mix-ups.

Three quarters overlap, and in CY26 Q4 engineering validates the CY26 Q3 build and works on CY27 Q1 scope while PI (program increment) planning runs once each quarter.

```timeline
title: The quarters overlap
caption: In CY26 Q4, engineering validates CY26 Q3 and works on CY27 Q1.
now: CY26 Q4
quarter: CY26 Q3 | Proven | Its build is validated and made ready for launch in CY26 Q4.
quarter: CY26 Q4 | Now | Engineering validates CY26 Q3, does the work planned for CY27 Q1 and holds PI planning.
quarter: CY27 Q1 | Prepare | Its scope is worked on in CY26 Q4, from the EWPs agreed at the last PI planning.
marker: CY26 Q3 | PI planning | One planning event per quarter. Its timing inside the quarter is TBD.
marker: CY26 Q4 | PI planning | One planning event per quarter. Its timing inside the quarter is TBD.
marker: CY27 Q1 | PI planning | One planning event per quarter. Its timing inside the quarter is TBD.
```

Each quarter holds three streams, so plan validation capacity before you promise build capacity.

## Three things in every quarter

```diagram
title: What CY26 Q4 holds
caption: Behind us | Now | Ahead
stages: Validate CY26 Q3 ~ test, prove, launch | Build CY27 Q1 ~ design, code, review | PI planning ~ scope, capacity, risks
band: One team, one capacity budget, three streams
cols: Validation exit = launch decision | Build exit = ready for validation | Plan exit = PI commitments
```

### 1. Validate last quarter's build

In CY26 Q4, the work finished in CY26 Q3 is proven and made ready for launch. This is the safe agile way. Validation has its own tasks, owners and exit check. See [Validation and Launch Readiness](validation-and-launch-readiness.md).

### 2. Build next quarter's scope

In CY26 Q4, engineering does the work planned for CY27 Q1. This work comes from EWPs agreed at the last PI planning. See [Capabilities and Work Items](capabilities-and-work-items.md).

### 3. Hold PI planning

PI planning happens once a quarter. It sets scope, capacity and risks. Exactly what it covers at Cubic CTS, and when in the quarter it runs, is TBD: confirm with the Program team. See [EWR Intake and Triage](ewr-intake-and-triage.md).

## What PI planning takes in and puts out

The exact agenda of PI planning at Cubic CTS is TBD: confirm with the Program team. The inputs and outputs below are what this handbook asks every PI planning to cover.

| Inputs | Outputs |
|--------|---------|
| Triaged EWRs that passed the definition of ready | PI plan per team, with the three streams |
| EWPs with design and ROM estimates | Commitments with confidence levels |
| Team capacity for the quarter | Carry-over list with reasons |
| Carry-over from last quarter | Risks and dependencies, each with an owner |
| Validation backlog from last quarter's build | Validation plan with named launch candidates |
| Standards debt and tech debt items | Debt allocation, agreed with the EM |

## Capacity, commitments and confidence

**Capacity** is how much work a team can do. Start from the people available. Remove leave, holidays and on-call load. Remove the validation stream. What is left is build capacity.

**Commitment** is what the team promises to deliver. A commitment is a promise. Do not commit to a range of "maybe".

**Confidence** is how sure the team is. Use three levels.

| Level | Meaning | What it triggers |
|-------|---------|------------------|
| High | Design done, estimate within a narrow range, no open dependencies | Commit |
| Medium | Design drafted, some unknowns or one open dependency | Commit with a named risk |
| Low | Design not started or large unknowns | Do not commit. Plan a spike or discovery first |

A Low-confidence item becomes a discovery task, not a commitment. That is honest planning.

## What carries over

Some work will not finish. That is normal. What matters is that it is visible.

For each carry-over item, record three things:

1. Why it did not finish. Use one plain sentence.
2. What is left. Use the work items still open.
3. Who owns it now and by when.

Then ask whether the carry-over tells you something. Three EWRs slipped because of one dependency? Fix the dependency. See [Technical Debt Management](../01-engineering-practices/technical-debt-management.md) for how debt is tracked.

## Worked example

A team in CY26 Q4 has 8 engineers. After leave and on-call, call it 6.5 engineers' worth of time. The validation stream for CY26 Q3 takes about 1.5. PI planning takes about 0.5. That leaves about 4.5 for the CY27 Q1 build. The numbers here are illustrative, not Cubic standards.

The team lists five EWPs. Three are High confidence. One is Medium because it depends on another team. One is Low because the design is unfinished. The team commits to the first four and plans a two-week design spike for the fifth. The EM records the dependency as a risk with the other team's TPM as owner.

At the end of the quarter, one item carried over. The note says why, what is left and who owns it. No surprise reaches leadership.

## Try it

1. Take your team's current quarter plan.
2. Split it into the three streams. Write the capacity share of each.
3. Mark each commitment High, Medium or Low. Move every Low item to a discovery task.

## Anti-patterns

> **Anti-pattern:** Planning the next quarter at 100% of headcount and treating validation as "free time".

- Writing "Q4" with no year.
- Committing to work whose design is not written.
- Hiding carry-over by renaming it as new scope.
- Scoring every item High to look confident.
- Skipping the risk and dependency tables because "we know them".

## Review questions

- What share of capacity is reserved for validation of last quarter's build?
- Which commitments are Medium or Low, and why?
- What carried over last quarter, and what did we change as a result?
- Which other team can block us this quarter?
- If one engineer leaves, which commitment breaks first?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [EWR Intake and Triage](ewr-intake-and-triage.md)
- [Validation and Launch Readiness](validation-and-launch-readiness.md)
- [Workflow Metrics](workflow-metrics.md)
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
- [Weekly Status Report](../08-operating-rhythm-and-metrics/weekly-status-report.md)
- [Bi-weekly Project Update](../08-operating-rhythm-and-metrics/biweekly-project-update.md)
