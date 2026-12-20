---
title: CI/CD and Deployment Safety
labels: cicd, deployment, rollback, engineering-practices
order: 3
status: draft
owner: TBD
---

Most production incidents are caused by a change. The goal of a delivery pipeline is therefore not speed alone but speed with a small, bounded blast radius and an automatic way back. This page defines the pipeline stages every service passes through, the deployment strategies we use, default canary and bake times, and the rollback rules that make deploying a routine, boring event.

> **Tenet:** Deploy small, deploy often, and make every deployment reversible in minutes without a human deciding to be brave.

## In 60 seconds

- **Why it matters:** Most incidents come from a change. A deploy to every region at once can hurt all customers before anyone notices.
- **What you do:**
    1. Deploy only through the automated pipeline; never change production by hand.
    2. Build the artifact once and promote the same one everywhere.
    3. Roll out in waves, starting with one box or cell.
    4. Bake 30 minutes per wave, with alarms wired to automatic rollback.
    5. Keep the last 3 artifacts and rehearse rollback each quarter.
- **Start with:** [Observability and SLOs](observability-and-slos.md), to build the alarms that gate each wave.

## Why this matters

A team deploys on Friday afternoon to all regions at once. A configuration change disables connection pooling; latency climbs gradually as pools exhaust, and the only alarm is on error rate, which stays flat for 25 minutes. By the time errors appear, every region is affected, and rollback requires a manual rebuild because the previous artifact was not retained. Had the deploy gone to one cell first, baked for 30 minutes with latency alarms wired to auto-rollback, the customer impact would have been one cell for a few minutes.

## The standard

| Level | Statement | Verified by |
|---|---|---|
| Must | Every production deployment runs through an automated pipeline from a merged commit; no manual console or SSH changes to production. | CloudTrail alert on manual changes outside the pipeline role; SCP restricting write access |
| Must | Artifacts are built once, immutable, versioned, and promoted unchanged through environments. | Pipeline definition review; artifact digest recorded per stage |
| Must | Production deployments are progressive: one-box or single-cell first, then waves, never all regions or all cells at once. | Pipeline wave configuration; deployment dashboard |
| Must | Each wave has a bake time and automatic rollback on alarm; defaults are in the table below. | Pipeline config includes alarm gates and rollback triggers |
| Must | The previous N=3 artifacts are retained and a rollback is tested in pre-production at least quarterly. | Artifact retention policy; rollback drill record |
| Should | Deployments occur only in business hours of the owning team, Monday to Thursday, outside change-freeze windows. Automated rollbacks and security patches are exempt. | Pipeline calendar gate; exception log |
| Must | Infrastructure and configuration changes follow the same pipeline, review and progressive rules as code. | IaC pipeline; config changes in version control |
| Should | Schema and data migrations follow the expand-and-contract pattern and are deployed separately from code that depends on them. | Migration review gate; PR checklist in CODEOWNERS paths |
| Should | Pipeline time from merge to production (one part of lead time, which is measured from first commit to production per [Metric Definitions](../08-operating-rhythm-and-metrics/metric-definitions.md)) is under 1 day for services with no manual approvals; change failure rate is under 15 percent. | Delivery metrics dashboard (see team scorecard) |

## How it works

### Pipeline stages

Every change passes the gates below, from a merged commit to the last production wave; static application security testing (SAST) runs with the build, and any alarm during a bake triggers automatic rollback and a page.

```gates
title: A change on its way to production
caption: Every gate is shown pending because this is the standard path, not a run. A failed gate or alarm stops promotion and rolls back.
gate: Merged commit | pending | The change merges through a reviewed pull request; the pipeline starts from that commit only.
gate: Build and static checks | pending | Build the artifact once, then run unit tests, static checks and SAST.
gate: Package and sign | pending | The artifact is packaged, signed and promoted unchanged through every environment.
gate: Test environment | pending | Deploy to test, then run integration and contract tests.
gate: Pre-prod | pending | Deploy to a prod-like environment and run load and smoke tests.
gate: Prod one-box | pending | One host or one cell, 1 to 5 percent of traffic, 30 minute bake.
gate: Wave 1 | pending | One region or about 10 percent of cells, 30 minute bake.
gate: Wave 2 | pending | 25 to 50 percent of cells, 30 minute bake.
gate: Wave 3 | pending | The remainder, 60 minute bake before declaring done.
outcome: Any alarm during a bake triggers automatic rollback and a page.
```

The bake times and gating signals for each wave are in the table below.

### Default bake times and wave sizes

| Stage | Traffic | Minimum bake | Gating signals |
|---|---|---|---|
| One-box / canary | 1 to 5 percent | 30 minutes, including at least one peak-traffic sample | Error rate, p99 latency, saturation, business metric (for example orders per minute) |
| Wave 1 | about 10 percent | 30 minutes | Same, plus dependency error rates |
| Wave 2 | 25 to 50 percent | 30 minutes | Same |
| Wave 3 | Remainder | 60 minutes before declaring done | Same, plus alarm review |

For services with low traffic, extend bake time rather than reducing it: you need enough requests (a few thousand) to detect a regression. For services with a daily cycle, include a peak. Multi-region services deploy one region at a time and never region-parallel; choose the region with the least traffic first.

### Deployment strategy comparison

