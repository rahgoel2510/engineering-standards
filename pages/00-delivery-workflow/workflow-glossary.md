---
title: Delivery Workflow Glossary
labels: delivery-workflow, glossary
order: 11
status: draft
owner: TBD
---

This glossary explains every term used in the delivery workflow in plain words. It keeps the names exactly as Cubic CTS uses them. Where the long form of a short name has not been confirmed, this page says so instead of guessing. The "To confirm" list at the end collects every open question.

> **Tenet:** If two people use one word for two things, the process has a hole. Define the word once, here.

## In 60 seconds

- **Why it matters:** A new engineer hears EWR, EWP, ROM, UMB and PI in one meeting. Without a glossary, they spend a month guessing.
- **What you do:**
    1. Scan the terms table once, before reading other workflow pages.
    2. Check any short name you meet against the table.
    3. Write short names as they appear; never add your own expansion.
    4. Check the "To confirm" list for open questions.
- **Start with:** [Delivery Workflow: From PI to Production](_index.md) to see the whole flow these terms describe.

## Why this matters

A new engineer joins in CY26 Q4. In their first week they hear "EWR", "EWP", "ROM", "UMB" and "PI" in one meeting. Nobody explains. They nod, and spend a month guessing. A one-page glossary shortens that month to an afternoon.

It also protects the process. When "ready" means one thing to the Program team and another to engineering, work stalls at the handoff.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Pages, templates and work items in the delivery flow use the terms in this glossary with the meanings given here. | Reviewer check on pull requests that change pages in this section |
| Must | A short name whose long form is not confirmed is written as the short name only. Nobody adds an expansion without a confirmed source. | Review check; the "To confirm" list in this page |
| Should | New hires are pointed to this page in their first week. | Onboarding checklist item (owner TBD) |

## Terms

| Term | Plain meaning | Where it is used |
|------|---------------|------------------|
| CYyy Qn | A quarter name. CY26 Q4 is calendar year 26, quarter 4. | [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) |
| PI | The quarterly planning and delivery period. PI planning happens once each quarter. | [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) |
| PI planning | The once-per-quarter session where teams agree what they will build. The exact agenda is TBD. | [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) |
| EWR | An engineering work item that comes from the Program team. | [EWR Intake and Triage](ewr-intake-and-triage.md) |
| EWP | An engineering work plan. Each EWR is broken down into one. | [EWP: Engineering Work Plan](ewp-engineering-work-plan.md) |
| Program team | The team that sends EWRs to engineering. | [Roles and Responsibilities](roles-and-responsibilities.md) |
| SA | A role that decomposes requirements and shapes the design in the EWP. | [EWP: Engineering Work Plan](ewp-engineering-work-plan.md) |
| SE | A role that works with the SA on decomposition, design and estimates. | [EWP: Engineering Work Plan](ewp-engineering-work-plan.md) |
| Design document | A short written plan of what will be built and why. | [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md) |
| Boilerplate estimate | A quick, standard-shaped estimate. The exact format is TBD. | [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md) |
| ROM estimate | A ballpark estimate (rough order of magnitude): a range of effort, with assumptions and a confidence level. | [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md) |
| Capability | A home for related engineering work. UMB is one. | [Capabilities and Work Items](capabilities-and-work-items.md) |
| UMB | A capability under which engineering work can start. | [Capabilities and Work Items](capabilities-and-work-items.md) |
| Work item | A piece of work with a visible result, inside a capability. | [Capabilities and Work Items](capabilities-and-work-items.md) |
| Task | A step inside a work item. | [Capabilities and Work Items](capabilities-and-work-items.md) |
| Definition of ready | The checklist that says work can start. | [EWR Intake and Triage](ewr-intake-and-triage.md) |
| Definition of done | The checklist that says work is finished. | [Capabilities and Work Items](capabilities-and-work-items.md) |
| One-way door | A decision that is costly or impossible to undo. | [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md) |
| Two-way door | A decision that can be undone cheaply. | [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md) |
| ARC | The Architecture Committee. It reviews designs with one-way doors. | [Architecture Committee](../08-operating-rhythm-and-metrics/architecture-committee.md) |
| Bar Raiser | A trained reviewer who checks a design against the quality bar. | [Bar Raising](../06-architecture-governance/bar-raising.md) |
| Gate | A check that must pass before work moves on. | [Build and Quality Gates](build-and-quality-gates.md) |
| Evidence | A link to proof that a gate passed. | [Build and Quality Gates](build-and-quality-gates.md) |
| Validation | Proving last quarter's build is safe and ready to launch. | [Validation and Launch Readiness](validation-and-launch-readiness.md) |
| Production readiness review | A check that the team can run what it built. | [Production Readiness Review](../01-engineering-practices/production-readiness-review.md) |
| Staged rollout | Releasing to a small share of users first, then widening. | [Validation and Launch Readiness](validation-and-launch-readiness.md) |
| Rollback | Returning to the previous version after a bad release. | [Validation and Launch Readiness](validation-and-launch-readiness.md) |
| Carry-over | Committed work that did not finish in the quarter. | [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) |
| TPM | A role that keeps the plan, dates, dependencies and risks visible. | [Roles and Responsibilities](roles-and-responsibilities.md) |
| SRE | A role that owns operational readiness and rollout safety. | [Roles and Responsibilities](roles-and-responsibilities.md) |
| AWS Kiro | The AI-first development tool the company plans to use heavily. | [AI-SDLC](../07-ai-engineering/ai-sdlc.md) |
| GitHub Copilot | An AI coding assistant in use today. | [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md) |

