---
title: Application Refactoring and CI/CD Port
labels: migration, refactoring, cicd, iac, testing
order: 7
status: draft
owner: TBD
---

This page covers the code side of the move: how much to change an application, which patterns to use, how to port pipelines and infrastructure code, and how to test. The guiding idea is simple. Change only what the move needs. Every extra change adds risk to a date that is already tight.

Verify product names and features against current documentation.

> **Tenet:** Move first, improve later. A migration that also redesigns the system fails twice: once on the date and once on quality.

## In 60 seconds

- **Why it matters:** If you rewrite and migrate together, a bug could be the code, the database or the cloud. Rollback becomes impossible.
- **What you do:**
    1. Label each change "required by the move" or "improvement".
    2. Ship improvements separately, never in the cutover release.
    3. Rewrite IaC for AWS; never deploy Bicep or ARM templates to AWS.
    4. Authenticate pipelines to AWS with short-lived roles, never stored keys.
    5. Test against the Azure baseline, including a rollback test.
- **Start with:** [Cutover, Rollback and Decommission](cutover-rollback-and-decommission.md) - what happens once the code is ready.

## Why this matters

A team decides to move to AWS and also rewrite its service in a new framework and new database. Six months in, tests fail for reasons nobody can trace. Was the bug in the new code, the new database or the new cloud? Rollback is impossible because the old and new systems no longer behave alike.

If they had moved the service as it was, they would have a baseline. They could compare behaviour, find cloud differences quickly and fix them. Improvements can follow once the move is safe. The [Migration and Modernization Patterns](../02-system-design/migration-and-modernization-patterns.md) page explains the patterns in depth; this page applies them to the Azure to AWS case.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each application change in a migration is classified as "required by the move" or "improvement". Improvements are tracked as separate work items and not shipped in the same release as the cutover. | Work item labels; release notes review |
| Must | Infrastructure code is rewritten for AWS in an approved IaC tool per [Infrastructure as Code](../04-aws-cloud-enforcement/infrastructure-as-code.md). Bicep and ARM templates are not deployed to AWS targets, and automatic conversions are reviewed line by line. | Repository check; pipeline policy gate |
| Must | Pipelines that deploy to AWS meet the safety rules in [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md) before the first production deploy, including rollback and alarms. | Pipeline definition review; ORR gate |
| Must | Pipelines authenticate to AWS with short-lived roles, never stored keys. | Credential report; pipeline config scan |
| Must | A test plan covers functional behaviour, integration with dependencies, performance against the current Azure baseline, and failure modes. Results are attached to the cutover record. | Test report; ORR checklist |
| Should | Applications are configured through environment settings and secrets, not hard-coded Azure endpoints, so that the same build can target either cloud during coexistence. | Config scan for Azure hostnames; code review |
| Should | Cross-cloud calls during coexistence use timeouts, retries with backoff and circuit breakers per [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md). | Resilience test; code review |
| May | A team may adopt a managed AWS service that removes operating work, if it is written as a replatform in the inventory and passes review. | Inventory entry; design review |

## How it works

### Choosing a pattern

| Pattern | What it is | Use when | Watch for |
|---------|-----------|----------|-----------|
| Lift and shift (rehost) | Same app on equivalent AWS compute | Stable system, tight date, no Azure-only parts | Carries old problems; still must meet guardrails |
| Replatform | Small changes to use a managed service | A managed service removes work at low code change | Behaviour differences; extra tests |
| Strangler | New AWS pieces take over routes one by one while the old system remains | Large system, risky to move whole | Needs a routing layer and clear boundaries |
| Event bridge between clouds | Events flow between Azure and AWS so each side stays in step | Workloads move in parts and share data flow | Duplicates, ordering, extra cost; time-boxed |
| Refactor | Redesign for a new service model | An Azure-only feature has no match, or the design blocks the move | Largest effort and risk; needs ARC review |

```diagram
title: Strangler move between clouds
caption: Routes move one at a time, the old system shrinks
stages: Front ~ a routing layer decides Azure or AWS per route | First route ~ one low-risk route moves to AWS | More routes ~ routes move as tests pass | Last route ~ final path moves | Switch off ~ Azure side removed
band: Each step has a rollback: route back to Azure until the exit gate
cols: Test per route | Compare outputs | Watch errors | Time-boxed bridge
```

### Strangler in practice

Place a routing layer in front of the system. At first it sends everything to Azure. Move one route or feature, test it, and shift a small share of traffic. Raise the share in steps. When all routes move, remove the old code. The pattern is explained in [Migration and Modernization Patterns](../02-system-design/migration-and-modernization-patterns.md). Use it when the system is too big or risky to move at once, and when the boundaries are clear.

