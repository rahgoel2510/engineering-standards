---
title: Cost and FinOps During Migration
labels: migration, cost, finops, tagging, budgets
order: 9
status: draft
owner: TBD
---

During the move, we pay for two clouds at once. That is normal, but it must be visible, budgeted and short. This page says how to track dual-running cost, tag resources, set budgets, decide on commitments, and report. The core AWS cost rules are already in [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md). Here we add what is special to the migration.

No prices or budgets are stated here. All amounts are TBD.

> **Tenet:** Dual running is a planned cost with an end date. Unplanned dual running is waste.

## In 60 seconds

- **Why it matters:** Idle Azure spend can grow past the AWS spend for the same workload. A commitment bought too early cannot be undone.
- **What you do:**
    1. Tag Azure and AWS resources with wave and workload IDs from day one.
    2. Set a wave budget covering AWS, Azure and cross-cloud transfer cost.
    3. Report weekly, with the projected date Azure cost reaches zero.
    4. Right-size before buying any commitment.
    5. Treat long commitments as one-way doors needing an ADR and committee review.
- **Start with:** [Migration Governance and Reporting](migration-governance-and-reporting.md) - how the money and status get reported.

## Why this matters

A team finishes cutover and moves on. The Azure resources stay up "until someone has time". Nobody sees the cost because it sits in a shared subscription. Over several months the idle Azure spend adds up to more than the AWS spend for the same workload. Meanwhile a manager signs a large AWS commitment early, based on a guess, before workloads are right-sized. Usage ends up lower than the guess, and the commitment cannot be undone.

Both mistakes are avoidable. Track the cost per workload on both sides. Right-size before you commit.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every migrated AWS resource carries the mandatory tags from [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md) plus a `migration-wave` tag, from first deploy. | Tag compliance report; SCP or tag policy on required tags |
| Must | Azure resources of migrating workloads are tagged with the same wave and workload identifiers so both sides can be reported together. | Azure Resource Graph query for untagged resources, expected zero |
| Must | Each wave has a written budget covering AWS spend, Azure spend and cross-cloud data transfer for the planned parallel-run period. Values are TBD until set by the programme lead and FinOps lead. | Wave plan; budget records |
| Must | Each target account has an AWS budget and cost anomaly detection per [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md). | Budget and anomaly configuration in IaC |
| Must | Savings Plans, Reserved Instances and other commitments are classified as one-way doors, require an ADR and ARC review. No commitment is bought for a workload before it has run on AWS for the minimum period set by FinOps (TBD). | ADR log; commitment register |
| Must | Each wave reports weekly: Azure cost for the wave, AWS cost for the wave, transfer cost, variance to budget and projected date when Azure cost reaches zero. | Weekly migration report |
| Should | Workloads are right-sized after at least one full business cycle on AWS and before any new commitment. | Rightsizing review; FinOps report |
| Should | The programme reports unit cost per workload (cost per request, per tenant or similar) before and after migration. | Unit cost report |

## How it works

### Why dual-running cost exists

Both clouds run for the same workload during rehearsal, replication, parallel run and the rollback window. Each of these has a cost. Cross-cloud network transfer also adds cost. Knowing the size of each gives you the lever to shorten them.

```diagram
title: Where migration money goes
caption: Cost shape of one wave, over time
stages: Prepare ~ AWS landing zone and sandbox, small | Build and copy ~ AWS grows, Azure unchanged | Parallel run ~ both at full size, transfer cost | Rollback window ~ Azure kept for safety | After exit ~ Azure at zero, AWS steady
band: The goal is a short parallel run and a hard Azure shutdown date
cols: Tag both sides | Budget per wave | Weekly report | Commit late
```

### Tagging across both clouds

Use one set of tags on both clouds so you can join the data. The AWS mandatory tags are defined in [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md). Add these for the migration.

| Tag | Meaning |
|-----|---------|
| `migration-wave` | Which wave the workload belongs to |
| `migration-role` | `source` for Azure resources, `target` for AWS resources |
| `workload-id` | The ID from the migration inventory |