| Strategy | Use when | Avoid when | Cost and risk |
|---|---|---|---|
| Rolling | Stateless service, quick rollback not critical | Schema-incompatible versions run side by side | Cheap; mixed versions during rollout |
| Blue/green | Need instant cutover and instant rollback | Database changes not backward compatible | Double capacity for duration; warm-up |
| Canary (weighted traffic) | Default for user-facing services | Very low traffic | Needs good metrics and automation |
| Feature flag (dark launch) | Behavior change, risky logic | Flag debt unmanaged | Decouples deploy from release; flags need cleanup |
| Shadow traffic | Rewrite or major dependency swap | Side-effecting calls | Duplicate load; comparison tooling |

On AWS, CodeDeploy provides canary and linear shifts for Lambda and ECS with CloudWatch alarm-based rollback. This is an implementation; the principle (progressive exposure with automatic rollback) applies to any platform.

```yaml
# CodeDeploy AppSpec fragment (Lambda canary, 10 percent for 30 minutes)
Resources:
  - OrderFunction:
      Type: AWS::Lambda::Function
      Properties:
        Name: order-service
        Alias: live
        CurrentVersion: "41"
        TargetVersion: "42"
Hooks:
  - BeforeAllowTraffic: validateDeployFn
  - AfterAllowTraffic: smokeTestFn
# Deployment config: CodeDeployDefault.LambdaCanary10Percent30Minutes
# DeploymentGroup AlarmConfiguration: p99-latency-alarm, 5xx-rate-alarm, orders-per-min-anomaly
# AutoRollbackConfiguration: events [DEPLOYMENT_FAILURE, DEPLOYMENT_STOP_ON_ALARM]
```

### Rollback rules

- Rollback is the default response to any deployment-correlated alarm; investigate after traffic is safe.
- A rollback must complete in 15 minutes or less end to end. Measure it.
- Roll forward only when rollback is unsafe (data already migrated) and the incident commander approves.
- Migrations are expand-and-contract so the previous code version always works against the new schema: add column nullable, deploy code that writes both, backfill, switch reads, then drop the old column in a later release.

### Feature flags

Flags separate deploy from release. Standards: every flag has an owner and a removal date (default 60 days after full rollout), flag state changes are audited and follow the same progressive rollout, and flag evaluation failure defaults to the safe (old) behavior. Count of stale flags is a debt metric.

### Change-freeze and safety rails

Freeze windows (peak seasons, major customer events) are published by the owning org; TBD for calendars. During a freeze only fixes for active incidents and security patches proceed. Pipelines enforce the freeze with a calendar gate rather than relying on announcements.

## Trade-offs and decisions

| Decision | Faster choice | Safer choice | Guidance |
|---|---|---|---|
| Bake time | 10 minutes | 60 minutes | Use 30 as default; shorten only with evidence the signals are fast, lengthen for slow-burn failure modes (leaks, pool exhaustion) |
| Approval step | Fully automated | Manual approval | Automate when tests and alarms are trusted; manual approval is a smell, not a control |
| Deploy frequency | Many per day | Weekly | More frequent means smaller diffs and easier diagnosis, provided the pipeline is safe |
| Region ordering | Parallel | Sequential | Always sequential for production |

## Anti-patterns

> **Anti-pattern:** The hero deploy. A senior engineer runs a manual runbook late at night, watching dashboards by hand. This is a process that works until the person is tired or absent.

- **All-at-once production deploys** because the pipeline is "too slow".
- **Rebuilding per environment**, so the tested artifact is not the shipped artifact.
- **Alarms that only cover errors**, not latency, saturation or business metrics.
- **Rollback never rehearsed**, discovered broken during the incident.
- **Config changes outside the pipeline** (for example editing environment variables or parameter values in the console).
- **Permanent feature flags** that turn into undocumented configuration.
- **Manual approvals as a substitute for tests.**

## Worked example

Pipeline for a containerized service on ECS across two regions.

1. Merge triggers build; image is tagged with the git SHA, scanned, and pushed to ECR with immutable tags.
2. Deploy to test, run integration and contract tests, then pre-prod with a 10-minute load smoke at 50 percent of expected peak.
3. Prod region B (lower traffic) one-box: 5 percent via weighted ALB target groups for 30 minutes, gating on `HTTPCode_Target_5XX_Count`, p99 `TargetResponseTime`, CPU above 80 percent, and an `OrdersPlaced` anomaly alarm.
4. Alarm fires at minute 18 (p99 up 2.3x). Pipeline shifts weight back to the previous task set automatically and pages the on-call. Elapsed time to full revert: 4 minutes. Impact: 5 percent of region B traffic for about 4 minutes.
5. The team finds an unbounded cache key in the new code, fixes it, and adds a pre-prod test with high-cardinality keys.

Without staged rollout the same defect would have affected 100 percent of traffic in both regions.

## Review questions a Bar Raiser will ask

- Show me the pipeline. What is the smallest unit of production exposure, and what stops promotion?
- Which alarms gate each wave, and which of those would catch a latency regression rather than just errors?
- When was the last time you rolled back in production, and how long did it take?
- Can anyone change production outside the pipeline? How would you know?
- How do you deploy a schema change so the previous version still works?
- What is your change failure rate and lead time, and what is trending the wrong way?

## Related pages

- [Testing Strategy](testing-strategy.md)
- [Observability and SLOs](observability-and-slos.md)
- [On-Call and Incident Response](on-call-and-incident-response.md)
- [Security Engineering](security-engineering.md)
- [Infrastructure as Code Standards](../04-aws-cloud-enforcement/infrastructure-as-code.md)
- [Preventive Guardrails (SCPs and IAM)](../04-aws-cloud-enforcement/preventive-guardrails.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