### Event bridge between clouds

Sometimes two systems must stay in sync while one has moved and the other has not. An event bridge sends changes from one side to the other as messages. Keep these rules.

- Make every consumer safe to run twice (idempotent), because duplicates happen.
- Add an ID to each event so you can find loss and repeats.
- Give the bridge an owner, a cost estimate and a removal date. The bridge is part of the bridge register on the [identity and network page](identity-and-network-migration.md).
- Do not let the bridge become the new integration layer by accident.

### Porting pipelines

Pipeline ports often get less care than application ports. Handle them as real work.

1. **List the stages** in the current Azure DevOps pipelines: build, test, scan, package, deploy, approve.
2. **Decide the tool.** Options include keeping the current tool and deploying to AWS from it, or moving to AWS-native build and deploy services. Make one choice per team group and record it in an ADR. Verify current features.
3. **Port stage by stage.** Keep the same checks. Do not drop security scans to save time.
4. **Replace credentials.** Use short-lived roles. Remove service connection secrets.
5. **Add AWS-specific safety.** Policy checks on IaC, drift detection, staged deploys and automatic rollback, per [Infrastructure as Code](../04-aws-cloud-enforcement/infrastructure-as-code.md).
6. **Test the pipeline** on a throwaway stack, then on non-production, then production.

### Porting infrastructure code

Bicep and ARM templates describe Azure resources. They do not run on AWS. Rewrite, do not translate by tool and trust. Use the [service mapping](azure-to-aws-service-mapping.md) to decide targets. Use shared modules or constructs from the platform team where they exist, so tagging, encryption and logging come for free. Review each stack against the guardrails, since the guardrails will block anything that breaks them.

### Test strategy

Plan tests before you move code. Use the same shape as the [Testing Strategy](../01-engineering-practices/testing-strategy.md) page, with migration-specific additions.

| Test | Purpose |
|------|---------|
| Unit and contract tests | Prove the code behaves the same, and APIs keep their contracts |
| Integration tests on AWS | Prove real calls to data stores, queues and identity work |
| Comparison tests | Send the same requests to Azure and AWS and compare responses |
| Performance baseline | Compare latency and throughput with the Azure baseline (numbers TBD) |
| Failure tests | Kill a node, drop the link, expire a token, fill a queue |
| Rollback test | Switch back to Azure and check the system still works |

Run comparison tests carefully. Do not send writes to both systems unless the design allows it.

### Change only when needed

Use a short filter for every proposed change.

1. Does the move fail without it? If yes, do it.
2. Does it reduce risk of the cutover? If yes, consider it.
3. Is it an improvement? Put it on the backlog and do it after exit.

Examples of "needed": replace an Azure SDK call, change a connection string, adjust for a different message ordering behaviour. Examples of "improvement": new logging framework, new folder layout, a database engine swap with no blocking reason.

## Worked example

A team has a .NET API on App Service with an Azure DevOps pipeline. They choose replatform: containers on AWS ECS with Fargate (verified), same code. The "needed" list has three items: replace the Key Vault client with a Secrets Manager client, update the storage client for S3, and change health check paths for the load balancer. A request to upgrade the framework version is labelled "improvement" and moved to the backlog. The pipeline is ported to deploy to AWS with a short-lived role and the same scan stages. Comparison tests pass, the performance baseline holds (numbers TBD), and a rollback test returns traffic to Azure cleanly. The ARC reviews the plan as Tier 2.

## Try it

1. Take your last three planned changes for the migrating app. Label each "needed" or "improvement".
2. List every pipeline stage you have today and the AWS step that replaces it.
3. Write three comparison tests you could run against both clouds.

## Anti-patterns

> **Anti-pattern:** Rewrite and migrate in one go.

- Dropping security scans to speed up the pipeline port.
- Trusting a template converter.
- Hard-coded Azure URLs left in config.
- An event bridge with no owner or end date.
- Comparison tests that write to both systems.
- No rollback test.

## Review questions

- Which changes are required by the move and which are improvements?
- Which pattern did you choose and why not the next lighter one?
- How do the pipelines authenticate and what stops a bad deploy?
- What did comparison tests show against the Azure baseline?
- Who owns the event bridge and when does it go?

## Related pages

- [Azure to AWS Migration](_index.md)
- [Migration and Modernization Patterns](../02-system-design/migration-and-modernization-patterns.md)
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)
- [Testing Strategy](../01-engineering-practices/testing-strategy.md)
- [Infrastructure as Code](../04-aws-cloud-enforcement/infrastructure-as-code.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
