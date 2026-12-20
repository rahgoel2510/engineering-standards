---
title: Migration Strategy and Waves
labels: migration, strategy, waves, disposition
order: 2
status: draft
owner: TBD
---

This page says how we decide what moves, how it moves, and in what order. A migration of many workloads cannot be run as one project. We split it into waves. Each workload gets a disposition. Each wave has a start gate and an exit gate. The decisions are recorded so that the next person can see why.

A workload here means one deployable system with one owner team, such as a service, a data store and its pipelines.

> **Tenet:** Decide the end state of every workload before moving any of them. Moving without a destination is how clouds end up doubled.

## In 60 seconds

- **Why it matters:** Without a per-workload decision, unused services get migrated and a shared database stalls the first wave.
- **What you do:**
    1. List every workload in one inventory with owner, data class and dependencies.
    2. Give each workload one disposition: rehost, replatform, refactor, retire or retain.
    3. Put workloads that share a data store in the same wave.
    4. Write entry and exit criteria; exit means Azure is off.
    5. Record each one-way decision as an ADR with a revisit trigger.
- **Start with:** [Azure to AWS Service Mapping](azure-to-aws-service-mapping.md) - what each Azure service becomes on AWS.

## Why this matters

A team has forty services on Azure. Someone proposes "move everything by year end". With no per-service decision, the team rehosts the busy ones first because they are loudest. Six of the forty were unused. Three depended on an Azure-only feature. Two shared one database. The first wave stalls on the shared database, and the date slips.

With a portfolio assessment, the six unused services are retired and never cost a migration hour. The Azure-only feature is flagged early and gets a design review. The shared database becomes one wave unit with both services in it. The date is still hard, but now it rests on facts.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every in-scope workload is listed in a single migration inventory with an owner team, data class, dependencies and a disposition. | Inventory review at each wave gate; no wave starts with a workload missing from the inventory |
| Must | Each workload has exactly one disposition from this set: rehost, replatform, refactor, retire, retain. A disposition change is recorded in the inventory with a reason and date. | Inventory change log; ARC wave review |
| Must | A workload marked retain on Azure has a written reason, a named owner and a review date, and is reported as an open item in the programme report. | Programme report section "Retained on Azure" |
| Must | Every workload is assigned to one wave. Workloads that share a data store, a queue or a release train are assigned to the same wave or to adjacent waves with a documented bridge. | Dependency map attached to the wave plan |
| Must | Each wave has written entry criteria and exit criteria, approved before the wave starts. Exit criteria include Azure resources switched off and evidence stored. | Wave plan checklist; [migration proposal](../09-templates/migration-proposal-template.md) |
| Must | The programme as a whole, and each workload cutover, is classified as a one-way door under [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md), with the door type stated in an ADR. | ADR log entry per decision; ARC register |
| Must | Each wave plan is reviewed by the ARC as Tier 1 or Tier 2 before start, per [Migration Playbook](../06-architecture-governance/migration-playbook.md). | Design-review register |
| Should | The first wave contains low-risk, low-dependency workloads chosen to test the landing zone, the pipelines and the runbook. | Wave 1 plan review |
| Should | A workload's disposition is chosen with the decision questions on this page, and the answers are stored with the inventory row. | Inventory completeness check |
| May | A team may pilot a workload before the formal wave start to learn AWS, provided the pilot has no customer data and a named end date. | Pilot note in the inventory |

## How it works

### The portfolio assessment

Start with a list. For each workload, record these fields.

| Field | Why it matters |
|-------|----------------|
| Owner team and contact | Someone must decide and be accountable |
| Business criticality | Drives rehearsal depth and cutover window |
| Data class | Drives guardrails, encryption and deletion rules |
| Dependencies in and out | Decides which workloads must move together |
| Azure services used | Feeds the [service mapping](azure-to-aws-service-mapping.md) |
| Release frequency | Slow-moving systems are cheaper to freeze for cutover |
| Known Azure-only features | Needs a design review before commitment |
| Contracts or licences tied to Azure | May force timing or a retain decision. TBD per case |

Collect the list from the owner teams, then check it against what actually runs. Billing exports, resource inventories and network flow data show systems nobody remembered. Verify tool names and exports against current Azure documentation.

### Choosing a disposition

Each disposition answers one question: how much do we change on the way?

The cards below compare the five dispositions; the strengths line says when to pick one and the limits line says the watch-out.

```compare
title: Choose the disposition for a workload
caption: Each disposition answers how much we change on the way. The default is the cheapest change that meets the date.
option: Rehost | Move as is to equivalent compute on AWS. | Pick it when: the system is stable; the date is tight; no Azure-only parts | Watch out: if everything is rehost, Azure-only parts stay hidden until cutover week
option: Replatform | Move with small changes, such as a managed database instead of one on a VM. | Pick it when: a managed service removes work with low code change | Watch out: change only what you must
option: Refactor | Change the design to fit AWS better. | Pick it when: the old design blocks the goal; an Azure-only feature has no match | Watch out: tempting and slow, so do not refactor everything
option: Retire | Switch it off and do not move it. | Pick it when: nobody uses it; another system covers it | Watch out: confirm with the owner that nobody uses it
option: Retain | Leave it on Azure for now. | Pick it when: a hard reason exists, such as a contract, with a review date | Watch out: a retain is not done; it is reported as an open item
```

