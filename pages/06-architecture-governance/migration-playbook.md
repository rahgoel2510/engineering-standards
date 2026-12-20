---
title: Migration Playbook
labels: governance, migration, cutover
status: draft
owner: TBD
---

Migrations move live systems, data and customers from an old thing to a new thing without breaking anything. They are rarely glamorous and frequently the riskiest work a team does, because the old system has undocumented behavior, the data is bigger and dirtier than anyone thinks, and the schedule is usually fixed by an end-of-support date. This playbook defines five phases (assess, plan, dual-run, cutover, decommission), the patterns that reduce risk, rollback criteria, data migration approaches and the communication plan.

> **Tenet:** A migration is not done until the old system is turned off. Dual-running forever is the most expensive way to fail.

## In 60 seconds

- **Why it matters:** A test on a small sample hides the real copy time. With no rollback path, the team can stay degraded for days.
- **What you do:**
    1. Get an approved migration proposal and review it as R1 or R2.
    2. Write go and rollback criteria in numbers, with a named decider.
    3. Verify data with counts, checksums and sampled comparison.
    4. Rehearse rollback within 30 days before cutover.
    5. Remove the old system within 90 days of cutover.
- **Start with:** [Template: Migration Proposal](../09-templates/migration-proposal-template.md), to plan the five phases.

## Why this matters

A team plans a weekend cutover of an order database to a new engine. The test migration used a 5 percent sample; the production copy takes 31 hours instead of 6, a long-running report holds a lock, and a downstream consumer relied on an implicit ordering the new engine does not preserve. The team has no rollback because writes to the new database began at hour 2. They spend four days in a degraded state. Every one of these was predictable: scale test, dependency inventory, rollback criteria and a reversible write path.

Migrations are also governance events. Most are one-way doors during part of their lifetime, so they enter the ARC as R1 or R2 with the [Migration Proposal template](../09-templates/migration-proposal-template.md).

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every migration affecting customer-facing behavior, data stores, or more than one team has an approved migration proposal and is reviewed as R1 or R2. | Design-review register; project intake |
| Must | Cutover plans define quantitative go and rollback criteria before the cutover begins, and a named owner with authority to roll back. | Migration proposal review; Bar Raiser check |
| Must | Data migrations are verified by reconciliation (counts, checksums and sampled semantic comparison) with an agreed mismatch threshold before cutover. | Reconciliation report attached to the cutover record |
| Must | Rollback is rehearsed at production scale or an approved equivalent, within 30 days before cutover. | Rehearsal log; ORR gate |
| Should | Migrations proceed incrementally (per tenant, per percentage of traffic, per cell) and never as a single big-bang cutover unless justified in the proposal. | Proposal review |
| Must | A decommission date is set in the proposal; the old system is removed within 90 days of cutover completion unless an exception is approved. | Decommission tracker; cost dashboard |
| Should | Consumers are inventoried (including undocumented ones, via traffic analysis) before the plan is approved, and each is notified at least 30 days before any breaking change. | Consumer register; communication log |
| Should | Dual-run cost and duration are budgeted in the proposal; extension beyond plan requires ARC notification. | Cost dashboard; ARC register |

## How it works

### The five phases

```diagram
caption: Inventory + risk + scale | Design + rollback criteria | Old + new in parallel | Shift 100% and observe | Remove old, reclaim cost, archive data
stages: Assess | Plan | Dual-run | Cutover | Decommission
```

| Phase | Purpose | Exit criteria | Typical share of effort |
|-------|---------|---------------|------------------------|
| Assess | Understand what exists: functions, data volume, consumers, hidden behavior, risks, cost | Inventory complete; reversibility estimate; decision to proceed documented in an ADR | 10 to 15 percent |
| Plan | Choose pattern, design rollback, define metrics, write communication plan, estimate cost and schedule | Approved migration proposal; ARC decision; rollback criteria agreed | 15 to 20 percent |
| Dual-run | Operate old and new together; build confidence; migrate data and traffic incrementally | Parity metrics within thresholds for the agreed period (for example 2 weeks) | 40 to 50 percent |
| Cutover | Move authority to the new system; observe closely | 100 percent traffic on new; stability window passed (typically 7 to 14 days) | 5 to 10 percent |
| Decommission | Turn off old system, delete or archive data, remove code and alarms | Old system off; costs reclaimed; documentation updated | 10 to 15 percent |

### Assess

- **Inventory functions and consumers.** Read code, but also analyze traffic logs for the last 90 days to find undocumented consumers.
- **Characterize data.** Size, growth rate, schema, quality, retention, sensitivity, ordering and referential constraints.
- **Quantify drivers.** The reason for the migration (cost, end of support, scale, capability) with a number, so success can be measured.
- **Estimate reversibility.** Use the method in [One-Way and Two-Way Doors](one-way-and-two-way-doors.md) for both the migration itself and the target system.
- **Identify behaviors to preserve.** Error codes, ordering, rounding, time zones, idempotency, rate limits.

