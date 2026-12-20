---
title: EWR Intake and Triage
labels: delivery-workflow, ewr, intake
order: 3
status: draft
owner: TBD
---

An EWR is an engineering work item that comes from the Program team. This page says what a good EWR contains, when it counts as ready, and how engineering may push back. The aim is simple. Engineering should never start a plan from a vague request. The Program team should never wait for an answer without knowing why.

> **Tenet:** A clear request is half the design. Push back early, politely and in writing.

## In 60 seconds

- **Why it matters:** A vague EWR (the work request from the Program team) gets read three ways. Teams can build the wrong thing for a whole quarter.
- **What you do:**
    1. Check the EWR answers who, what, why now, and how we will know.
    2. Run the seven checks in the definition of ready.
    3. Record one outcome: accept, return with questions, defer, or decline.
    4. Flag any one-way door and mark sizing readiness.
    5. Write every pushback on the EWR, not in chat.
- **Start with:** [EWP: Engineering Work Plan](ewp-engineering-work-plan.md) to see what happens after an EWR is accepted.

## Why this matters

An EWR arrives that says "Improve fare data export". Engineering reads it three ways. One engineer thinks of speed. Another thinks of a new file format. A third thinks of a new report. A plan is written for the first reading, built, and demoed. The Program team wanted the second. A quarter of work is thrown away.

Ten minutes of questions at intake would have caught it. Intake is the cheapest place in the whole flow to fix a problem.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every EWR has a unique ID, an owner on the Program team, a one-sentence problem statement and a named outcome. | Required fields on the intake form (tool TBD) |
| Must | An EWR enters planning only after it passes the definition of ready in this page. | Definition of ready checklist attached to the EWR; triage record |
| Must | Triage records one of four outcomes: accept, return with questions, defer, or decline. Each has a written reason. | Triage outcome field; sampled in PI planning |
| Must | Triage flags whether any part of the EWR is a one-way door, using [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md). | Door flag field on the EWR; checked by the SA |
| Should | Triage assigns a priority (P1 to P3) and states the reason. The priority scale and its owner are TBD: confirm with the Program team. | Priority field; reviewed at PI planning |
| Should | Triage gives a sizing readiness mark: Ready to size, Needs discovery, or Too big to size. | Sizing readiness field |
| Should | Triage responds to every new EWR within a target time. The target is an illustrative default of 5 working days and is TBD. | Triage queue age report |

## What a good EWR contains

A good EWR answers six questions in plain words.

1. **Who needs this?** Name the users or the internal team.
2. **What do they need?** One sentence. No solution yet.
3. **Why now?** The reason, the deadline and the cost of waiting.
4. **How will we know it worked?** A result you can measure or see.
5. **What is out of scope?** At least one line.
6. **What already exists?** Links to related systems, tickets and documents.

A short sample follows.

> **Problem:** Operations staff cannot export daily fare totals by route.
> **Outcome:** Export of daily fare totals by route, available by 07:00 each day.
> **Why now:** Month-end reconciliation takes two days by hand.
> **Out of scope:** Real-time totals, new dashboards.
> **Related:** Existing reporting job, ticket link.

This sample is invented to show the shape. It is not a real request.

## Definition of ready

An EWR is ready for planning when all of these are true.

| Check | Question |
|-------|----------|
| Clear problem | Can an engineer who has never seen it explain the problem back? |
| Named outcome | Is there a result we can check? |
| Owner | Is there one named person on the Program team who can answer questions? |
| Scope edge | Is something stated as out of scope? |
| Constraints | Are deadlines, compliance rules and dependencies written down? |
| Door flag | Has the SA marked it one-way, two-way, or mixed? |
| Sizing readiness | Is it marked Ready to size, Needs discovery or Too big to size? |

Seven ticks mean ready. Fewer means return with questions.

## The intake path

An EWR (the work request from the Program team) moves through five steps before an SA and SE (solution architect and systems engineer roles in the handbook) plan it, and any step can send it back. Click a stage to see its details.

