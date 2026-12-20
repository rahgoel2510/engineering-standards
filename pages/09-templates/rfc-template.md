---
title: "Template: RFC"
labels: template, rfc, proposals
status: draft
owner: TBD
---

A Request for Comments (RFC) proposes a change that needs broad input before a decision: a new standard, a shared platform change, a cross-team API or a technology radar move. Compared with a design document, an RFC is aimed at gathering feedback from many teams over a defined comment period, and its main output is a decision or a refined design. Use it together with [How to Propose a Change](../how-to-propose-a-change.md). Copy the block below.

## In 60 seconds

- **Why it matters:** A change that affects many teams but skips wide feedback gets resisted or ignored. Teams then learn about it after it is decided.
- **What you do:**
    1. Write a summary that stands alone in under a minute.
    2. Back the motivation with data, not opinion.
    3. Estimate the effort to comply for each affected team.
    4. Open a comment period: 10 business days for standards, 5 for others, then submit to the committee 5 business days before it meets.
    5. Log each comment and its resolution, then record the decision.
- **Start with:** [How to Propose a Change](../how-to-propose-a-change.md) to see where the RFC fits in the route.

## How to use this template

- Use an RFC when the change affects several teams or the handbook itself. Use a [design document](design-document-template.md) for a single system's design.
- Open a comment period of at least 10 business days for standards changes and 5 business days for other proposals, then submit to the committee at least 5 business days before it meets. These timings are owned by [How to Propose a Change](../how-to-propose-a-change.md).
- Announce the RFC in the engineering channel (TBD) and invite named reviewers.
- Record each comment's resolution. Close with a decision note and an [ADR](adr-template.md) if the outcome is a one-way door.
- Door classification: see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Template

```markdown
# RFC-NNNN: <Title>

Header
- Author(s): TBD         Sponsor: TBD         Decider: TBD (ARC or named lead)
- Status: Draft / Open for comment / Decided / Withdrawn
- Opened: YYYY-MM-DD     Comment closes: YYYY-MM-DD     Decision by: YYYY-MM-DD
- Door: one-way / two-way     Review level: R1 / R2 / R3
- Affected teams: TBD

## Summary
Two or three sentences: what you propose and why. A reader should understand
the proposal from this paragraph alone.

## Motivation
What problem exists today? Provide evidence: incidents, metrics, audit
findings, cost, developer friction, customer feedback. Who is affected and how
many? What happens if we do nothing? Explain why now.

## Goals and non-goals
Goals: measurable outcomes, for example "reduce deploy failures from 4 percent
to under 1 percent". Non-goals: what this RFC deliberately does not address.

## Proposal
Describe the change in enough detail to be evaluated: the rules or design, how
it works in practice, who is responsible for what, and an example of how a team
would use it. For a standard, include draft text with ID, level (Must, Should,
May) and "Verified by". For a technology, state the radar ring requested.

## Alternatives
Other approaches, including the status quo and reuse of existing options. Why
this proposal is better, and what would change your mind.

## Impact
Teams and systems affected; effort to comply (estimate per team); migration
path and timeline; effects on cost, security, reliability and developer
experience; training or tooling needed. Include a table by team if useful.

## Rollout plan
Phases, dates and owners; pilot teams; success criteria for each phase;
rollback or exit criteria; communication plan; effective date for any Must.

## Risks and open questions
Top risks with mitigation and owner. Open questions with owner and due date.
Mark questions that block a decision.

## Cost
Implementation and ongoing cost in engineer-weeks and dollars (TBD where unknown).
Who pays and how it is measured.

## Reversibility
Reversal cost estimate and how to back out. State whether this is a one-way door.

## Comments and resolution log
| # | Reviewer | Comment | Status (Resolved / Accepted / Declined / Noted) | Response |
|---|----------|---------|-------------------------------------------------|----------|
| 1 | TBD | TBD | TBD | TBD |

## Decision
Outcome (Approved / Approved with conditions / Deferred / Rejected), date,
decider, conditions with owners, dissent recorded, and links to the ADR and the
updated standard or radar entry.
```

## Choosing between an RFC and other documents

| Need | Use |
|------|-----|
| Design a single system or feature | [Design Document](design-document-template.md) |
| Record one decision and its reasoning | [ADR](adr-template.md) |
| Change a standard, a shared platform or a cross-team contract | RFC (this template) |
| Move a system from old to new | [Migration Proposal](migration-proposal-template.md) |
| Pilot an AI capability | [AI Pilot Proposal](ai-pilot-template.md) |

## Quality checklist

| Check | Pass condition |
|-------|----------------|
| Summary stands alone | Understandable in under a minute |
| Evidence | Motivation includes data, not only opinion |
| Impact per team | Effort to comply estimated for each affected team |
| Reviewers named | Every affected team has a named reviewer |
| Decision date | Comment close and decision dates set |
| Reversibility | Cost and door classification stated |

## Related pages

- [How to Propose a Change](../how-to-propose-a-change.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
- [Technology Radar](../06-architecture-governance/technology-radar.md)
- [Templates](_index.md)