Azure uses tags with the same names. The Azure tag guidance is on [Azure Tagging and Cost Governance](../10-azure-cloud-enforcement/tagging-and-cost-governance.md). Check that the cost tools you use can report on tag values on both sides. Verify the current cost tool features in AWS and Azure documentation.

Untagged resources are the main reason cost reports go wrong. Check weekly and fix at once. The existing rule for ownerless resources in the AWS tagging and cost governance page applies.

### Budgets

Create a budget per wave, not just per account. A wave budget has four lines.

| Line | What it covers |
|------|----------------|
| AWS target | Run cost of the new environment during the wave |
| Azure source | Run cost of the old environment until it is off |
| Transfer | Data moved between clouds, including replication |
| One-off | Tools, training, contractor time, rehearsal environments (TBD) |

Set alert thresholds on each line. Amounts are TBD. Name the person who approves overruns. The programme lead and FinOps lead agree the first draft. The ARC sees any wave that expects to overrun.

### Commitments: two-way or one-way?

A commitment is an agreement to pay for capacity over a period in return for a lower rate, such as a Savings Plan or Reserved Instance. Terms and product options change, so verify against current AWS documentation.

| Decision | Door type | Why |
|----------|-----------|-----|
| On-demand usage | Two-way | Stop any time |
| Short, flexible commitment sized to proven usage | Closer to two-way | Smaller exposure, limited term |
| Long or large commitment | One-way | Cost is fixed regardless of what you move or retire |
| Negotiated enterprise agreement | One-way | Contract terms; Legal and Finance involved (TBD) |

Rules of thumb: start on demand. Observe usage for the period FinOps sets. Right-size. Commit only to the steady base load, never to the peak or to workloads that may still change. Record each commitment as an ADR with a revisit trigger. For the door rubric see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

Also check the Azure side. Reservations or savings agreements on Azure may tie spend for a period. Their end dates affect the exit plan and may argue for a retain decision on some workloads. The terms are TBD per contract; Finance owns the list.

### Reporting

The weekly wave report needs a few numbers and one sentence for each.

- Azure cost for the wave this week and the trend.
- AWS cost for the wave this week and the trend.
- Transfer cost.
- Variance to budget.
- The date Azure cost for the wave reaches zero, as projected today.

Share it in the weekly update and the bi-weekly project update described on [Migration Governance and Reporting](migration-governance-and-reporting.md). Flag any wave where the projected Azure-zero date has moved.

## Worked example

Wave 2 has a budget with four lines (amounts TBD). In week 3 of the parallel run, the report shows Azure cost flat, AWS cost rising and transfer cost above plan. The cause: a reporting job reads from Azure across the link every hour. The team moves the job to AWS, transfer cost falls, and the Azure-zero date holds. A manager asks about a three-year commitment. FinOps replies: the wave has been live on AWS for less than the minimum period (TBD) and has not been right-sized. The decision is deferred, and an ADR note records why.

## Try it

1. Pick your workload. List the Azure resources and AWS resources it uses and check each has the wave and workload tags.
2. Draft the four-line budget with TBD amounts and name who approves overruns.
3. Write the projected date Azure cost reaches zero and what would move it.

## Anti-patterns

> **Anti-pattern:** Buying a long commitment early to "lock in a discount".

- Azure resources left running with no one watching the cost.
- Tags that differ between clouds.
- Budgets that include only AWS spend.
- Ignoring data transfer between clouds.
- Reports without a projected end date.

## Review questions

- What does the wave cost on each cloud this week?
- When will Azure cost for this wave reach zero?
- Which commitments exist and who approved them?
- What is the cross-cloud transfer cost and what drives it?
- Which resources are untagged?

## Related pages

- [Azure to AWS Migration](_index.md)
- [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md)
- [Azure Tagging and Cost Governance](../10-azure-cloud-enforcement/tagging-and-cost-governance.md)
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Migration Governance and Reporting](migration-governance-and-reporting.md)