```flow
title: From a new EWR to a triage outcome
caption: Intake is the cheapest place in the flow to fix a problem, so every step is written on the EWR.
stage: Request arrives
  icon: inbox
  purpose: The Program team sends an EWR with a unique ID, a named owner, a one-sentence problem and an outcome.
  owner: Program team
  artifact: The EWR
  gate: Required fields are filled in
  link: 00-delivery-workflow/ewr-intake-and-triage.md
stage: Check it is ready
  icon: check
  purpose: Run the seven checks in the definition of ready.
  owner: SA, with the Program team owner
  artifact: Definition of ready checklist on the EWR
  gate: Seven ticks mean ready; fewer means return with questions
  link: 00-delivery-workflow/ewr-intake-and-triage.md
stage: Push back
  icon: people
  purpose: Ask, offer, explain, and escalate only if the disagreement remains.
  owner: Engineering manager and the Program team owner decide together if it escalates
  artifact: Written questions and answers on the EWR
  gate: Every step is written on the EWR, not in chat
  detail: Who has the final word on escalation is TBD: confirm with the Program team.
stage: Flag door and size
  icon: flag
  purpose: Mark the work one-way, two-way or mixed, give a priority, and mark sizing readiness.
  owner: SA
  artifact: Door flag, priority with a reason, sizing mark
  gate: Sizing mark is Ready to size, Needs discovery or Too big to size
  link: 00-delivery-workflow/design-documents-and-rom-estimates.md
stage: Record the outcome
  icon: doc
  purpose: Record one of four outcomes with a written reason.
  owner: Triage
  artifact: Triage record
  gate: Every outcome has a written reason
  link: 00-delivery-workflow/ewp-engineering-work-plan.md
  detail: Accept goes to an SA and SE for an EWP. Return with questions goes back to the Program team with the list. Defer places a ready EWR in the backlog for a later PI. Decline gives a written reason to the owner.
```

The four outcomes are accept, return with questions, defer and decline, and only an accepted EWR moves on to the plan.

## How to push back

Pushing back is part of the job. It is not rudeness. Use this order.

1. **Ask.** Write the questions that would make it ready. Keep them specific.
2. **Offer.** Suggest a smaller scope or a discovery step.
3. **Explain.** State the cost of proceeding as written, in plain terms.
4. **Escalate.** If the disagreement remains, the engineering manager and the Program team owner decide together. Who has the final word is TBD: confirm with the Program team.

Write each step on the EWR. Verbal agreements get forgotten by the next PI planning.

## Priority and the one-way door flag

Priority says which EWR goes first when capacity is short. Use the reason field. "Because it is urgent" is not a reason. "The reconciliation deadline is month-end" is.

The door flag says how reversible the work is. A two-way door can be changed later at low cost. A one-way door cannot. A change to how customer data is stored is often one-way. A change to a button label is two-way. One-way parts need a deeper design review. See [Design Review Process](../06-architecture-governance/design-review-process.md).

## Sizing readiness

Sizing readiness tells the SA and SE how much they can say about effort today.

| Mark | Meaning | Next step |
|------|---------|-----------|
| Ready to size | The problem is clear and the unknowns are small | Produce a ROM estimate in the EWP |
| Needs discovery | There are big unknowns | Plan a short, time-boxed spike first |
| Too big to size | Spans many teams or quarters | Split into smaller EWRs |

See [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md) and [Requirements and Estimation](../02-system-design/requirements-and-estimation.md).

## Worked example

An EWR says "Add Azure-hosted reporting to the new service". The triage SA reads it. The target platform goal is AWS, so hosting on Azure goes against company direction. The SA does not decline. The SA returns it with two questions. What is the need behind "Azure-hosted"? Is there an existing Azure data source that must be read? The Program team replies that they need to read from an existing Azure database. The EWR is rewritten as "Read data from the existing Azure database, host on AWS". It now passes. It is marked two-way with one one-way part: the data contract. Priority P2. Sizing: Ready to size.

## Try it

1. Take one EWR in your queue today.
2. Run the seven checks in the definition of ready.
3. Write the questions for each failed check and send them to the owner.

## Anti-patterns

> **Anti-pattern:** Accepting an EWR because the sender is senior, then discovering the scope in sprint three.

- Writing the solution into the EWR and calling it a requirement.
- Leaving the owner field as a team mailbox.
- Triage by chat message with no record.
- Marking everything P1.
- Declining without a written reason.

## Review questions

- Who is the one person who can answer questions on this EWR?
- What would make us stop and return this request?
- Which part of this work could we not undo?
- Is the outcome something we can check after launch?
- What did we decline last quarter, and was it right?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md)
- [EWP: Engineering Work Plan](ewp-engineering-work-plan.md)
- [Workflow Glossary](workflow-glossary.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Requirements and Estimation](../02-system-design/requirements-and-estimation.md)
