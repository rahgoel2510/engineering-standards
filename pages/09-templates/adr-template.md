---
title: "Template: ADR"
labels: template, adr, decisions
status: draft
owner: TBD
---

Use this template to record a single architecture decision. An ADR is short (one to two pages), written at decision time, and immutable once accepted. Numbering, storage and lifecycle are defined in the [ADR Log](../06-architecture-governance/adr-log.md). Copy the block below to `adr/ADR-NNNN-short-title.md`.

## In 60 seconds

- **Why it matters:** Without a written decision record, teams reopen old debates. New engineers cannot tell why a choice was made or what it cost.
- **What you do:**
    1. Copy the template when the decision is made, not later.
    2. Record one decision, with at least two options plus "do nothing".
    3. List negative consequences, the reversal cost and any dissent.
    4. Set the door, the review level and a revisit trigger.
    5. Add a row to the ADR (architecture decision record) log within 5 business days.
- **Start with:** [ADR Log](../06-architecture-governance/adr-log.md) to see how records are numbered and filed.

## How to use this template

- One decision per ADR. If you find two, write two and link them.
- Write it when the decision is made, while the alternatives and uncertainties are fresh.
- Do not edit an accepted ADR except for status, links and typos. To change direction, write a new ADR that supersedes it.
- Keep it honest: record negative consequences and dissent.
- Door classification follows [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Template

```markdown
---
id: ADR-NNNN
title: <Imperative short title, for example "Use an event stream for order history">
status: Proposed        # Proposed | Accepted | Rejected | Withdrawn | Deprecated | Superseded
date: YYYY-MM-DD
deciders: TBD           # names or roles who make the decision
consulted: TBD
informed: TBD
door: one-way           # one-way | two-way | two-way with one-way component
review_level: R1        # R1 | R2 | R3 (see Design Review Process)
supersedes:             # ADR-NNNN, if any
superseded-by:
tags: TBD
review-trigger: <metric, date or event that causes us to revisit>
---

## Context
What problem or force is driving this decision? Describe the situation, the
constraints (technical, organizational, regulatory, schedule, cost), and the
requirements that matter, with numbers where possible. Link the design
document and any evidence. Keep to facts that explain why a decision was needed.

## Decision drivers
The criteria used to choose, in priority order, for example: reversal cost,
operational burden, cost at 12 months, team expertise, latency target.

## Options considered
### Option A: <name>
Description; pros; cons; estimated cost and effort.
### Option B: <name>
Description; pros; cons; estimated cost and effort.
### Option C: do nothing or defer
What happens if we do not decide now.

## Decision
State the choice in one or two clear sentences: "We will ...". Then give the
reasoning: why this option best satisfies the drivers and why the others were
not chosen.

## Consequences
Positive: what gets better.
Negative: what gets worse, what we are accepting, and any new risk.
Follow-up work: tasks, migrations, standards or radar updates created by this decision.

## Reversibility
Reversal cost estimate (engineer-weeks, calendar time, dependent teams). The
seam or abstraction that limits lock-in. The point of no return, if any.

## Dissent
Record dissenting opinions fairly, with the name or role of the dissenter and
their reasoning. If there was none, write "None recorded".

## Compliance and verification
How will we know the decision is followed? Link the standard, CI check, review
gate or dashboard. List any exception IDs.

## Revisit trigger
The specific signal (metric threshold, date, event) that causes this ADR to be
reviewed. Name who watches it.

## References
Design document, RFC, benchmarks, prior ADRs, vendor documentation, incident reports.
```

## Filled example (illustrative)

```markdown
id: ADR-0099 (EXAMPLE)
title: Use an event stream for order history
status: Accepted     door: one-way     review_level: R1
Context: Order history queries scan a transactional table; p99 is 2.4 s at
  peak against a 300 ms target. Four teams consume order data.
Options: A. Add read replicas. B. Event stream with a materialized view.
  C. Do nothing.
Decision: B. It isolates read load and lets consumers rebuild their own views.
Consequences: + p99 target met in prototype; - eventual consistency (about
  2 s lag); - new operational component to run.
Reversibility: 6 to 10 engineer-weeks; the stream can be removed, the views
  remain. No point of no return.
Dissent: Reviewer (TBD) preferred read replicas for simplicity.
Revisit trigger: stream lag above 10 s for 3 days, or cost above TBD per month.
```

## Checklist before accepting

| Check | Pass condition |
|-------|----------------|
| One decision | Single, clearly stated choice |
| Real alternatives | At least two options plus "do nothing" |
| Honest consequences | Negative consequences listed |
| Door and review level set | Fields completed |
| Reversal cost | Estimated as a range |
| Trigger | Revisit trigger named |
| Indexed | Row added to the [ADR Log](../06-architecture-governance/adr-log.md) within 5 business days |

## Related pages

- [ADR Log](../06-architecture-governance/adr-log.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Template: Design Document (Narrative)](design-document-template.md)
- [Templates](_index.md)
