---
title: AWS Learning Path
labels: aws, learning, training, onboarding, migration
order: 11
status: draft
owner: TBD
---

A move to AWS only works if people can build and run on AWS. This page gives a staged learning path by role, hands-on lab ideas, a reading order for the AWS pages in this handbook, general training options, and a 30-60-90 day plan for a team.

Training programmes, certification names and course content change. Verify current offerings on the AWS training and certification sites before you commit time or budget. Budgets, seats and dates are TBD.

> **Tenet:** Skills are part of the migration plan, not a side activity. A team that cannot operate AWS should not run production on it.

## In 60 seconds

- **Why it matters:** A team that copies Azure habits requests broad permissions to get unblocked. Its first incident takes hours.
- **What you do:**
    1. Finish stage 1 and 2 items for your role before the entry gate.
    2. Run three sandbox labs: hello account, first stack, break a guardrail.
    3. Put learning hours in the wave schedule.
    4. Make sure one person per wave finishes stage 3 and joins on-call.
    5. Map one real Azure service of your team to AWS.
- **Start with:** [AWS Cloud Enforcement overview](../04-aws-cloud-enforcement/_index.md) - first stop in the suggested reading order.

## Why this matters

A team is told to move in the next quarter. Half the engineers have used Azure only. They copy designs from Azure naming, guess at IAM policies, and request broad permissions to get unblocked. The first production incident takes hours because nobody knows where the AWS logs live or how to read a CloudTrail event. The programme loses time and trust.

A small, early investment avoids this. Two weeks of structured learning and a few labs bring the team to a safe starting level. Learning is also faster when it ties to the exact work the team will do next.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every member of a workload team has completed the stage 1 and stage 2 items for their role before their wave's entry gate. | Learning tracker; wave entry checklist |
| Must | Each wave has at least one person who has completed the stage 3 operate items and is on the on-call rotation for the migrated workload. | On-call roster; learning tracker |
| Must | A sandbox OU or account exists for hands-on practice, with spend limits and no production data, per [Landing Zone and Guardrails First](landing-zone-and-guardrails-first.md). | Budget settings; OU listing |
| Should | Each team completes at least one hands-on lab from the lab list on this page in the sandbox before migrating real data. | Lab completion record |
| Should | Time for learning is planned in the wave schedule (hours per person TBD) and tracked, not left to evenings. | Wave plan; manager review |
| Should | Learning gaps found in a wave are fed back into this path, and the path is reviewed each quarter. | Lessons log; page change history |

## How it works

### The stages

```diagram
title: Learning stages
caption: Four stages, each with a hands-on checkpoint
stages: Basics ~ accounts, regions, IAM, core services | Build ~ compute, storage, network, IaC | Secure and operate ~ logs, alarms, guardrails, incidents | Design for the move ~ service mapping, patterns, cutover
band: Practice every stage in the sandbox before using real workloads
cols: Engineer | Architect | SRE | Manager
```

### Role-based path

| Stage | Engineer | Architect | SRE | Manager |
|-------|----------|-----------|-----|---------|
| 1. Basics | Cloud concepts, accounts and Regions, IAM roles and policies, core services overview | Same, plus shared responsibility and the account model | Same, plus how AWS is billed at a high level | Cloud concepts, shared responsibility, what the programme is and why |
| 2. Build | Compute choice, object and database storage, VPC basics, deploy with the IaC tool from a pipeline | Service selection, networking, data options, multi-account design | Deploy and update safely, networking, load balancing | Wave plan, risk, budget basics |
| 3. Secure and operate | Logging, tracing, alarms for your service, secrets, tags | Guardrails, security patterns, resilience and DR | Alarms, runbooks, incident response, capacity, patching, backups | Reading RAG, exceptions, cost reports |
| 4. Design for the move | Service mapping, porting code and pipelines | Migration patterns, ADRs, door classification | Cutover, rollback, parallel-run limits | ARC and Bar Raiser process, commitment decisions |

An engineer reaches stage 2 before the wave entry gate and stage 3 during the wave. Architects and SREs reach stage 3 before the wave. Managers reach stage 1 and the relevant part of stage 4 in the first month.

### Suggested reading order in this handbook

Read the AWS pages in this order. Each step builds on the one before.

