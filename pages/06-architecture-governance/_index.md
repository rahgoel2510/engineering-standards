---
title: Architecture Governance and Bar Raising
labels: governance, architecture, index
status: draft
owner: TBD
---

This section describes how engineering decisions are made, reviewed and remembered at Cubic. It defines the mechanisms that let teams move fast on reversible choices and slow down deliberately on irreversible ones: a written-narrative design review run by a bi-weekly Architecture Committee (ARC), a Bar Raiser program that keeps the quality bar independent of schedule pressure, and the records (ADRs, the Technology Radar, the exception registry) that preserve the reasoning.

> **Tenet:** Mechanisms beat good intentions. Governance is a service to teams: fast where the cost of error is low, rigorous where it is high.

## How the pieces fit

```text
Decision -> Classify door -> Pick tier -> Written narrative -> Silent-read review
                                                         |
                       Bar Raiser scores rubric ---------+
                                                         v
                    Outcome + ADR filed -> Build -> ORR -> Operate -> COE if needed
                                                         |
                  Technology Radar / Standards / Exceptions updated from what we learn
```

## Pages in this section

| Page | What it covers |
|------|----------------|
| [One-Way and Two-Way Doors](one-way-and-two-way-doors.md) | How to classify decisions by reversibility, the rubric, reversal cost estimation, disagree and commit |
| [Design Review Process](design-review-process.md) | Tiers, roles, timeline, the silent-read meeting, outcomes, ARC SLA, escalation |
| [Bar Raising](bar-raising.md) | The Bar Raiser role, independence, rubric, ORR and COE bar, quarterly bar-health review |
| [ADR Log](adr-log.md) | Numbering, storage, lifecycle and the index of Architecture Decision Records |
| [Technology Radar](technology-radar.md) | Adopt, trial, assess and hold rings and how technologies move between them |
| [Migration Playbook](migration-playbook.md) | Assess, plan, dual-run, cutover and decommission, with rollback criteria |
| [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md) | How standards are proposed, approved, reviewed and retired; the exception process |

## Related pages

- [Engineering Tenets](../engineering-tenets.md)
- [How to Propose a Change](../how-to-propose-a-change.md)
- [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md)
- [Templates](../09-templates/_index.md)
- [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md)

## Standard IDs in this section

Standards in this section use the prefix `STD-GOV-NNN`. Ranges are reserved by page to make references stable.

| Range | Page |
|-------|------|
| STD-GOV-001 to 009 | One-Way and Two-Way Doors |
| STD-GOV-010 to 019 | Design Review Process |
| STD-GOV-020 to 029 | Bar Raising |
| STD-GOV-030 to 039 | ADR Log |
| STD-GOV-040 to 049 | Technology Radar |
| STD-GOV-050 to 059 | Migration Playbook |
| STD-GOV-060 to 069 | Standards Lifecycle and Exceptions |
| STD-GOV-070 to 075 | Architecture Committee (page lives in Operating Rhythm and Team Metrics) |

## Where to start

- Proposing a design: classify the door first, then use the [Design Document template](../09-templates/design-document-template.md).
- Reviewing a design: read the rubric in [Bar Raising](bar-raising.md) before the meeting.
- Making a decision that is hard to undo: write an [ADR](../09-templates/adr-template.md).
- Moving a system: start with the [Migration Playbook](migration-playbook.md).
- Need to deviate from a standard: see [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md).
