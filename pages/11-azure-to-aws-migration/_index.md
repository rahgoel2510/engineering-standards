---
title: Azure to AWS Migration
labels: migration, azure, aws, programme, overview
order: 1
status: draft
owner: TBD
---

Cubic CTS has decided to move its workloads from Azure to AWS. This section is the programme guide for that move. It is written for engineers who will do the work and for leaders who will fund, sponsor and track it.

This section does not repeat the rules that already exist. The AWS rules live in [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md). The Azure rules live in [Azure Cloud Enforcement](../10-azure-cloud-enforcement/_index.md). The generic migration rules live in the [Migration Playbook](../06-architecture-governance/migration-playbook.md). Here we say how those pieces fit together for this one programme, and we add what is missing: choosing what moves first, mapping services, moving data and identity, cutting over, switching Azure off, and learning AWS.

All company facts are placeholders. The number of workloads, the dates, the budget and the owners are all TBD until the programme office fills them in. Nothing on these pages is a commitment.

> **Tenet:** A migration is not done until Azure is switched off for that workload. Moving is the easy half. Finishing is the hard half.

## In 60 seconds

- **Why it matters:** Large moves usually stall at about 60 percent. Two clouds then run side by side, with two bills and nobody owning the end date.
- **What you do:**
    1. Give every workload a disposition and a wave before anyone codes.
    2. Build the AWS landing zone and guardrails first.
    3. Move in waves with entry checks, exit checks and a rollback plan.
    4. Count a workload done only when Azure is switched off for it.
- **Start with:** [Migration Strategy and Waves](migration-strategy-and-waves.md) - it decides what moves and when.

## Why this matters

Large cloud moves usually fail slowly, not suddenly. A team moves the easy 60 percent, then stops. The hard 40 percent stays on Azure. Two clouds now run side by side. Two bills arrive. Two sets of skills are needed. Nobody owns the end date.

This programme avoids that pattern with three habits. First, every workload gets a disposition and a wave before anyone starts coding. Second, every wave has exit criteria that include switching the old thing off. Third, progress is reported the same way every week, so a stuck wave is visible within days.

## The journey

The flow below is the master view of the programme: five phases, where the first two happen once and the last three repeat for each wave, with governance running across all of them.

```flow
title: The Azure to AWS journey
caption: Five phases, repeated per wave from Migrate to Decommission. A workload is done only when Azure is switched off for it. Click a phase for details.
lanes: Once for the programme | Repeated for each wave
stage: Assess
  lane: Once for the programme
  icon: chart
  purpose: List workloads, pick a disposition for each and rank risk.
  owner: Programme lead and architect
  artifact: Migration inventory and wave plan
  link: 11-azure-to-aws-migration/migration-strategy-and-waves.md
stage: Mobilise
  lane: Once for the programme
  icon: cloud
  purpose: Build the landing zone, guardrails, identity, network and skills before anything moves.
  owner: Platform team
  gate: Landing zone readiness checklist passed
  link: 11-azure-to-aws-migration/landing-zone-and-guardrails-first.md
stage: Migrate in waves
  lane: Repeated for each wave
  icon: build
  purpose: Move data and code, test and rehearse.
  owner: Workload team
  gate: Wave entry criteria met and ARC review done
  link: 11-azure-to-aws-migration/data-and-database-migration.md
stage: Cut over
  lane: Repeated for each wave
  icon: launch
  purpose: Shift traffic, watch, and roll back if the triggers fire.
  owner: Cutover owner
  gate: Go criteria all met
  link: 11-azure-to-aws-migration/cutover-rollback-and-decommission.md
stage: Decommission
  lane: Repeated for each wave
  icon: check
  purpose: Switch off Azure, keep the evidence and delete data on time.
  owner: Workload team
  gate: Exit check: Azure is off for the workload
  link: 11-azure-to-aws-migration/cutover-rollback-and-decommission.md
```

Governance, cost and reporting run across all five phases, as the table below shows.

Phases one and two happen once for the programme and are refreshed as you learn. Phases three to five repeat for each wave. A small wave might loop in a few weeks. The exact length is TBD per wave.

## Roles

