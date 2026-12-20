---
title: Templates
labels: templates, index
status: draft
owner: TBD
---

This section holds the fill-in-ready templates that the governance process relies on. Each template is a complete document skeleton with guidance text under every heading: delete the guidance, keep the headings, and replace placeholders. Templates are designed so that a reviewer can find the same information in the same place every time, which makes silent reading and Bar Raiser review faster and fairer.

> **Tenet:** A good template removes the blank page and raises the floor. It does not replace thinking.

## In 60 seconds

- **Why it matters:** Without a template, every document hides its key facts in a different place. Reviewers waste time hunting, and gaps slip through.
- **What you do:**
    1. Find your situation in the "Which template do I need" table.
    2. Copy the template block into a new document.
    3. Replace every placeholder; delete the guidance text.
    4. Keep the headings so reviewers find things in the same place.
- **Start with:** [Template: Design Document (Narrative)](design-document-template.md) because most new work begins with a design.

## Templates in this section

| Template | Use it when | Size of the result |
|----------|-------------|--------------------|
| [Template: Design Document (Narrative)](design-document-template.md) | Proposing an R1 or R2 design for ARC review | 2 to 6 pages of narrative plus appendices |
| [Template: ADR](adr-template.md) | Recording a single architecture decision | 1 to 2 pages |
| [Template: RFC](rfc-template.md) | Proposing a change that needs broad comment: standards, shared platforms, cross-team contracts | 2 to 5 pages |
| [Template: Correction of Errors (COE)](coe-template.md) | Analyzing a Severity 1 incident or a significant near miss | 3 to 6 pages |
| [Template: Production Readiness Review (ORR)](orr-template.md) | Confirming a system is ready to launch or after major change | Checklist with evidence |
| [Template: Migration Proposal](migration-proposal-template.md) | Moving a system, data or consumers from old to new | 3 to 6 pages |
| [Template: AI Pilot Proposal](ai-pilot-template.md) | Running a bounded pilot of an AI capability | 2 to 4 pages |
| [Template: ROM Estimate](rom-estimate-template.md) | Giving a range estimate for an EWP | 1 page |
| [Template: Light Design (One Page)](light-design-template.md) | Designing a routine EWP where every part is a two-way door | 1 page |

## Which template do I need

| Situation | Template |
|-----------|----------|
| I am building something new or changing a system significantly | Design Document, then ADRs for key choices |
| I made a decision that is hard to reverse | ADR |
| I want to change a standard or something many teams share | RFC |
| Something broke and customers were affected | COE |
| I am about to launch | ORR |
| I am replacing a system | Migration Proposal, plus a Design Document for the target |
| I want to try an AI tool or capability | AI Pilot Proposal |
| I need a range estimate for an EWP | ROM Estimate |
| My change is routine and fully reversible | Light Design, not the full Design Document |

## Conventions

- Replace every `TBD` with a name, number or date before submission, or leave it as `TBD` only when the value is genuinely unknown and say how it will be obtained.
- Use the door classification and review level (R0 to R3) defined in [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).
- File the resulting decision records in the [ADR Log](../06-architecture-governance/adr-log.md).
- Submit documents following the [Design Review Process](../06-architecture-governance/design-review-process.md).
- Changes to a template are proposed through [How to Propose a Change](../how-to-propose-a-change.md).

## Related pages

- [Architecture Governance and Bar Raising](../06-architecture-governance/_index.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [Engineering Handbook](../_index.md)
