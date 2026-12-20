---
title: Architecture Governance and Bar Raising
labels: governance, architecture, index
status: draft
owner: TBD
---

This section describes how engineering decisions are made, reviewed and remembered at Cubic. It defines the mechanisms that let teams move fast on reversible choices and slow down deliberately on irreversible ones: a written-narrative design review run by a bi-weekly Architecture Committee (ARC), a Bar Raiser program that keeps the quality bar independent of schedule pressure, and the records (ADRs, the Technology Radar, the exception registry) that preserve the reasoning.

> **Tenet:** Mechanisms beat good intentions. Governance is a service to teams: fast where the cost of error is low, rigorous where it is high.

## In 60 seconds

- **Why it matters:** Without clear rules, teams re-argue old choices or lose weeks on small ones. Safe choices get slowed. Hard-to-undo choices slip through unchecked.
- **What you do:**
    1. Classify the decision first: easy to reverse, or hard to undo.
    2. Write a narrative design document for the Architecture Committee (ARC) to read.
    3. Let a Bar Raiser (an independent reviewer from another team) score it.
    4. File an Architecture Decision Record (ADR) for the outcome.
    5. Pass the Production Readiness Review (ORR) before launch; run a Correction of Errors (COE) review after a serious incident.
- **Start with:** [One-Way and Two-Way Doors](one-way-and-two-way-doors.md), because the door type sets how much review you need.

## How the pieces fit

```text
Decision -> Classify door -> Pick review level -> Written narrative -> Silent-read review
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
| [Design Review Process](design-review-process.md) | Review levels (R0 to R3), roles, timeline, the silent-read meeting, outcomes, ARC SLA, escalation |
| [Bar Raising](bar-raising.md) | The Bar Raiser role, independence, rubric, ORR and COE bar, quarterly bar-health review |
| [Bar Raiser Program Charter](bar-raiser-program-charter.md) | The standing group of role-model engineers: purpose, selection, term, conflicts, calibration, annual review |
| [Bar Raiser Interview Loop](bar-raiser-interview-loop.md) | Final-round interviews: competencies, question banks, 1 to 4 rubric, debrief, fairness, AI-tool rules |
| [Bar Raiser Practice Audits](bar-raiser-practice-audits.md) | Quarterly practice audit of a team: checklist, ratings, findings report, rollout |
| [ADR Log](adr-log.md) | Numbering, storage, lifecycle and the index of Architecture Decision Records |
| [Technology Radar](technology-radar.md) | Adopt, trial, assess and hold rings and how technologies move between them |
| [Migration Playbook](migration-playbook.md) | Assess, plan, dual-run, cutover and decommission, with rollback criteria |
| [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md) | How standards are proposed, approved, reviewed and retired; the exception process |

## Scales that look alike

Several scales in this handbook use small numbers. Each has one owner page and one label, so they are not mixed up.

| Scale | Label | What it measures | Owner page |
|-------|-------|------------------|------------|
| Review level | R0 to R3 (older pages say "Tier") | How deep a design review goes | [Design Review Process](design-review-process.md) |
| Service tier | Tier 0 to 3 | How critical a running service is | [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md) |
| Design rubric score | 1 to 5 per dimension | Quality of one design | [Bar Raising](bar-raising.md) |
| Practice audit rating | 1 to 4 | Where a team stands on one area | [Bar Raiser Practice Audits](bar-raiser-practice-audits.md) |
| Interview score | 1 to 4 per competency | A candidate on one competency | [Bar Raiser Interview Loop](bar-raiser-interview-loop.md) |
| AI maturity stage | M1 to M3 | How far a team has adopted AI | [AI-SDLC](../07-ai-engineering/ai-sdlc.md) |
| Agent autonomy level | A1 to A3 | What an agent may do alone | [AI Agent Operating Model](../07-ai-engineering/ai-agent-operating-model.md) |
| Tool approval path | P0 to P3 | What a tool call needs before it runs | [Agent and Tool Guardrails](../07-ai-engineering/agent-and-tool-guardrails.md) |

## Related pages

- [Engineering Tenets](../engineering-tenets.md)
- [How to Propose a Change](../how-to-propose-a-change.md)
- [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md)
- [Templates](../09-templates/_index.md)
- [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md)

## Rules in this section

Each page lists its own rules by level.

| Rules | Page |
|-------|------|
| 7 rules | One-Way and Two-Way Doors |
| 10 rules | Design Review Process |
| 9 rules | Bar Raising |
| 8 rules | ADR Log |
| 7 rules | Technology Radar |
| 8 rules | Migration Playbook |
| 8 rules | Standards Lifecycle and Exceptions |
| 6 rules | Architecture Committee (page lives in Operating Rhythm and Team Metrics) |
| 8 rules | Bar Raiser Program Charter |
| 7 rules | Bar Raiser Interview Loop |
| 7 rules | Bar Raiser Practice Audits |

## Where to start

- Proposing a design: classify the door first, then use the [Design Document template](../09-templates/design-document-template.md).
- Reviewing a design: read the rubric in [Bar Raising](bar-raising.md) before the meeting.
- Making a decision that is hard to undo: write an [ADR](../09-templates/adr-template.md).
- Moving a system: start with the [Migration Playbook](migration-playbook.md).
- Need to deviate from a standard: see [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md).
