---
title: Data and Database Migration
labels: migration, data, database, dms, reconciliation
order: 5
status: draft
owner: TBD
---

Data is the heavy part of any cloud move. Code can be redeployed in minutes. Data has size, history and many readers. This page says how we copy it, keep it in step, prove it is correct, and switch to it.

Tool names here are general. Verify current capabilities, supported engines and limits against AWS documentation before you plan.

> **Tenet:** Data is not moved until it is proven equal. "The copy finished" is not evidence. "The numbers match" is.

## In 60 seconds

- **Why it matters:** A half-synced database on Monday morning, and nobody knows whether a rollback loses Saturday's orders.
- **What you do:**
    1. Write a plan: approach, data size, allowed downtime and rollback method.
    2. Rehearse a full-size copy and time it.
    3. Reconcile with counts, checksums and sampled real queries before cutover.
    4. Encrypt data in transit and at rest from the first byte.
    5. Keep the Azure copy intact and read-only until the exit gate.
- **Start with:** [Cutover, Rollback and Decommission](cutover-rollback-and-decommission.md) - the switch itself, and the way back.

## Why this matters

A team plans a weekend cutover of an order database. A test copy used a small sample and took two hours. The full production copy takes far longer, a reporting query holds a lock, and a downstream job relied on a row order that the new engine does not keep. On Sunday night they have a half-synced database and a Monday opening. Nobody knows if rolling back loses Saturday's orders.

Good data migration removes surprise. The copy is rehearsed at full size. The replication runs for days, so the final switch is small. Checks run before and after. The rollback plan covers writes on both sides. The generic rules are in the [Migration Playbook](../06-architecture-governance/migration-playbook.md); this page applies them to Azure to AWS data.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every data migration has a written plan stating the approach (one-time copy, continuous replication or rebuild), data size, allowed downtime (TBD per workload) and the rollback method. | Migration proposal review; [template](../09-templates/migration-proposal-template.md) |
| Must | A full-size rehearsal copy is run and timed before cutover, using production-like volume. The measured time sets the cutover window. | Rehearsal log with start, end and size |
| Must | Data is verified by reconciliation before cutover: row or object counts, checksums on key tables or files, and a sampled semantic comparison. The mismatch threshold is set in advance. | Reconciliation report attached to the cutover record |
| Must | Data in transit and at rest is encrypted, with keys owned in the target account, from the first byte copied. | KMS and transfer settings in IaC; Config rules |
| Must | Only the data classes approved for the target account are copied. Sensitive data is not placed in a sandbox or non-production account. | Data class tag check; Security sign-off |
| Must | The rollback plan states how writes made on AWS after cutover are returned to Azure, or states the explicit data-loss window the business accepts. | Cutover runbook; sponsor sign-off |
| Should | Continuous replication runs for at least the period set in the wave plan (TBD) before cutover, with lag monitored and alarmed. | Replication lag dashboard and alarm |
| Should | Schema, indexes, stored procedures and jobs are migrated as code and tested, not rebuilt by hand. | IaC and migration scripts in the repository |
| Should | Consumers of the data, including undocumented ones found by traffic analysis, are listed and notified before cutover. | Consumer register; [Migration Playbook](../06-architecture-governance/migration-playbook.md) |
| May | Teams may use a parallel-run comparison of query results from both stores for a short time, within the limits on the cutover page. | Comparison job output |

## How it works

### Choosing an approach

| Approach | How it works | Pick it when | Watch for |
|----------|--------------|--------------|-----------|
| One-time copy | Stop writes, copy, verify, switch | Small data, downtime accepted | Window grows with data size |
| Continuous replication | Copy once, then stream changes until cutover | Large data, short downtime needed | Lag, schema differences, long-lived credentials |
| Dual write | App writes to both stores | Rarely; only with strong need | Hard to keep consistent; failures leave stores different |
| Rebuild from source events | Replay events or logs into a new store | Event-sourced systems | Needs complete, ordered history |
| Export and import files | Dump to files, transfer, load | Analytic data, archives | File format drift, character sets |

Prefer continuous replication for large production databases. Avoid dual write unless there is no other way, and then write down how you fix a divergence.

### Tools, in general terms

