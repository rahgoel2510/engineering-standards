---
title: Cutover, Rollback and Decommission
labels: migration, cutover, rollback, decommission
order: 8
status: draft
owner: TBD
---

Cutover is the moment traffic and data move to AWS. Rollback is the way back if it goes wrong. Decommission is switching Azure off and proving it. A wave is not finished until all three are done.

The generic rules are in the [Migration Playbook](../06-architecture-governance/migration-playbook.md). This page gives the shape of the runbook and the Azure-specific closing steps.

> **Tenet:** A migration is finished when the old system is off, the evidence is stored, and the data is deleted on schedule.

## In 60 seconds

- **Why it matters:** A Friday cutover with no rollback trigger and an absent owner can leave both clouds running, and paid for, for eight months.
- **What you do:**
    1. Write a runbook with numbered steps, owners, go criteria and rollback triggers.
    2. Name a cutover owner who can call rollback alone.
    3. Rehearse the whole runbook, including rollback, within 30 days of cutover.
    4. Set a maximum parallel-run time in the wave plan.
    5. Decommission with a checklist and store the evidence.
- **Start with:** [Cost and FinOps During Migration](cost-and-finops-during-migration.md) - the dual-running bill that follows a cutover.

## Why this matters

A team cuts over on a Friday evening. Traffic shifts, the dashboards look fine, and everyone goes home. On Monday a month-end job fails because it still reads from a table that was frozen on Azure. Nobody wrote a rollback trigger, and the owner who could decide is on leave. The team keeps both systems running "for a bit". Eight months later both are still running and paying.

A runbook with clear triggers and an owner would have caught the job in a rehearsal. A parallel-run limit would have forced a decision. A decommission date would have made someone own the end.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every cutover has a written runbook with numbered steps, owners per step, timings, go criteria, rollback criteria and a communication plan. | Runbook review before the wave; [ORR](../09-templates/orr-template.md) |
| Must | A named cutover owner has authority to call rollback without further approval. Their deputy and contact route are listed. | Runbook header; on-call roster |
| Must | The full runbook is rehearsed, including rollback, within 30 days before cutover. Findings are fixed or accepted in writing. | Rehearsal log |
| Must | Rollback triggers are numeric and written in advance, for example error rate, latency, reconciliation mismatch, or elapsed time past plan. Values are set per workload (TBD). | Runbook trigger table |
| Must | Parallel running of Azure and AWS for a workload has a planned maximum duration set in the wave plan. Extension beyond it needs ARC notification and a new date. | Wave plan; ARC register |
| Must | The Azure environment stays intact and restorable until the rollback window closes. After that it is decommissioned within the limit in the migration playbook (90 days of cutover completion, a proposed value) unless an exception is approved. | Decommission tracker; cost dashboard |
| Must | Decommission follows a checklist and produces evidence: resource list before and after, deletion logs, DNS and access removal, and cost drop. Evidence is stored with the wave record. | Evidence folder; wave exit review |
| Must | Data deletion on Azure follows the retention and legal rules for its data class. Data due for retention is archived to AWS first. Deletion is recorded with who approved it. | Retention register; Security sign-off |
| Should | Cutover happens at a low-traffic time, with staffing and support cover for the full watch period, and avoids known peak or holiday periods. | Runbook schedule; calendar check |
| Should | A short review is held within two weeks after exit and records what to change for the next wave. | Lessons log |

## How it works

The gates below are the cutover readiness checks that must be green before the switch, shown here as a run where every check has passed.

```gates
title: Cutover readiness checks
caption: Each check must pass before traffic moves; a failure stops the cutover.
gate: Runbook written | pass | Numbered steps, owners per step, timings, go criteria, rollback criteria and a communication plan.
gate: Cutover owner named | pass | The owner can call rollback without further approval, and the deputy and contact route are listed.
gate: Rehearsal done | pass | The full runbook, including rollback, was rehearsed within 30 days before cutover and the findings are fixed or accepted in writing.
gate: Rollback triggers set | pass | Numeric triggers such as error rate, latency, reconciliation mismatch or time past plan are written in advance.
gate: Parallel-run limit set | pass | The wave plan sets a maximum duration for running Azure and AWS together.
gate: Go criteria green | pass | All go criteria are met and the owner says go.
outcome: Ready. Switch in steps, watch the triggers, and roll back at once if one fires.
```

A cutover that cannot pass a gate waits; the wave exit check later requires the Azure resources to be off.

### The shape of a cutover runbook

A good runbook is plain and short enough to follow under stress. Use this shape.

```diagram
title: Cutover runbook shape
caption: Same structure for every wave
stages: Prepare ~ freeze changes, confirm health, brief the team | Go check ~ go criteria all met, owner says go | Switch ~ stop writes, final sync, move traffic in steps | Watch ~ dashboards, errors, business checks | Decide ~ proceed or roll back by the triggers
band: The cutover owner can call rollback at any step. No second approval.
cols: Rehearsed | Numeric triggers | Named owners | Comms plan
```

Each runbook includes:

1. **Header.** Workload, wave, date and time (TBD), cutover owner, deputy, contacts.
2. **Pre-checks.** Landing zone ready, data reconciled, alarms live, on-call told, rollback ready.
3. **Steps.** Number each one. Give an owner, expected time and a check that shows it worked.
4. **Go criteria.** The list that must be green before the switch.
5. **Rollback criteria.** The triggers and what rollback does step by step.
6. **Communication plan.** Who tells whom, when, through which channel. Include customers if affected.
7. **After-switch checks.** Technical and business checks, such as a test order or a login.

### Rehearsal

Rehearse like it is real. Use production-like data size and the same tooling and people. Time every step. Include the rollback. A rehearsal that skips rollback proves little. Record what broke. Fix it, then rehearse again if the fix is significant.

Rehearsals find the quiet failures: a missing firewall rule, a stale DNS name, a job that reads from the old store, a certificate that does not match. Teams are always glad they did it. Teams that skip it are not.

### Rollback triggers

A trigger is a number or a condition that means "go back". Write them before the day. Examples to adapt:

| Signal | Example trigger (values TBD) |
|--------|------------------------------|
| Error rate | Above X percent for Y minutes after the switch |
| Latency | p99 above X for Y minutes |
| Data mismatch | Reconciliation difference above the agreed threshold |
| Business check | Test order or login fails twice |
| Time | Step overruns the plan by more than X minutes |
| Dependency | A critical consumer reports failures that cannot be fixed within X minutes |

When a trigger fires, the owner rolls back. They do not debate. After rollback, the team investigates, fixes and tries again later. Rolling back is not a failure; failing to roll back when a trigger fires is.

### Parallel-run limits

Running both clouds at once is useful for a short time. It gives a safety net and lets you compare. It also doubles the cost and the confusion. Set a maximum duration per wave in advance, and a clear reason for each day of it. When the limit arrives, the choices are: finish and decommission, roll back and replan, or extend with ARC notice and a new date. "Leave it running" is not a choice.

Inside the parallel period:

- Only one side owns writes at a time. Avoid two writers unless the design handles it.
- Keep the Azure side read-only or frozen where possible.
- Track the cost of both sides weekly. See [Cost and FinOps During Migration](cost-and-finops-during-migration.md).

### Decommission

Decommission starts when the rollback window closes. Do these steps.

1. **Confirm exit criteria.** Traffic fully on AWS, data reconciled, no consumers left on Azure.
2. **Snapshot what is required.** Archive data that retention rules require, to AWS, with owners and keys in the target account.
3. **Remove access.** Close network paths and trust links from the bridge register. Remove identities and role assignments on Azure.
4. **Remove DNS.** Delete old records and endpoints once TTLs have passed.
5. **Delete resources.** Use IaC where possible. Resource locks and deletion protections need explicit removal. List resources before and after.
6. **Cancel what costs money.** Reservations, support plans and licences tied to the workload, subject to contract terms (TBD).
7. **Store evidence.** Resource lists, deletion logs, DNS and access changes, and the cost report showing the drop.
8. **Close the record.** Update the inventory and the programme report.

### Data deletion and retention

Deleting data is permanent. Do it only after the retention check. Each data class has a retention rule from the data owner and, where it applies, legal or contract needs (TBD). Archive what must be kept. Delete the rest, including backups, snapshots, logs and copies in test environments. Record who approved deletion and when. Where a legal hold exists, the data stays until the hold is lifted. Ask Security if unsure.

## Worked example

Wave 2 cuts over on a Tuesday night (date TBD). The cutover owner holds the rollback authority. The runbook has eight numbered steps and four rollback triggers. The rehearsal two weeks earlier found a missing DNS record for an internal tool; it was added. During cutover, step 5 overruns by more than the planned margin, which is a trigger, so the owner rolls back. The team finds a slow query, fixes it and tries again the next week. The second cutover succeeds. After the rollback window closes, decommission starts: archive data per retention rules, remove the link routes, delete resources, store evidence, and cut the Azure bill line for the wave.

## Try it

1. Draft the trigger table for one workload with three numeric triggers (use TBD values and ask the SRE for real ones).
2. Write the first five runbook steps with owners.
3. List what you would archive, delete and keep on Azure after exit, and who approves each.

## Anti-patterns

> **Anti-pattern:** "We will keep Azure for a few months, just in case." The just-in-case environment never gets switched off.

- A runbook that only the author understands.
- Rollback triggers like "if it looks bad".
- Cutover owner who needs a meeting to approve a rollback.
- Parallel run with no end date.
- Deleting data before checking retention.
- Closing the wave with no evidence.

## Review questions

- Who can call the rollback and have they seen the runbook?
- When was the last rehearsal and did it include rollback?
- What are the numeric triggers?
- How long may parallel running last and what is the cost per week?
- What evidence proves Azure is off for this workload?
- What data must be kept and where does it live?

## Related pages

- [Azure to AWS Migration](_index.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
- [Data and Database Migration](data-and-database-migration.md)
- [Identity and Network Migration](identity-and-network-migration.md)
- [Production Readiness Review](../01-engineering-practices/production-readiness-review.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
