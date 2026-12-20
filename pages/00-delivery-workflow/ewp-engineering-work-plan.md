---
title: "EWP: Engineering Work Plan"
labels: delivery-workflow, ewp, planning
order: 4
status: draft
owner: TBD
---

An EWP is an engineering work plan. Each accepted EWR is broken down into one. The plan says what will be built, in what order, by whom, with what risks. SAs and SEs lead it. This page describes what an EWP contains, how to build one, and how it is reviewed before engineering work starts.

> **Tenet:** Plan until the next step is obvious, then stop planning and start building.

## In 60 seconds

- **Why it matters:** Without a plan, you find hidden dependencies in week four. Engineers wait on another team and the quarter's commitment fails.
- **What you do:**
    1. Restate the EWR outcome in your own words.
    2. Split the work into parts a team can build in a quarter.
    3. Link the design document and the ROM estimate; do not copy them.
    4. List each dependency with a named person who confirmed it in writing.
    5. Hold and record a plan review before creating work items.
- **Start with:** [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md) to write the design and estimate your plan links to.

## Why this matters

A team starts building straight from an EWR. In week four they find that the work depends on a service owned by another team. That team has no capacity until next quarter. Three engineers wait. The quarter's commitment fails.

An EWP would have listed that dependency on day one. The Program team could have chosen a different scope while there was still time.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every accepted EWR has exactly one EWP, linked both ways, before any work item is created for it. | Link field on EWR and EWP; tracker rule that blocks work items without an EWP (tool TBD) |
| Must | The EWP contains the sections listed in this page: scope, decomposition, design link, ROM link, dependencies, risks, capability mapping and plan review record. | EWP template with required sections |
| Must | An SA is named as plan owner and an SE as co-owner. Their names appear on the EWP. | Owner fields on the EWP |
| Must | Each dependency in the EWP names the other team, what is needed, by when and who confirmed it. | Dependency table; confirmation recorded |
| Must | Each risk has a likelihood, an impact, an owner and a next action. | Risk table; checked at plan review |
| Must | A plan review is held and recorded before the EWP is marked ready for build. | Plan review record on the EWP; sign-off field |
| Should | If the design changes in a way that alters scope or the estimate, the EWP is updated within 3 working days. The 3-day figure is an illustrative default. | EWP last-updated date compared with design change date; sampled quarterly |

## What an EWP contains

| Section | What goes in it |
|---------|------------------|
| EWR link | The ID and a one-line summary |
| Scope | In scope, out of scope, assumptions |
| Decomposition | The pieces of work, in plain words |
| Design | Link to the design document |
| Estimate | Link to the ROM estimate, with confidence |
| Capability mapping | Which capability each piece lands under, such as UMB |
| Dependencies | Other teams, systems and approvals |
| Risks | Table with owner and next action |
| Door flag | One-way, two-way or mixed, carried from intake |
| Plan review | Date, reviewers, outcome |

Keep it short. One to three pages is normal. Link out for detail.

## The SA and SE roles

This handbook uses the short names SA and SE. What the letters expand to is TBD: confirm with the Program team. See the [glossary](workflow-glossary.md). Their duties in this flow are clear.

**The SA** decomposes the requirement into parts. The SA shapes the design, flags the one-way doors, and makes sure the work fits the wider architecture.

**The SE** works with the SA. The SE helps with the decomposition, checks that the design can be built, and produces the boilerplate and ROM estimates with the SA.

Both are accountable for the quality of the EWP. Neither writes it alone. A second pair of eyes catches the gap the first pair cannot see.

## Decomposition steps

```diagram
title: From EWR to EWP
stages: Read ~ understand the EWR and its outcome | Split ~ break into parts a team can build | Design ~ write the design document | Estimate ~ produce a ROM range | Map ~ place parts under capabilities | Review ~ plan review
band: If a step uncovers a big unknown, stop and plan a spike
```

1. **Read the EWR.** Restate the outcome in your own words. If you cannot, return to intake.
2. **Split into parts.** Each part should be something one team can build in a quarter or less. Prefer parts that deliver value alone.
3. **Write the design.** Follow [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md).
4. **Estimate.** Give a range with assumptions and a confidence level.
5. **Map to capabilities.** Decide where the work lives. See [Capabilities and Work Items](capabilities-and-work-items.md).
6. **Review.** Hold the plan review.

## Dependencies

A dependency is anything you need that you do not control. It may be another team, an environment, a licence or a decision.

For each one, write:

- What you need.
- Who owns it.
- When you need it.
- Who confirmed they can deliver it.

"Confirmed" means a person said yes in writing. A hope is not a confirmation. Unconfirmed dependencies go in the risk table.

## Risks

Write risks as short sentences: "If X happens, then Y." Rate likelihood and impact as Low, Medium or High. Give each an owner and a next action. An owner without an action is a name on a list.

Examples of risks in this flow include an unconfirmed dependency, a design with a one-way door, an AWS service the team has not used before, and a data migration from an Azure source.

## Links to design and estimates

The EWP links to a design document and to a ROM estimate. It does not copy them. The EWP is the map. The design and the estimate are the detail. If the links break, the plan review fails.

## Plan review

The plan review is short. Thirty to sixty minutes is a reasonable illustrative target.

| Reviewer | Looks for |
|----------|-----------|
| Engineering manager | Capacity fits. Priorities clear. |
| TPM | Dates, dependencies and risks visible |
| Another SA | Design soundness and one-way doors |
| SRE | Operational impact and readiness needs |

Outcomes are Approve, Approve with actions, or Rework. This page does not say who has final sign-off. That is TBD: confirm with the Program team.

If any piece is a one-way door, it goes on to the design review described in [Design Review Process](../06-architecture-governance/design-review-process.md).

## Worked example

An EWR asks for daily fare totals by route. The SA splits it into three parts: a data extraction job, a summary table and an export file. The SE checks that the extraction job can read the source without extra access. The SE finds that access requires a ticket to another team with a five-day turnaround. That goes into dependencies. The ROM range is 3 to 11 engineer-weeks (expected 5.5), Medium confidence, using the same sample table as [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md), which owns the range. The risk table lists the access ticket and one unknown: the source schema may change. The plan review approves with one action: confirm the ticket. Work items are then created under the capability the team uses. The numbers here are illustrative.

## Try it

1. Take one EWR that passed intake.
2. List its parts, its dependencies and its top three risks on one page.
3. Ask one person outside the team to read it and say what is unclear.

## Anti-patterns

> **Anti-pattern:** Writing the EWP after the code to satisfy a process check.

- One SA writing the whole plan with no SE input.
- Listing "other teams" as a dependency with no name.
- An estimate with no assumptions.
- Copying the design into the EWP so two versions drift apart.
- A plan review that always approves.

## Review questions

- Can a new engineer find the design and the estimate from this EWP in one click?
- Which dependency has no written confirmation?
- Which risk has no next action?
- What changed in scope since the plan review, and is the EWP updated?
- Which part of this plan is a one-way door?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [EWR Intake and Triage](ewr-intake-and-triage.md)
- [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md)
- [Capabilities and Work Items](capabilities-and-work-items.md)
- [Roles and Responsibilities](roles-and-responsibilities.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