AWS Database Migration Service (DMS) copies data from a source database to a target and can stream changes while the source stays live. The AWS Schema Conversion Tool helps convert schemas when the engine changes. For object data, AWS DataSync and the S3 transfer tools move files at scale. For network paths, large moves can use a private link such as AWS Direct Connect, or an offline device for very large sets. Streaming sources such as Event Hubs need a plan for consumer offsets. Verify current tool names, engine support and limits in AWS documentation. Tools help but do not replace the checks below.

Engine changes, for example SQL Server to a different engine, are refactors. They add schema, query and behaviour tests. Keep the same engine unless the benefit is clear and written in an ADR.

```diagram
title: Data migration flow
caption: One database, from first copy to cutover
stages: Plan ~ approach, size, window, rollback | Seed ~ full copy to the target | Replicate ~ stream changes, watch lag | Reconcile ~ counts, checksums, sampled queries | Cut over ~ stop writes, final sync, switch
band: Rollback path stays open until the exit gate. Decommission only after that.
cols: Encrypt end to end | Rehearse at full size | Record evidence
```

### Validation and reconciliation

Reconciliation proves that the target holds what the source holds. Use three layers.

1. **Counts.** Rows per table, objects per bucket, messages per stream window. Cheap and fast.
2. **Checksums.** Hash key columns or file contents in ranges and compare. Catches silent change.
3. **Sampled meaning.** Run real queries, such as "total orders for customer X last month", on both sides and compare the answers. Catches differences in time zones, rounding and text encoding.

Set the mismatch threshold before you start. For financial data, the threshold is usually zero. Write down who decides if a mismatch is accepted. Store the reports with the cutover record.

Known sources of mismatch: time zone handling, decimal precision, case sensitivity, null handling, character set, auto-increment values, and sort order. Test each on a sample early.

### Cutover windows

The cutover window is the time writes are paused, or the system is read-only, while the last changes are copied and traffic is switched. Measure it in the rehearsal. Add margin. Choose a time when the business can accept it, and tell consumers in advance.

Typical window steps:

1. Announce and start the freeze.
2. Stop or pause writes at the source.
3. Wait for replication lag to reach zero.
4. Run the final reconciliation.
5. Switch application connections.
6. Smoke test and watch the dashboards.
7. Decide to proceed or roll back, using the criteria set earlier.

### Rollback

Rollback for data is the hardest part. Decide before cutover which of these you will use.

| Method | Meaning | Limit |
|--------|---------|-------|
| Reverse replication | Stream AWS changes back to Azure for a period | Needs setup and extra monitoring; only while Azure copy stays alive |
| Freeze and revert | Switch back and accept loss or re-entry of writes made after cutover | Only for short windows with a business-approved loss |
| Replay from log | Re-apply post-cutover events to the old store | Needs a reliable event log |

Whichever you choose, keep the Azure data store intact and read-only until the exit gate. Deletion rules are on the [cutover page](cutover-rollback-and-decommission.md).

## Worked example

A team migrates an order database. They choose continuous replication with DMS (name verified against current docs). The rehearsal copy takes the measured time, which sets a window of that length plus margin (values TBD). Replication runs for the period in the wave plan. Reconciliation shows counts and checksums equal, and the sampled query for monthly totals matches. One mismatch appears: timestamps differ by an hour because of a time zone setting. The team fixes the setting and re-runs. On cutover night, lag reaches zero, final checks pass, traffic switches, and reverse replication keeps Azure current for the rollback period. After the rollback window closes, the exit gate is passed and Azure data is handled per the retention rules.

## Try it

1. Take one database you own. Write its size, change rate and the downtime the business accepts (use TBD if unknown and ask).
2. Pick an approach from the table and write why.
3. Write three reconciliation checks, one of each kind, that you would run before cutover.

## Anti-patterns

> **Anti-pattern:** Declaring success when the copy job says "complete".

- Rehearsing with a sample instead of full size.
- Copying sensitive data into a non-production account.
- Leaving replication credentials open after cutover.
- Relying on dual write with no repair plan.
- Deleting the Azure copy on cutover day.
- Never testing the rollback.

## Review questions

- How long did the full-size rehearsal take and how did you set the window?
- Which three checks prove equality and who accepted the threshold?
- What happens to writes made on AWS if we roll back?
- Who are the consumers, and who told them?
- Which keys and accounts own the data on AWS?

## Related pages

- [Azure to AWS Migration](_index.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
- [Migration and Modernization Patterns](../02-system-design/migration-and-modernization-patterns.md)
- [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md)
- [Cutover, Rollback and Decommission](cutover-rollback-and-decommission.md)
- [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md)
