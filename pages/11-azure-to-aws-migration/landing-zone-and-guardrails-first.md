---
title: Landing Zone and Guardrails First
labels: migration, landing-zone, guardrails, readiness
order: 4
status: draft
owner: TBD
---

A landing zone is the prepared ground in AWS where workloads arrive: the account structure, the network, the identity setup, the logging and the rules. Guardrails are the rules that stop unsafe actions or flag them. This page says that both must exist and be tested before the first workload moves.

The detailed rules are already in the AWS section. This page does not repeat them. It adds the order of work and a readiness checklist that links to them.

> **Tenet:** Build the ground before you move in. A workload that lands in an unprepared account becomes the next exception.

## In 60 seconds

- **Why it matters:** A team that builds an account by hand skips logging and misses a public bucket. Later it must rebuild and migrate the data again.
- **What you do:**
    1. Create target accounts only through the account vending process.
    2. Turn on baseline guardrails in the target OUs (account groups) before workloads arrive.
    3. Send logs from target accounts to the audit accounts before the first deploy.
    4. Complete and sign the readiness checklist, with evidence for each row.
    5. Re-check readiness at the start of each wave.
- **Start with:** [Identity and Network Migration](identity-and-network-migration.md) - the identity and Azure-link rows of the checklist.

## Why this matters

Imagine a team under date pressure. They create an AWS account by hand, attach broad permissions to get moving, and deploy. Logging is off in that account. A public storage bucket appears during testing and nobody sees it. Three months later the platform team builds the proper landing zone. Now the team must move again, rebuild the account, and migrate the data a second time.

Building the zone first costs a few weeks once. Skipping it costs a second migration for every early team, plus audit findings. Several of the rules, such as logging and separate production accounts, cannot be added cleanly after the fact.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | The landing zone readiness checklist on this page is completed and signed by the Platform lead and Security before the first workload data or traffic moves to AWS. | Signed checklist attached to the wave 1 plan; ARC review |
| Must | All migration target accounts are created through the account vending process in [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md). No hand-made accounts. | Organization account list compared with vending records |
| Must | The baseline preventive and detective guardrails are active in the target OUs before workloads arrive, as defined in [Preventive Guardrails](../04-aws-cloud-enforcement/preventive-guardrails.md) and [Detective Guardrails](../04-aws-cloud-enforcement/detective-guardrails.md). | Guardrail conformance report on the target OUs |
| Must | Every migrated workload is deployed from IaC into the target account per [Infrastructure as Code](../04-aws-cloud-enforcement/infrastructure-as-code.md). Manual console changes in production are not permitted during or after migration. | Pipeline records; console write alert |
| Must | Mandatory tags are applied to every migrated resource from the first deploy, per [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md). | Tag compliance report for the target accounts |
| Must | Logging, audit and security tooling accounts receive data from the target accounts before the first workload deploy. | Log Archive and Audit account dashboards show the target accounts |
| Should | Readiness is re-verified at the start of each wave and after any change to guardrails or network design. | Wave entry checklist |
| Should | A "sandbox" OU exists for team learning during the programme, with spend limits and no connection to production data or networks. | OU listing and budget settings |

## How it works

### Why the order matters

The landing zone and guardrails come first because they are hard to retrofit and easy to build once.

```diagram
title: Build order before wave 1
caption: Platform team first, workload teams second
stages: Accounts ~ organization, OUs, vending pipeline | Guardrails ~ preventive rules and detective checks | Identity ~ IAM Identity Center and federation | Network ~ VPC pattern and links to Azure | Logging ~ central logs, audit and alerts
band: Readiness checklist signed, then wave 1 may start
cols: Tags and cost | IaC pipelines | Break-glass access | Sandbox for learning
```

### The readiness checklist

Each row names the standard that owns the rule. The checklist only checks that the rule is live. Tick each row with evidence, such as a link to a report or a screenshot of the configuration.