Use these questions in order. Stop at the first yes.

1. Is anyone still using it? If no, retire.
2. Is there a hard reason it cannot move before the programme end date? If yes, retain with a review date.
3. Does it depend on an Azure-only feature with no workable match? If yes, refactor.
4. Would a managed AWS service remove real operating work at small change? If yes, replatform.
5. Otherwise, rehost.

The default is the cheapest change that meets the date. Refactoring everything is tempting and slow. The [application refactoring page](application-refactoring-and-cicd-port.md) says to change only what you must.

### Planning waves

A wave is a group of workloads that move in one period and share one gate. Plan waves by risk and by dependency, not by team convenience.

```diagram
title: Wave plan shape
caption: Start small, learn, then scale
stages: Wave 1 ~ pilot, low risk, few dependencies | Wave 2 ~ more teams, shared patterns proven | Wave 3 to N ~ bulk of the portfolio | Final wave ~ hardest and shared systems | Close ~ last Azure resource off
band: Each wave: entry check, move, rehearse, cut over, decommission, exit check
cols: Entry criteria | Exit criteria | Owner TBD | Dates TBD
```

Good wave rules:

- Keep waves small enough to rehearse. Wave size is TBD; the programme lead sets it after wave 1.
- Put tightly linked workloads in the same wave.
- Do not start a wave while the previous one still has an open critical rollback or an unowned Azure resource.
- Hold the hardest shared systems, such as the central identity provider and core data stores, for planned waves with their own ADR.

### Entry and exit criteria

Entry criteria say a wave may start. Exit criteria say it is done.

| Gate | Example criteria (adapt per wave) |
|------|----------------------------------|
| Entry | Landing zone readiness checklist passed. Target accounts exist. Guardrails active. Owner team trained. Dependency map approved. Rollback plan written. ARC review done. |
| Exit | Traffic fully on AWS. Data reconciled. Rollback window closed. Azure resources deleted or locked per plan. Evidence stored. Cost dashboard shows Azure spend for these workloads at zero. Lessons recorded. |

The exit gate is not "traffic moved". It is "Azure off". That wording matters. See [Cutover, Rollback and Decommission](cutover-rollback-and-decommission.md).

### Why this is a one-way door programme

A one-way door is a decision that is costly or impossible to undo. Moving a core database, retiring the Azure copy, and signing a multi-year AWS commitment are all hard to reverse. We treat the programme as one-way so that we review early and write down the revisit trigger.

Record decisions this way:

1. Write an ADR with the decision, the options, the door type and the revisit trigger. See the [ADR log](../06-architecture-governance/adr-log.md).
2. Estimate the reversal cost in engineer-weeks and calendar time.
3. Get the ARC to review any one-way decision before work starts.
4. Link the ADR from the wave plan and the inventory row.

Many small steps inside a wave are two-way: a test copy of data, a pilot, a second route. Only the final cutover and the Azure switch-off are one-way. Keep it that way as long as possible.

## Worked example

Wave 2 holds an orders API, a reporting job and a shared SQL database. The inventory shows the reporting job has had no users for ten months. The owner confirms it. It is retired and removed from the wave. The orders API has no Azure-only feature, so it is replatformed: same code, managed container service and a managed database on AWS. The wave plan names the owner, the dates (TBD), and the exit criteria. The ARC reviews it as Tier 2. An ADR records the database engine choice as a one-way door with a revisit trigger.

## Try it

1. Pick one workload your team owns. Fill in the inventory fields above.
2. Walk the five questions and write down the disposition and the reason.
3. List its dependencies and decide which wave it belongs in. Ask the programme lead to check.

## Anti-patterns

> **Anti-pattern:** "Everything is rehost." It hides the Azure-only parts until cutover week.

- Counting a retain as done.
- Waves with no exit criteria.
- Choosing the wave by team preference instead of dependency.
- Starting a one-way step with no ADR.
- Splitting workloads that share a database across waves with no bridge.

## Review questions

- Which disposition did you choose and what was the alternative?
- Which other workloads must move with this one?
- What is the exit check that proves Azure is off?
- Which decision here is a one-way door and where is its ADR?
- What would make us retire this instead of moving it?

## Related pages

- [Azure to AWS Migration](_index.md)
- [Azure to AWS Service Mapping](azure-to-aws-service-mapping.md)
- [Migration and Modernization Patterns](../02-system-design/migration-and-modernization-patterns.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [ADR Log](../06-architecture-governance/adr-log.md)
