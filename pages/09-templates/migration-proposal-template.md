---
title: "Template: Migration Proposal"
labels: template, migration, cutover
status: draft
owner: TBD
---

Use this template to propose moving a system, data set or consumer population from an old implementation to a new one. It operationalizes the [Migration Playbook](../06-architecture-governance/migration-playbook.md) and is reviewed as R1 or R2 by the Architecture Committee. Copy the block below. The reviewer expects numbers for rollback, data verification and decommission, not intentions.

## In 60 seconds

- **Why it matters:** A migration without a rollback and a shutdown date drags on. You end up running two systems, paying twice, with data that no longer matches.
- **What you do:**
    1. Complete the Assess section first, including who calls your system.
    2. Pick an incremental pattern; justify any big-bang move in writing.
    3. Set rollback triggers with numbers, and rehearse the rollback.
    4. Plan data checks and a dual-run period.
    5. Set the decommission date now.
- **Start with:** [Migration Playbook](../06-architecture-governance/migration-playbook.md) for the steps this proposal puts into practice.

## How to use this template

- Complete the Assess section first; do not design before you know what exists.
- Pair this proposal with a [design document](design-document-template.md) for the target system if one does not already exist.
- Set the decommission date now. A migration without one is not approved.
- Door classification and reversal cost follow [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Azure to AWS moves

For a move of Azure workloads to AWS, also fill in the table below and follow [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md), which owns the waves, landing zone and dispositions. This template covers one proposal; the section owns the program.

| Field | What to write |
|-------|---------------|
| Workloads | Each Azure workload in this proposal |
| Disposition | Keep, move as is, change on the way, or retire (use the section's words) |
| Wave | Which migration wave (TBD where the waves are not set) |
| Landing-zone readiness | Whether the target AWS accounts and guardrails are ready |
| Cutover and rollback | Link the Cutover plan and Rollback sections below |
| Owner | TBD |

The flow below shows the order in which a migration proposal is written and carried out, from assessing what exists to decommissioning the old system; the sections of the template follow the same order.

```flow
title: Migration proposal, from assess to decommission
caption: Assess before you design, and set the decommission date up front. Click a stage for details.
stage: Assess
  icon: chart
  purpose: Record the current state, the behaviors to preserve and the consumer inventory, using log analysis of the last 90 days.
  artifact: Consumer inventory and risks
  gate: Undocumented callers have been searched for
stage: Approach
  icon: plan
  purpose: Choose an incremental pattern and justify any big-bang move in writing; sequence the waves.
  artifact: Pattern, waves and routing design
stage: Data migration
  icon: cloud
  purpose: Choose the method, test throughput at representative volume and plan reconciliation with counts, checksums and a mismatch threshold.
  gate: Reconciliation method and mismatch threshold exist
stage: Dual run
  icon: test
  purpose: Run old and new together for a planned duration, compare outputs against a parity target and include the stability window.
stage: Cutover
  icon: launch
  purpose: Ramp traffic in steps with hold times, against go and no-go criteria in numbers, with named roles and a point of no return.
  gate: Go criteria met
stage: Rollback
  icon: flag
  purpose: Numeric triggers with a decider, an action and a time to execute, rehearsed before cutover and kept open for a rollback window.
  gate: Triggers, thresholds, decider and rehearsal date are written
stage: Decommission
  icon: check
  purpose: Shut down writes, reads, compute and storage in order, archive data, remove DNS, alarms, roles, secrets and pipelines, and verify the cost reclaimed on the invoice.
  gate: A decommission date is set, within 90 days of cutover
  link: 06-architecture-governance/migration-playbook.md
```

The template below has a section for each stage.

## Template

```markdown
# Migration Proposal: <from> to <to>

Header
- Owner: TBD     Sponsor: TBD     Bar Raiser: TBD     Date: YYYY-MM-DD
- Review level: R1 / R2     Door: one-way / two-way with one-way component
- Reversal cost (migration and target): TBD engineer-weeks, TBD calendar time
- Hard deadline and its source (end of support, contract, regulation): TBD

## Summary
Two to four sentences: what moves, why now, the pattern chosen, planned
duration and the date the old system is turned off.

## Drivers and success measures
Why migrate (cost, end of support, scale, capability, risk) with a baseline and
a target for each, for example "reduce monthly cost by 40 percent" or "remove
unsupported runtime by TBD". How and when each will be measured.

## Assess
Current state: architecture sketch; functions and behaviors to preserve
(error codes, ordering, rounding, time zones); data volume, growth, schema,
quality and sensitivity; traffic profile; hidden dependencies found through
log analysis of the last 90 days.
Consumer inventory:
| Consumer | Owner | Interface | Traffic | Breaking changes? | Notified |
|----------|-------|-----------|---------|-------------------|----------|
| TBD | TBD | TBD | TBD | Yes / No | Date |
Risks identified and unknowns still to resolve.

## Approach
Pattern chosen and why (strangler fig, parallel run, shadow traffic, canary,
tenant-by-tenant, expand and contract, big-bang with justification). Sequence
of waves and what moves in each. Facade or routing design, with owner and
removal date. What is explicitly not changed (separate behavior fixes from
migration).

## Data migration
Method (snapshot plus change capture, dual-write, lazy, event replay, export
and import); throughput and expected duration at production scale (from a
test at representative volume); throttling to protect the source; idempotency;
handling of bad data; ordering and referential guarantees.
Reconciliation plan: counts and checksums per partition; semantic sample size;
acceptable mismatch threshold; who investigates differences.

## Dual-run plan
Duration and dates; what is compared; parity metrics and target (for example
99.99 percent matching outputs); cost of running both; what the stability
window must include (for example month-end).

## Cutover plan
Ramp schedule (for example 1, 5, 25, 50, 100 percent) with hold times; go and
no-go criteria in numbers; staffing and roles (commander, migration lead,
communicator); freeze windows; point of no return and extra gates before it.

## Rollback
| Trigger | Threshold | Decider | Action | Time to execute |
|---------|-----------|---------|--------|-----------------|
| Error rate | TBD | TBD | TBD | TBD |
| Latency p99 | TBD | TBD | TBD | TBD |
| Data mismatch | TBD | TBD | TBD | TBD |
Rollback rehearsal date and result. Rollback window length (for example 14 to 30 days).

## Decommission
Order of shutdown (writes, reads, compute, storage); data archive location and
retention; items to remove (DNS, alarms, IAM roles, secrets, pipelines, runbooks);
target decommission date; cost reclaimed and how it will be verified on the invoice.

## Operational plan
Dashboards and alarms for both systems during dual-run; on-call coverage and
training for the new system; runbooks; ORR date for the target system.

## Communication plan
| Audience | When | Channel | Message and owner |
|----------|------|---------|-------------------|
| Leadership | Each phase gate | TBD | TBD |
| Consumer teams | 60 and 30 days before breaking change, weekly in cutover | TBD | TBD |
| Customers | 30 and 7 days before, day of, after | TBD | TBD |
| Support | 14 days before and at cutover | TBD | TBD |

## Cost and schedule
Engineering effort; infrastructure cost for target and dual-run; savings after
decommission; schedule with milestones, dependencies and slack; what is cut if
the schedule slips.

## Risks and open questions
Top risks with likelihood, impact, mitigation and owner. Open questions with
owner and date. Long-tail items (stragglers) and how they will be tracked.

## Approval
ARC decision, date, conditions, dissent. ADR link.
```

## Review checklist

| Check | Pass condition |
|-------|----------------|
| Consumers inventoried | Log analysis done; undocumented callers searched for |
| Quantified drivers | Baseline and target exist |
| Incremental approach | Big-bang justified in writing |
| Rollback numeric | Triggers, thresholds, decider and rehearsal date |
| Data verified | Reconciliation method and mismatch threshold |
| Decommission date | Set and within 90 days of cutover |
| Communication | Notice periods defined for consumers and customers |

## Related pages

- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Template: Design Document (Narrative)](design-document-template.md)
- [Template: Production Readiness Review (ORR)](orr-template.md)
- [Templates](_index.md)