## Plain-word explanations

### The safe agile way

Build in one quarter. Validate in the next. Launch when evidence says yes. At any time in a quarter, three streams run together: prove last quarter, build next quarter, and hold PI planning.

### How the pieces nest

An EWR is a request. An EWP is the plan for it. A capability is where the work lives. Work items and tasks are the steps. Pull requests carry the code. A release carries it to users. Each link is recorded.

### Cloud and AI direction

The company is moving from Azure to AWS. Plans should target AWS unless an approved exception says otherwise. The company also wants an AI-first way of working. AWS Kiro is the planned main tool. GitHub Copilot is in use today. People stay accountable for every output.

## To confirm

These items are unknown today. They are marked TBD across the section. The Program team and engineering leads should settle them before this section leaves draft.

| # | Question | Where it appears | Suggested owner |
|---|----------|------------------|-----------------|
| 1 | What do the letters EWR expand to? | All pages | TBD: confirm with the Program team |
| 2 | What do the letters EWP expand to? Confirmed as "engineering work plan"; check the exact wording. | EWP page | TBD: confirm with the Program team |
| 3 | What do the letters SA and SE expand to? | Roles, EWP pages | TBD: confirm with the Program team |
| 4 | What does UMB stand for, and which other capabilities exist? | Capabilities page | TBD: confirm with the Program team |
| 5 | What is the exact agenda and format of PI planning? | Quarterly cadence | TBD: confirm with the Program team |
| 6 | Who signs off the plan review, the design, and the go-live decision? | EWP, validation, roles | TBD: confirm with the Program team and engineering leads |
| 7 | What is the EWR priority scale and who owns tie-breaks? | EWR intake | TBD: confirm with the Program team |
| 8 | What is the format of a boilerplate estimate? | Design and ROM | TBD: confirm with SAs and SEs |
| 9 | Which tool holds EWRs, EWPs and work items, and which fields can it link? | All pages | TBD: confirm with the TPM |
| 10 | What size or risk cut-offs trigger a Bar Raiser or a full readiness review? | Design and ROM, validation | TBD: confirm with ARC and SRE |
| 11 | Are new capabilities allowed, and who approves them? | Capabilities page | TBD: confirm with the Program team |
| 12 | Which illustrative defaults (5-day work items, 5-day triage, buffer share, overhead share) should become real standards? | Several pages | TBD: confirm with engineering leads |
| 13 | What does TPM expand to at Cubic CTS? | Roles page | TBD: confirm with the Program team |
| 14 | Who owns this section of the handbook? | All pages | TBD |

## Try it

1. Read a recent EWR or plan from your team.
2. Underline every short name. Check each against this page.
3. Add any missing term to the "To confirm" list through a change proposal. See [How to Propose a Change](../how-to-propose-a-change.md).

## Anti-patterns

> **Anti-pattern:** Writing "EWR (Engineering Work Request)" in a slide because it sounds right, and having it copied into ten more documents.

- Mixing "quarter" and "PI" as if they were different things.
- Using "done" to mean merged in one team and live in another.
- Defining terms in side chats and not here.
- Leaving a term out of the glossary because "everyone knows it".

## Review questions

- Which term in this section would confuse a new hire most?
- Which entry on the "To confirm" list blocks the most work?
- Who will answer each open question, and by when?
- Does any page in this section use a term not listed here?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [Roles and Responsibilities](roles-and-responsibilities.md)
- [EWR Intake and Triage](ewr-intake-and-triage.md)
- [Engineering Tenets](../engineering-tenets.md)
- [How to Propose a Change](../how-to-propose-a-change.md)
