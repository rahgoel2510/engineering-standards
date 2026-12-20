---
title: Migration Governance and Reporting
labels: migration, governance, arc, reporting, exceptions
order: 10
status: draft
owner: TBD
---

A programme this size needs a steady loop of review, decision and report. This page says how the Architecture Review Committee (ARC) and Bar Raisers are used, how decisions are recorded as ADRs, how each wave shows a red, amber or green status, which reports feed the existing weekly and bi-weekly rhythm, and how exceptions are handled while two clouds coexist.

The review bodies and templates already exist. We reuse them and do not invent new ones.

> **Tenet:** Governance should make problems visible early and decisions fast. If it only adds meetings, we have built it wrong.

## In 60 seconds

- **Why it matters:** Without a steady loop, a wave slips unseen and a quick exception to a rule stays forever.
- **What you do:**
    1. Send each wave plan to the Architecture Review Committee (ARC) before it starts.
    2. Get an outside Bar Raiser on every Tier 1 migration design.
    3. Record each one-way decision as an ADR with a revisit trigger.
    4. Set Red, Amber or Green weekly, with one sentence of reason.
    5. File migration exceptions normally; migration earns no longer duration.
- **Start with:** [Migration Strategy and Waves](migration-strategy-and-waves.md) - what the governance loop is steering.

## Why this matters

A programme runs for many months. Without a regular loop, small issues grow. A wave slips a week, then three, and nobody says so until the date is gone. A team gets a quick exception to a guardrail for a migration deadline and the exception stays forever. Two teams make opposite choices for the same service and the ARC finds out in an incident.

A weekly status with clear definitions makes slippage visible while it is small. An exception register makes coexistence shortcuts temporary. ADRs let the next team reuse a good answer instead of arguing again.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each wave plan is reviewed by the ARC before start, using the [Migration Proposal Template](../09-templates/migration-proposal-template.md). The ARC outcome is recorded in the design-review register. | Design-review register; wave plan |
| Must | At least one Bar Raiser from outside the owning team reviews each Tier 1 migration design, per [Bar Raising](../06-architecture-governance/bar-raising.md). | Review record |
| Must | Each one-way decision in the programme is recorded as an ADR with options, door type, reversal cost and revisit trigger, using the [ADR template](../09-templates/adr-template.md). | ADR log; ARC register |
| Must | Every wave has a status of Red, Amber or Green using the definitions on this page, updated at least weekly by the wave owner. | Programme dashboard timestamp |
| Must | Migration status feeds the [Weekly Status Report](../08-operating-rhythm-and-metrics/weekly-status-report.md) and the [Bi-Weekly Project Update](../08-operating-rhythm-and-metrics/biweekly-project-update.md), and is reviewed in the [Weekly Business Review](../08-operating-rhythm-and-metrics/weekly-business-review.md) as the programme lead decides. | Report archive |
| Must | Exceptions during coexistence follow the [Cloud Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md) and, for Azure, the [Azure Exceptions Process](../10-azure-cloud-enforcement/exceptions-process.md). Migration is not a reason for a longer duration or lighter approval. | Exception registry sample each quarter |
| Should | Exceptions raised for migration reasons carry a `migration-wave` label so the programme can see how many exist, how old they are and when they expire. | Registry query by label |
| Should | After each wave, the programme records lessons and updates the standards, templates or paved road. Changes follow [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md). | Lessons log; standards change records |

## How it works

### The review loop

```diagram
title: Governance loop per wave
caption: The same loop for each wave
stages: Propose ~ wave plan and designs written | Review ~ ARC and Bar Raisers | Decide ~ ADRs for one-way choices | Run ~ weekly RAG and reports | Learn ~ lessons feed the standards
band: Exceptions follow the cloud exceptions process, with no migration discount
cols: Weekly status | Bi-weekly update | ARC register | ADR log
```

### How the ARC is used

The ARC, described in [Architecture Committee](../08-operating-rhythm-and-metrics/architecture-committee.md), sees these items.

| Item | Tier and timing |
|------|-----------------|
| Programme-level decisions, such as identity provider, network model, commitment strategy | Tier 1, before the first wave |
| Each wave plan | Tier 1 or Tier 2, before that wave starts |
| Designs with approximate service matches that change behaviour | Tier 2 |
| Parallel-run extensions beyond plan | Notification only, with a new date |
| Wave exit and lessons | Summary at the next ARC |

Keep packets short. A wave plan for review has the inventory rows, the dependency map, entry and exit criteria, the cutover and rollback summary, the budget, the risks and the open exceptions. Follow the [Design Review Process](../06-architecture-governance/design-review-process.md) for timing and format.

### How Bar Raisers are used

A Bar Raiser comes from outside the team and checks that the design meets the bar, not that it is merely done. For migrations, ask them to look hardest at four things: reversibility of the cutover, data reconciliation, identity and access mapping, and the decommission plan. The Bar Raiser can pause a wave start if a Must is not met. They do not own the plan; the wave owner does.