### Plan: choosing a pattern

| Pattern | How it works | Use when | Avoid when | Failure modes |
|---------|--------------|----------|------------|---------------|
| Strangler fig | Route slices of functionality (by route, tenant or feature) to the new system through a facade; old system shrinks until removable | Replacing a large monolith or service incrementally | Functions are tightly entangled and cannot be separated | Facade becomes a permanent bottleneck; the last 10 percent never migrates |
| Parallel run | Both systems process the same real inputs; outputs compared; only the old system's output is used | High correctness need (billing, ledgers) | Side effects cannot be suppressed or deduplicated | Comparison noise hides real defects; double cost |
| Shadow traffic | Copy production requests to the new system, discard its responses | Validating performance and behavior of read paths | Requests have side effects or privacy limits on copying | Shadow load affects production; stale data produces false diffs |
| Canary or percentage rollout | Route 1, 5, 25, 50, 100 percent of traffic to new system | Stateless or well-isolated services | Data is not yet in the new system | Insufficient sample at low percentages for rare paths |
| Tenant-by-tenant | Migrate customers in waves, starting with internal or low-risk tenants | Multi-tenant systems with clean tenant isolation | Cross-tenant dependencies | Largest tenants left to the end; schedule slips |
| Big-bang cutover | Switch everything in a single window | Small systems, small data, tolerable downtime | Anything customer-facing and large | No gradual learning; hard rollback |
| Expand and contract (schema) | Add new structure, dual-write, backfill, switch reads, remove old structure | Changing database schema or API contracts | Writers cannot be dual-written atomically | Divergence between old and new writes |

### Data migration patterns

| Approach | Use when | Avoid when | Notes |
|----------|----------|------------|-------|
| Bulk snapshot then catch-up (CDC) | Large data, low tolerance for downtime | No change-data-capture available | Snapshot, replay changes, verify lag near zero, then switch; for AWS, AWS Database Migration Service is an example implementation |
| Dual-write with backfill | Application controls writes | Writes cannot be atomic across systems | Risk of divergence; reconcile continuously |
| Read-through or lazy migration | Large, cold data with sparse access | Need all data in new system by a deadline | Migrate on first access; sweep the remainder in background |
| Event replay | Source of truth is an event log | Events are lossy or not retained | Rebuild state from history; validates the log |
| Offline export and import | Small data, scheduled downtime acceptable | Customer-facing and large | Simplest; downtime proportional to data |

Data migration standards:

- Migrate in repeatable, idempotent batches that can be re-run without side effects.
- Throttle to protect the source (for example no more than 20 percent of read capacity).
- Reconcile at three levels: row counts per partition, checksums per partition, and semantic sampling of at least 1 percent of records (or all records for financial data).
- Define an acceptable mismatch threshold (zero for ledgers, TBD otherwise) and a procedure for investigating differences.
- Keep the source authoritative until cutover; keep it consistent after cutover for the rollback window.

### Dual-run

During dual-run, the old system remains authoritative and the new system proves itself.

- Metrics: parity rate of outputs, latency percentiles, error rates, resource utilization, cost per unit.
- Parity target before cutover: for example 99.99 percent of compared outputs match with all remaining differences explained.
- Stability window: at least 2 weeks including one full business cycle (month-end for finance systems).
- Budget cost explicitly; dual-run costs are the price of confidence and should be time-boxed.

### Rollback criteria

Agree rollback criteria in advance, in numbers, and name the person who decides.

| Trigger | Example threshold (set in the proposal) | Action |
|---------|------------------------------------------|--------|
| Error rate | Above baseline by 0.5 percentage points for 10 minutes | Stop ramp; roll back if not resolved in 30 minutes |
| Latency | p99 above 1.5x baseline for 15 minutes | Stop ramp; investigate; roll back at 30 minutes |
| Data mismatch | Any mismatch in a ledger-class field; more than TBD percent otherwise | Stop; reconcile; roll back if not explained |
| Customer impact | Any Severity 1 or 2 customer-impacting incident attributed to the migration | Roll back immediately |
| Capacity | Saturation above 80 percent on new system | Stop ramp; add capacity |
| Dependency failure | A critical dependent team reports breakage | Pause; fix; roll back if unresolved |

Rollback must remain feasible for the rollback window (typically 14 to 30 days). If writes to the new system make rollback impossible (a point of no return), name that point explicitly in the cutover plan and require additional go-criteria before crossing it.

### Cutover

```text
T-7d   Go/no-go review 1: parity metrics, rollback rehearsal evidence, staffing
T-1d   Go/no-go review 2: freeze, comms sent, war room set up
T0     Ramp (1 -> 5 -> 25 -> 50 -> 100 percent), with hold at each step (30-60 min)
T+1h   Verify metrics, spot-check business results
T+1d   Stability review; confirm no data drift
T+7d   Exit review; decide on decommission start
T+14d  End of rollback window (or as set in the proposal)
```

