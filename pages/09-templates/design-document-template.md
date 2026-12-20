---
title: "Template: Design Document (Narrative)"
labels: template, design-review, narrative
status: draft
owner: TBD
---

Use this template for any R1 or R2 design submitted to the Architecture Committee (ARC). A design document is a narrative of 2 to 6 pages (excluding appendices), written in full sentences, read silently at the start of review. Bullets are fine for lists; reasoning must be in prose. Copy the block below into a new document and replace the guidance text.

## In 60 seconds

- **Why it matters:** A design that starts with the solution can build the wrong thing. Reviewers then find the gaps late, when change is costly.
- **What you do:**
    1. Classify the door and review level first.
    2. Write the customer problem before the solution.
    3. Give numbers for latency, availability, throughput and cost.
    4. Include at least two real alternatives and the failure modes.
    5. Submit 5 business days before the Architecture Committee (ARC) meets.
- **Start with:** [Design Review Process](../06-architecture-governance/design-review-process.md) to see how your document gets reviewed.

## How to use this template

1. Classify the door and review level first, using [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md). R1 and R2 are review levels (how deep the review goes), defined in [Design Review Process](../06-architecture-governance/design-review-process.md). They are not service tiers.
2. Write the customer problem before the solution. If you cannot, the design is not ready.
3. Keep the main body to 6 pages. Move tables, diagrams and detailed math to appendices.
4. Submit at least 5 business days before the ARC meeting, per [Design Review Process](../06-architecture-governance/design-review-process.md).
5. After the decision, file one ADR per significant choice using the [ADR template](adr-template.md).

## Template

```markdown
# Title: <system or change name>

Header
- Author(s): TBD            Sponsor: TBD            Date: YYYY-MM-DD
- Review level: R1 / R2             Door: one-way / two-way / two-way with one-way component
- Reversal cost estimate: <range in engineer-weeks, calendar time, dependent teams>
- Status: Draft / In review / Approved / Superseded      Review date: TBD
- Related: <ADRs, RFCs, tickets, prior designs>

## Tenets
Three to five principles that guided this design, in priority order. A tenet
is a belief that helps resolve a trade-off, for example "Availability over
consistency for read paths." Tenets are specific enough that a reasonable
person could disagree with them. If a tenet could apply to any design, delete it.

## Customer problem
Who is the customer (end user, internal team, operator)? What do they struggle
with today, with evidence (support tickets, metrics, quotes, incidents)? Write
as a short narrative, working backwards from the customer. State the success
metric and a counter-metric you will not allow to regress. If useful, include a
mock press-release paragraph or a one-paragraph FAQ answer for the customer.

## Requirements
Functional requirements: what the system must do, as testable statements.
Non-functional requirements with numbers: availability target, latency (p50,
p99), throughput (peak requests per second), data volume and growth, durability,
RPO and RTO, consistency, security and compliance, cost ceiling.
Explicit non-goals: what this design does not attempt, and why.
State assumptions and how you will find out if they are wrong.

## Proposed solution
Describe the design so an engineer who was not in the room could build it.
Include: a context diagram or ASCII sketch, main components and
responsibilities, data model and key choices (partition key, indexes,
retention), APIs and contracts (with versioning), key flows including the
unhappy path, scaling approach with the first bottleneck, and technology
choices with reference to the Technology Radar ring. Call out each one-way
decision and the seam that limits reversal cost. Keep to what you will build now.

## Alternatives considered
At least two real alternatives, including "do nothing" and "buy or reuse".
For each: description, why it is attractive, why you did not choose it,
and what would make you reconsider. Use a table when comparing more than
two options across criteria (cost, complexity, risk, time to market).

## Risks and failure modes
List the top risks with likelihood, impact, mitigation and owner. Walk through
failure of each dependency and each component: what happens, how it is
detected, how it recovers, and the blast radius. Include data-loss and
corruption scenarios, overload and retry storms, and what happens at 10x load.
Name what you tested or will test (load test, game day, failure injection).

## Operational plan
How will this be run? SLOs and the alarms that protect them; dashboards;
on-call ownership and runbooks; deployment and rollback strategy (canary,
cells, feature flags); capacity plan and headroom; backup, restore and
disaster recovery; migration plan if replacing something (link the Migration
Proposal); launch plan and the Production Readiness Review (ORR) date.

## Security and privacy
Data classification, trust boundaries, authentication and authorization,
encryption in transit and at rest, secrets handling, tenant isolation, abuse
cases, audit logging, and a threat model summary (link the full model).
Name the security reviewer and the date of review. Note any regulatory or
contractual obligation.

## Cost
Unit cost (per request, per customer or per GB) and monthly cost at launch and
at 12 months, with the formula and assumptions. Build cost in engineer-weeks.
Reserved or committed spend. The biggest cost lever and what happens if volume
is 5x the estimate. Budget owner: TBD.

## Plan and milestones
Phases, owners and dates; dependencies on other teams; what you will cut if the
schedule slips; the earliest point at which you can learn if the design is wrong.

## Open questions
Questions you have not answered, who owns each, and by when. Do not hide
uncertainty; state it so reviewers can help. Mark which ones block approval.

## FAQ
Anticipate the hard questions reviewers will ask and answer them. Typical
questions: Why not use X? What happens if Y fails? How does this scale to 10x?
What is the exit cost? What does the customer see? What are we not building?
Write each as a question in bold followed by a short answer.

## Appendices
Detailed tables, benchmarks, sequence diagrams, data schemas, threat model,
cost spreadsheet, glossary. Appendices are not required reading.
```

## Quality checklist before submitting

| Check | Pass condition |
|-------|----------------|
| Door and review level stated | Header filled; reversal cost range given |
| Customer first | The first section after tenets is the customer, not the architecture |
| Numbers present | Latency, throughput, availability and cost have numbers or an explicit TBD with a plan to obtain them |
| Real alternatives | At least two, with reasons for rejection |
| Failure modes | Each dependency failure walked through |
| Operability | SLOs, alarms, runbook outline and rollback described |
| Length | 6 pages or fewer in the main body |
| Readable cold | A reviewer from another team can follow it without a presentation |

## Related pages

- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [Template: ADR](adr-template.md)
- [Template: RFC](rfc-template.md)
- [Templates](_index.md)