### ADRs in this programme

Typical ADRs, to be written by the owners (all TBD):

- Which identity provider stays authoritative.
- The network model for coexistence.
- The default compute choice for containers, and for functions.
- The default pipeline tool per team group.
- Database engine decisions that change engines.
- Commitment strategy.

Each ADR names the door type and a revisit trigger, such as a date or an event. Teams reuse an accepted ADR rather than rerunning the debate. A change to an accepted ADR is a new ADR that supersedes it.

### RAG status per wave

Use the same definitions for every wave. The wave owner sets it. The programme lead may raise it to a worse colour, never lower it.

| Status | Meaning | Examples |
|--------|---------|----------|
| Green | On plan for the next gate | Entry criteria on track, no open Must gaps, budget inside threshold |
| Amber | At risk, recoverable with a known action | One gate item late with an owner and a date, cost above threshold, one open exception near expiry |
| Red | Will miss the next gate, or a Must is unmet | Rehearsal failed with no fix date, data mismatch above threshold, parallel-run limit passed, no cutover owner |

Rules:

- Amber for more than two weeks without a recovery date becomes Red.
- Red goes to the programme lead the same day and the ARC at its next meeting.
- Each colour comes with one sentence: what, who, by when.
- The colour covers the next gate, not the whole programme. A wave can be Green now and Red later.

### Reporting hooks

The migration status should flow into reports teams already write. Do not create parallel report formats.

| Cadence | Report | Migration content |
|---------|--------|-------------------|
| Weekly | [Weekly Status Report](../08-operating-rhythm-and-metrics/weekly-status-report.md) | Wave status, top three risks, decisions needed, Azure-zero projected date |
| Weekly | Cost report from [Cost and FinOps](cost-and-finops-during-migration.md) | Azure cost, AWS cost, transfer cost, variance |
| Bi-weekly | [Bi-Weekly Project Update](../08-operating-rhythm-and-metrics/biweekly-project-update.md) | Wave progress, exits achieved, lessons, next wave readiness |
| Monthly or as set | [Weekly Business Review](../08-operating-rhythm-and-metrics/weekly-business-review.md) or leadership forum | Programme-level RAG, number of workloads by disposition and by state (all values TBD) |

Count workloads by state: not started, in progress, cut over, decommissioned, retired, retained. "Decommissioned" is the only state that counts as done.

### Exceptions during coexistence

Coexistence creates pressure to bend rules: a temporary open path, a missing tag, a role that is too broad. The answer is to use the exception process, not to skip it.

1. The team files an exception with the standard ID, scope, compensating control and expiry, using the process in [Exceptions Process (AWS)](../04-aws-cloud-enforcement/exceptions-process.md).
2. The expiry cannot extend past the wave exit date for bridges and temporary paths. If the date moves, the exception is reviewed again.
3. Platform Security approves the compensating control before the exception starts.
4. The registry label `migration-wave` is set so the programme can report.
5. At wave exit, the exit checklist confirms that every migration exception is closed or has a new approved date.

A repeated request for the same exception shows the standard may be wrong. Raise it through the standards change process.

## Worked example

Wave 3 is Amber in week 5. The sentence reads: "Rehearsal found a failing batch job; fix owned by the orders team, due before the rehearsal repeat (date TBD)." The status flows into the weekly report. In week 7 the repeat rehearsal passes and the wave goes Green. A different wave goes Red because the parallel-run limit has passed with no decision. The programme lead takes it to the ARC, which chooses to roll forward and decommission; the new date is recorded and the ARC register is updated. An exception for an open firewall rule on wave 3 is due to expire in 10 days; the registry reminder fires and the team closes the rule at exit.

## Try it

1. Set a status for your current wave using the table. Write the one-sentence reason.
2. List the migration exceptions you hold today with their expiry dates.
3. Pick one decision from the ADR list above and draft its door type and revisit trigger.

## Anti-patterns

> **Anti-pattern:** A green status for months, then a sudden red a week before the date.

- Status colours with no definition.
- Wave plans that skip the ARC because "it is only a migration".
- Migration exceptions with longer durations than normal ones.
- Reporting percent complete instead of states.
- Lessons that never reach the standards.

## Review questions

- What is this wave's status and what definition does it meet?
- Which one-way decisions have ADRs and which do not?
- Which exceptions exist for this wave and when do they expire?
- Who in the Bar Raiser role reviewed the design, and what did they challenge?
- What did the last wave teach us that changed a standard?

## Related pages

- [Azure to AWS Migration](_index.md)
- [Architecture Committee](../08-operating-rhythm-and-metrics/architecture-committee.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [ADR Log](../06-architecture-governance/adr-log.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Cloud Exceptions Process (AWS)](../04-aws-cloud-enforcement/exceptions-process.md)