Staff the cutover with a named incident commander, the migration lead, on-call engineers from both systems and a communicator.

### Decommission

- Turn off writes first, then reads, then compute, then storage, in stages with a final backup.
- Archive data required by retention policy in a documented location with access controls.
- Remove DNS, alarms, dashboards, secrets, IAM roles, pipelines and runbooks that point to the old system.
- Confirm costs fell: the invoice, not the plan, is the measure.
- Update the [ADR Log](adr-log.md), Technology Radar entry (move to Hold, then retired) and documentation.

### Communication plan

| Audience | When | Channel (TBD) | Content |
|----------|------|---------------|---------|
| Engineering leadership | At proposal and each phase gate | ARC and status report | Risk, schedule, cost, decisions needed |
| Consumer teams | 60 days before changes; 30 days before breaking changes; weekly during cutover | Direct notification, migration channel | What changes, what they must do, dates, support contact |
| Customers (if impacted) | 30 days before, 7 days before, day of, after | Release notes, status page, account managers | Benefit, timing, any action, support path |
| Support and operations | 14 days before and at cutover | Briefing and runbook | Known issues, symptoms, rollback signals |
| On-call engineers | Before cutover | Handover session | Dashboards, alarms, escalation |
| Whole organization | After decommission | Engineering update | What was done, lessons learned |

## Trade-offs and decisions

| Decision | Option A | Option B | Guidance |
|----------|----------|----------|----------|
| Speed vs safety | Big-bang | Incremental | Incremental unless the system is small and downtime acceptable |
| Dual-run length | Short (days) | Long (months) | Long enough to cover a full business cycle; time-boxed |
| Build facade | Yes, strangler | No, direct | Yes when many consumers; the facade is temporary and has an owner |
| Migrate data first or traffic first | Data first (backfill then switch) | Traffic first (lazy) | Data first for correctness-critical, lazy for cold data |
| Fix defects during migration | Fix as you go | Migrate bug-for-bug, fix later | Bug-for-bug unless the defect is blocking; separate changes reduce risk |
| Freeze features | Freeze source | Keep shipping | Freeze schema and contracts; features by exception |

## Anti-patterns

> **Anti-pattern:** The eternal dual-run. The new system launches, the old remains "just in case", and two systems are run, patched and paid for indefinitely.

- **No rollback.** The plan assumes success. Rehearse rollback before the first customer moves.
- **Estimating from samples.** Production data volume and shape always differ from test.
- **Big-bang because the date is fixed.** A date is a constraint; it does not make a risky plan safe.
- **Hidden consumers.** Cutting over without checking logs for undocumented callers.
- **Scope creep.** Re-architecting while migrating. Separate the work.
- **Ending at 95 percent.** The last tenants, reports and batch jobs linger; track the long tail explicitly.
- **Reconciliation by trust.** Declaring data correct because the job exited zero.

## Worked example

Migrating the order-history read API (Service Epsilon, TBD) from a legacy database to a new store, 1.2 billion rows, 800 requests per second at peak.

1. **Assess.** Log analysis finds 11 consumers; 2 undocumented. A data scan shows 0.3 percent of rows with malformed timestamps. The driver: end of support in TBD, plus a 40 percent cost reduction target.
2. **Plan.** Strangler fig behind an existing API gateway route. Bulk snapshot plus change-data-capture; shadow traffic for reads; tenant-by-tenant cutover starting with internal tenants. Rollback criteria: error rate above 0.5 points for 10 minutes, p99 above 1.5x, any checksum mismatch in order totals. Decommission date: cutover plus 60 days.
3. **Dual-run (6 weeks).** Shadow reads compared at 100 percent for 2 weeks, then 10 percent. Parity reaches 99.995 percent; the remaining differences trace to the malformed timestamps and are normalized. Rollback rehearsed twice.
4. **Cutover.** Internal tenants, then 5, 25, 50, 100 percent over 3 weeks, holding 24 hours between steps. One rollback of the 25 percent step after p99 hit 1.7x baseline; a missing index is fixed and the step repeats.
5. **Decommission.** Writes stopped at week 2 post-cutover, final snapshot archived, cluster terminated at day 50, alarms and roles removed. Invoice confirms a 43 percent reduction.

## Review questions a Bar Raiser will ask

- What is the measurable reason for this migration, and how will we know it succeeded?
- Who are all the consumers, including ones we did not know about, and have they been told?
- What are the rollback triggers in numbers, who decides, and when did you last rehearse?
- What is the point of no return, and what extra evidence is required before crossing it?
- How was the data verified, and what mismatch rate is acceptable?
- What is the dual-run budget and end date, and when does the old system turn off?
- What happens to the long tail of stragglers?

## Related pages

- [One-Way and Two-Way Doors](one-way-and-two-way-doors.md)
- [Design Review Process](design-review-process.md)
- [Technology Radar](technology-radar.md)
- [ADR Log](adr-log.md)
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md)
- [Template: Migration Proposal](../09-templates/migration-proposal-template.md)