1. [AWS Cloud Enforcement overview](../04-aws-cloud-enforcement/_index.md)
2. [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md)
3. [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
4. [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md)
5. [Infrastructure as Code](../04-aws-cloud-enforcement/infrastructure-as-code.md)
6. [Preventive Guardrails](../04-aws-cloud-enforcement/preventive-guardrails.md) and [Detective Guardrails](../04-aws-cloud-enforcement/detective-guardrails.md)
7. [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md)
8. [Well-Architected Reviews](../04-aws-cloud-enforcement/well-architected-reviews.md)
9. [Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md)
10. Then the pages in this section, starting with [Azure to AWS Service Mapping](azure-to-aws-service-mapping.md).

### Hands-on lab ideas

Run these in the sandbox. Each lab is a few hours to a day (time TBD). Pair people when you can.

| Lab | What you practise |
|-----|-------------------|
| Hello account | Sign in with IAM Identity Center, assume a role, read a CloudTrail event |
| First stack | Deploy a small web service from IaC through the pipeline template, with tags |
| Break a guardrail | Try to create a public bucket or an untagged resource, read the block message, then fix the design |
| Store and move data | Create a database and a bucket, copy a small dataset across from an Azure test store, reconcile counts |
| Observe it | Add a metric, an alarm and a dashboard for the service; trigger the alarm on purpose |
| Roll back | Deploy a bad version, watch the alarm, roll back, write what happened |
| Map your service | Take one real Azure service from your team, map every component using the [service mapping](azure-to-aws-service-mapping.md), and present differences to peers |
| Dry-run a cutover | Follow a runbook with weighted DNS between two test endpoints and a rollback trigger |
| Cost check | Read a cost report by tag, find the biggest item, and propose a saving |

### Training and certification options

Options exist in several forms. Names and availability change; verify current offerings.

- **AWS Skill Builder.** AWS's online learning platform, with digital courses, labs and learning plans. Check which content is free and which needs a subscription.
- **AWS Cloud Practitioner level.** A foundational certification for general cloud literacy. Useful for managers and non-engineers.
- **Associate level certifications.** Role-based certifications for developers, solutions architects and operations roles. Useful for engineers and SREs.
- **Professional and specialty certifications.** For architects and deep specialists, for example security, networking or data. Take them when the role needs them.
- **AWS-led workshops and immersion days.** Instructor-led sessions. Ask the account team about available programmes and funding (TBD).
- **Migration-focused material.** AWS publishes guidance for migration planning and tools. Search the current AWS documentation for the migration guidance and the database migration documentation.
- **Internal sessions.** Platform team demos, brown-bag talks, and wave retros. These carry company-specific knowledge nobody else can teach.

Certifications are a signal and a study guide, not the goal. The goal is a team that can build and run safely. Budgets for exam fees and training time are TBD and owned by managers.

### A 30-60-90 day plan for a team

| Period | Goals | Output |
|--------|-------|--------|
| Days 1 to 30 | Stage 1 for all. Start stage 2. Get sandbox access. Run labs "Hello account", "First stack" and "Break a guardrail". Read the AWS pages in the order above. Map one real service. | Everyone has signed in and deployed a stack. A written service map for one workload. |
| Days 31 to 60 | Finish stage 2. Start stage 3 for SREs and the on-call group. Run labs "Store and move data", "Observe it" and "Roll back". Draft the migration proposal and the design with differences noted. | A reviewed design. Alarms and dashboards for the target. A first rollback exercise done. |
| Days 61 to 90 | Complete stage 3 for the on-call group. Run "Dry-run a cutover". Pass the landing zone readiness row for skills. Present the plan at the ARC. | Wave entry gate passed. On-call roster covers the AWS workload. Lessons recorded. |

Dates are relative to the team's start day, not the programme calendar (TBD).

## Worked example

A six-person team has one wave due in about four months (date TBD). On day 1 the manager books four hours a week per person for learning and records it in the wave plan. By day 30 everyone has deployed a stack and one engineer has presented a service map. By day 60 the SRE has built alarms and the team has done a rollback drill. By day 90 two people finish the operate items, join the on-call roster, and the team passes the entry gate. The lessons log shows that IAM policy writing was the weakest area, so the platform team adds a short clinic for the next team.

## Try it

1. Find your role column in the table and write your next three learning items.
2. Book one lab in the sandbox this week. Put the time on the calendar.
3. Write down one thing you will map from Azure to AWS for your team and share it with a peer.

## Anti-patterns

> **Anti-pattern:** "We will learn AWS on the job during cutover week."

- Treating certification as proof of skill.
- Learning with real production data.
- Training only the lead, who then becomes the bottleneck.
- No planned time for learning.
- Skipping the hands-on labs.

## Review questions

- Who in the team has completed which stage and how do we know?
- Which labs has the team run and what did they find?
- Who is on call for the migrated workload and have they done the operate stage?
- What learning gap showed up in the last wave?
- Which training items did we verify as current?

## Related pages

- [Azure to AWS Migration](_index.md)
- [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md)
- [Landing Zone and Guardrails First](landing-zone-and-guardrails-first.md)
- [Azure to AWS Service Mapping](azure-to-aws-service-mapping.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
- [AI SDLC](../07-ai-engineering/ai-sdlc.md)