| Area | Check | Owning page |
|------|-------|-------------|
| Accounts | Organization exists. OUs follow the model. Production and non-production are separate accounts. Vending pipeline works. | [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md) |
| Ownership | Each target account has an owner team, cost centre and data class recorded. | Same page |
| Identity | Humans sign in through IAM Identity Center. Workloads use roles. Break-glass access is tested. | Same page |
| Preventive guardrails | Baseline service control policies are attached. Approved Regions list (TBD) is set. | [Preventive Guardrails](../04-aws-cloud-enforcement/preventive-guardrails.md) |
| Detective guardrails | Config rules, findings aggregation and alerts are live in the Audit account. | [Detective Guardrails](../04-aws-cloud-enforcement/detective-guardrails.md) |
| Security and network | Encryption defaults, network baseline and endpoint patterns are in the paved road. | [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md) |
| IaC | Pipeline templates, state storage, policy checks and drift detection exist. | [Infrastructure as Code](../04-aws-cloud-enforcement/infrastructure-as-code.md) |
| Tags and cost | Mandatory tags enforced. Budgets and anomaly detection set per account. | [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md) |
| Exceptions | The exception process is live and the registry works. | [Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md) |
| Reviews | A review path is ready for migrating designs. | [Well-Architected Reviews](../04-aws-cloud-enforcement/well-architected-reviews.md) |
| Connectivity to Azure | A private link or equivalent path for coexistence is built and tested. | [Identity and Network Migration](identity-and-network-migration.md) |
| Skills | Wave 1 teams have completed the first stage of the [learning path](aws-learning-path.md). | AWS Learning Path |

A row left blank is a gap. A gap either gets fixed before wave 1 or becomes a time-boxed exception through the existing process, with a due date and an owner.

### Who does what

The platform team builds the zone and signs the checklist. Security signs the guardrail and identity rows. The wave owner confirms the target accounts exist for their workload. The programme lead holds the signed checklist in the programme records.

Do not let workload teams build parts of the zone to unblock themselves. If they hit a gap, they raise it with the platform team and the gap becomes a ticket with an owner. Changes the platform team makes are tested in the sandbox first.

### What can wait

Some things do not block wave 1. Examples are advanced cost reports, optional service guardrails for services nobody uses, and tuning of alert thresholds. List these as follow-ups with owners. The test is simple: could a breach, a data loss or an audit failure happen in wave 1 because this is missing? If yes, it blocks.

### Keeping the zone ready as the programme grows

Each wave brings new needs. Wave 3 may need a service the guardrails block. That is normal. Handle it through the standards change path in [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md), not by relaxing a rule quietly. The programme lead tracks a short "platform backlog for migration" with each item owned by the platform team.

## Worked example

Wave 1 is due to start in a month (date TBD). The platform team walks the checklist. Twelve rows pass. The "Connectivity to Azure" row fails: the private link exists, but the routing tests fail for one subnet. The row is marked red, an owner and a fix date are set, and wave 1 entry is held until it passes. A second row, advanced cost reports, is amber and tagged as a follow-up. The ARC sees the table at the wave 1 review and approves entry once the red row turns green.

## Try it

1. Open the checklist above and pick the row your team depends on most.
2. Find the evidence for it: a report link, a configuration or a test result.
3. If you cannot find evidence in ten minutes, raise a ticket with the platform team and note it as a gap.

## Anti-patterns

> **Anti-pattern:** "We will tighten the guardrails after the first wave." The first wave then sets the pattern, and later teams copy the loose version.

- Hand-built accounts "just for the pilot".
- Logging turned on later.
- Copying Azure network layouts into AWS with no address plan.
- Giving broad permissions to speed up a deadline.
- Marking the checklist green with no evidence.

## Review questions

- Where is the signed readiness checklist for this wave?
- Which rows were red or amber, and what is the owner and date for each?
- Which target accounts came from the vending pipeline?
- How would we know if someone made a console change in production?
- Who tested the break-glass access this quarter?

## Related pages

- [Azure to AWS Migration](_index.md)
- [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md)
- [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md)
- [Preventive Guardrails](../04-aws-cloud-enforcement/preventive-guardrails.md)
- [Detective Guardrails](../04-aws-cloud-enforcement/detective-guardrails.md)
- [Identity and Network Migration](identity-and-network-migration.md)