| Role | What they do in this programme |
|------|-------------------------------|
| Programme sponsor | Funds the move, removes blockers, signs the end date. Named by leadership, TBD. |
| Programme lead | Owns the plan, the wave calendar and the weekly report. TBD. |
| Platform team | Builds the AWS landing zone, guardrails, identity and network links. |
| Workload team | Owns each workload, runs its migration, rehearses, cuts over and decommissions. |
| Architect | Chooses dispositions, writes ADRs and reviews designs. |
| SRE | Checks readiness, alarms, runbooks and rollback before each cutover. |
| Security | Reviews identity, data handling, exceptions and evidence. |
| FinOps lead | Tracks dual-running cost, tags, budgets and commitments. |
| Architecture Review Committee (ARC) and Bar Raisers | Review one-way door decisions and each wave plan. See [Bar Raising](../06-architecture-governance/bar-raising.md). |

## Reading order

Engineers new to the move should read in this order.

1. [Migration Strategy and Waves](migration-strategy-and-waves.md) to learn what moves, how, and in what order.
2. [Azure to AWS Service Mapping](azure-to-aws-service-mapping.md) to learn what each Azure service becomes.
3. [Landing Zone and Guardrails First](landing-zone-and-guardrails-first.md) to learn what must exist before anything moves.
4. [Data and Database Migration](data-and-database-migration.md) and [Identity and Network Migration](identity-and-network-migration.md) for the two hardest pieces.
5. [Application Refactoring and CI/CD Port](application-refactoring-and-cicd-port.md) for code and pipelines.
6. [Cutover, Rollback and Decommission](cutover-rollback-and-decommission.md) for the finish.
7. [Cost and FinOps During Migration](cost-and-finops-during-migration.md) and [Migration Governance and Reporting](migration-governance-and-reporting.md) for the money and the control loop.
8. [AWS Learning Path](aws-learning-path.md) for skills. Start this on day one, in parallel with everything else.

Leaders can read this page, the strategy page, the governance page and the cost page. That is enough to ask good questions.

## Which page holds which standards

| Phase | What happens | Pages with the standards |
|-------|--------------|--------------------------|
| Assess | Inventory, disposition, wave plan, door classification | [Migration Strategy and Waves](migration-strategy-and-waves.md), [Service Mapping](azure-to-aws-service-mapping.md) |
| Mobilise | Accounts, landing zone, guardrails, identity, network, skills | [Landing Zone and Guardrails First](landing-zone-and-guardrails-first.md), [Identity and Network Migration](identity-and-network-migration.md), [AWS Learning Path](aws-learning-path.md) |
| Migrate | Data, code, pipelines, IaC, tests | [Data and Database Migration](data-and-database-migration.md), [Application Refactoring and CI/CD Port](application-refactoring-and-cicd-port.md) |
| Cut over | Runbook, rehearsal, rollback triggers | [Cutover, Rollback and Decommission](cutover-rollback-and-decommission.md) |
| Decommission | Switch off Azure, evidence, data deletion | [Cutover, Rollback and Decommission](cutover-rollback-and-decommission.md) |
| All phases | Cost, tags, budgets, reporting, ARC, exceptions | [Cost and FinOps During Migration](cost-and-finops-during-migration.md), [Migration Governance and Reporting](migration-governance-and-reporting.md) |

## Programme facts to fill in

These are intentionally blank. The programme office owns this table and keeps it current.

| Fact | Value |
|------|-------|
| Number of workloads in scope | TBD |
| Programme end date for Azure exit | TBD |
| Number of waves | TBD |
| Programme budget | TBD |
| Programme sponsor | TBD |
| Programme lead | TBD |
| Approved AWS Regions | TBD, see [Preventive Guardrails](../04-aws-cloud-enforcement/preventive-guardrails.md) |

## Standards in this section

Each page lists its own rules. Levels follow the handbook: Must is required, Should needs a reason to skip, May is optional. Where a Must here repeats a rule from another page, the other page owns the rule and this page only links to it.

## Anti-patterns

> **Anti-pattern:** Starting with the landing zone "later". The first team moves anyway, builds its own accounts and rules, and the programme inherits a dozen different setups.

- Treating the migration as a lift-and-shift of everything with no disposition per workload.
- Counting a workload as done when traffic moves, not when Azure is switched off.
- Letting each team choose its own cutover method with no shared runbook shape.
- Reporting percent complete with no definition of complete.

## Review questions

- Which phase is each of our workloads in today, and who says so?
- What is the date Azure is switched off for the next wave, and who owns it?
- Which decisions in this programme are one-way, and where are they recorded?
- What would make us stop a wave, and who has the authority to do it?

## Related pages

- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Migration and Modernization Patterns](../02-system-design/migration-and-modernization-patterns.md)
- [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md)
- [Azure Cloud Enforcement](../10-azure-cloud-enforcement/_index.md)
- [Migration Proposal Template](../09-templates/migration-proposal-template.md)
