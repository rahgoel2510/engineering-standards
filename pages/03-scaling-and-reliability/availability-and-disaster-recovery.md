---
title: Availability and Disaster Recovery
labels: reliability, availability, disaster-recovery, aws
status: draft
owner: TBD
---

Availability is the fraction of time a system does what its customers need; disaster recovery (DR) is how quickly and how completely you return to service after a failure larger than a single instance. This page gives the availability math for serial and parallel components, the AWS failure domains, multi-AZ and multi-region patterns with RPO and RTO, and the standards for choosing and testing a strategy. It comes up whenever someone says "five nines" or "what if the region goes down?".

> **Tenet:** Availability is a product of dependencies, bought with redundancy and proven by drills. A recovery plan that has never been executed is a hypothesis.

## In 60 seconds

- **Why it matters:** Five dependencies at 99.9 percent each cap you at 99.5 percent, about 44 hours of downtime a year. A recovery plan never practiced may take 9 hours against a 4-hour goal.
- **What you do:**
    1. Set availability (SLO), data-loss limit (RPO) and recovery time (RTO) targets, plus a tier.
    2. Multiply the availability of every dependency in series to find your ceiling.
    3. Use at least 2 Availability Zones (AZs), with capacity to lose one.
    4. Copy backups to a second account and test a restore every quarter.
    5. Rehearse disaster recovery (DR) failover twice a year for Tier 0 and Tier 1.
- **Where it fits:** Set targets and strategy at EWP design, then prove them at validate with a drill whose record goes into the Production Readiness Review (ORR).
- **Start with:** [Capacity Planning and Cost](capacity-planning-and-cost.md): size each zone so losing one still works.

## Why this matters

Scenario: a team promises 99.99 percent to customers. The service calls five internal dependencies in series, each at 99.9 percent. The ceiling is 0.999^5 = 99.5 percent, about 44 hours of downtime a year, before counting the service's own bugs and deploys. Separately, the DR plan says "restore from backup in us-west-2" but the runbook has never been run, the restore takes 9 hours against a 4-hour RTO, and the IAM roles needed do not exist in the target region. Both gaps are discoverable on paper in an hour.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every service declares an availability SLO, RPO and RTO, and a tier (below) in its design document and ORR | ORR checklist, service catalog |
| Must | Production workloads run in at least 2 AZs (3 for quorum-based stores) with capacity to lose one AZ at peak | Config rule, load test |
| Must | The availability budget is computed from critical-path dependencies in series; dependencies with lower availability than the SLO require redundancy, caching or degradation | Design review |
| Must | Backups are automated, encrypted, copied to a second account (and region for Tier 0 and 1), with restore tested at least quarterly | AWS Backup reports, restore drill record |
| Must | The DR strategy matches the tier and RTO/RPO (table below) and is exercised in a drill at least twice a year for Tier 0 and 1 | Game day record, ORR |
| Must | Failover and recovery use data-plane actions and pre-provisioned resources; no dependency on control-plane creation during a regional event | Design review, drill |
| Should | Multi-region active-active is chosen only with a written justification of the cost and a data conflict strategy | Architecture review |
| Must | Runbooks for failover and failback exist, are automated where possible, and are owned by the on-call team | Runbook review, drill |

## Core concepts

- **Availability** = `uptime / (uptime + downtime)`, or measured as `successful requests / valid requests` (the preferred SLI; see [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)).
- **RPO (recovery point objective).** Maximum tolerable data loss measured in time.
- **RTO (recovery time objective).** Maximum tolerable time to restore service.
- **MTTR and MTBF.** Availability = `MTBF / (MTBF + MTTR)`. Cutting MTTR is usually cheaper than increasing MTBF.
- **Failure domain.** The set of things that fail together: instance, rack, AZ, region, account, deployment, shared dependency, bad config.
- **Control plane vs data plane.** Control plane creates and modifies resources (EC2 RunInstances, IAM changes); data plane serves traffic. Data planes are designed for higher availability than control planes.

## Availability math

| Availability | Downtime per year | Per 30-day month | Per week |
|--------------|-------------------|------------------|----------|
| 99 percent | 3.65 days | 7.2 h | 1.68 h |
| 99.9 percent | 8.76 h | 43.2 min | 10.1 min |
| 99.95 percent | 4.38 h | 21.6 min | 5.04 min |
| 99.99 percent | 52.6 min | 4.32 min | 1.01 min |
| 99.999 percent | 5.26 min | 26 s | 6 s |

**Serial components** (all must work): `A = a1 x a2 x ... x an`. Five at 99.9 percent: 99.5 percent. Ten at 99.99 percent: 99.9 percent. The more hard dependencies, the lower the ceiling; each added hard dependency must justify itself.

**Parallel redundancy** (any one works, independent failures): `A = 1 - (1 - a)^n`. Two at 99.9 percent: 1 - 0.001^2 = 99.9999 percent. Caveats: independence is the hard part (shared deployment, shared config, shared bugs, shared dependency make failures correlated), and failover mechanisms themselves have availability and detection time. Treat computed parallel numbers as upper bounds.

**Mixed.** Service with web (99.95 percent, 3 AZs each independently 99.9 percent so web tier effectively limited by deploys), cache optional (not in series because of fallback), database Multi-AZ (99.95 percent SLA), and an external payment provider (99.9 percent, in series for checkout only): checkout ceiling about 0.9995 x 0.9995 x 0.999 = 0.99800, so about 99.8 percent (multiply the three availabilities as fractions, not percentages); to promise 99.9 percent, the payment dependency needs a queue-and-retry design (accept the order, settle asynchronously) which removes it from the synchronous series.

Other levers: deployment failures cause most outages, so safe deployment (see [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)) often moves the number more than extra redundancy. Measure from the customer perspective, include planned maintenance, and remember AWS service SLAs are credits, not guarantees (EC2 region SLA 99.99 percent; single instance 99.5 percent).

## Failure domains on AWS

| Domain | Typical blast | Mitigation |
|--------|---------------|------------|
| Instance / container | One host | Autoscaling, health checks, stateless design |
| AZ | One or more data centers, independent power and network | Multi-AZ with capacity for N-1 |
| Region | All AZs in a region (rare, but control-plane and global-service events happen) | Multi-region strategy per tier |
| Account | Compromise, quota, runaway cost | Account-per-environment and backup in a separate account; see [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md) |
| Deployment / config | All instances receiving the change | Canary, cells, staged rollout, fast rollback |
| Shared dependency | Everything that calls it | Bulkheads, caches, fallbacks; see [Resilience Patterns](resilience-patterns.md) |
| Data corruption / operator error | Replicas replicate the damage | Point-in-time recovery, immutable backups, delayed replicas |
| Global services | Some are control-plane in us-east-1 (IAM changes, Route 53 control plane, CloudFront config) | Use data-plane operations only during recovery |

## Multi-AZ design

AZs are separate facilities in a region with low-latency (single-digit ms) links. Multi-AZ is the default and should be nearly free in design effort: stateless compute spread across 3 AZs, load balancer across AZs, Multi-AZ RDS/Aurora (synchronous or storage-level six-way replication across 3 AZs), DynamoDB, SQS and S3 are multi-AZ already. Capacity rule: with N AZs each carrying equal load, losing one raises the survivors' load by `N/(N-1)`: 1.5x with 3 AZs, 2x with 2. Provision so that remaining AZs run at or below 70 percent after a loss, which means normal utilization at or below 47 percent (3 AZs) or 35 percent (2 AZs) at peak unless you rely on fast scale-out. Quorum systems (ZooKeeper, etcd, Kafka KRaft) need 3 AZs to tolerate one failure with majority.

## Multi-region strategies

| Strategy | RPO | RTO | Steady-state cost | Mechanism | Use when |
|----------|-----|-----|-------------------|-----------|----------|
| Backup and restore | Hours (backup interval) | Hours to a day | Lowest (storage only) | AWS Backup cross-region copy, IaC to rebuild | Tier 3 internal tools, non-critical |
| Pilot light | Minutes (continuous replication) | Tens of minutes to hours | Low: data replicated, compute off or minimal | Replicated DB (Aurora Global, DynamoDB Global Tables, S3 CRR), IaC scales up on failover | Tier 2 where hours of downtime are tolerable |
| Warm standby | Seconds to minutes | Minutes | Medium: scaled-down full stack running | Same plus a running small fleet, Route 53 or Global Accelerator failover | Tier 1 services |
| Active-active (multi-site) | Near zero (conflict policy) | Seconds to minutes | Highest: full capacity in 2 or more regions | Global Tables, regional write ownership, Global Accelerator or latency routing | Tier 0 with justified need |

The cards below compare the four multi-region strategies by recovery targets and cost; the table above has the mechanisms.

```compare
title: Choose a multi-region strategy
caption: Recovery time shrinks as standing cost grows, so match the strategy to the service tier.
option: Backup and restore | RPO of hours and RTO of hours to a day. | Lowest cost, storage only; fits Tier 3 internal tools | Slow recovery
option: Pilot light | RPO of minutes and RTO of tens of minutes to hours. | Low cost with data replicated; fits Tier 2 where hours of downtime are tolerable | Compute must scale up on failover
option: Warm standby | RPO of seconds to minutes and RTO of minutes. | Scaled-down full stack already running; fits Tier 1 | Medium standing cost
option: Active-active | Near-zero RPO and RTO of seconds to minutes. | Full capacity in 2 or more regions; fits Tier 0 with a justified need | Highest cost; needs a conflict policy and doubles the operational surface
```

The warm standby diagram below shows one of these strategies in detail.

```diagram
title: Warm standby
band: Route 53 / Global Accelerator (health-based routing)
caption: Region A (primary, 100%) | Region B (standby, 20%)
stages: ALB ~ ASG 30 instances | ALB ~ ASG 6, scales on failover
stages: Aurora writer ~ async replication to Region B | Aurora Global secondary ~ read only
stages: S3 with CRR ~ cross-region replication to Region B | S3 replica
cols: Secrets and params replicated to Region B | Failover: promote DB (about 1 to 2 min), scale ASG, shift traffic | Pre-provisioned capacity for the first minutes; quotas pre-raised in Region B
```

Key points by strategy:

- **Data replication is asynchronous across regions** (typically sub-second to a few seconds for Aurora Global and DynamoDB Global Tables; S3 CRR up to 15 minutes unless Replication Time Control, which has a 15-minute SLA). So RPO is greater than zero unless you accept synchronous cross-region commit latency (about 60 to 150 ms, rarely worth it).
- **Active-active** requires deciding conflict resolution (last writer wins in DynamoDB Global Tables, or partition write ownership by user home region) and whether every region can serve every request. It doubles operational surface (deploys, quotas, observability). Many teams get 99.99 percent with strong multi-AZ and safe deployment and never need it.
- **Failover decision.** Automatic failover risks flapping and split brain; manual with a rehearsed runbook risks slowness. Standard: automate detection and preparation, require a human decision (or a multi-signal quorum) to trigger regional failover, and rehearse failback. Define who can call it and in how many minutes.
- **Static stability for recovery.** Pre-provision standby capacity and pre-raise quotas. Do not rely on launching hundreds of instances in the failed region's neighbor during a region-wide event when everyone else is doing the same.

## Backups and data protection

- Automate with AWS Backup plans: daily plus continuous (PITR) for RDS and DynamoDB (35-day max PITR for RDS, 35 days for DynamoDB), cross-region and cross-account copy, Vault Lock (immutability) for ransomware and operator error.
- RPO of a backup strategy is the backup interval; PITR gives about 5 minutes (RDS) or about seconds (DynamoDB PITR continuous).
- A backup that is not restored regularly is not a backup. Quarterly restore drills measure real RTO: time to restore plus warm-up plus validation plus traffic cutover.
- Replication is not backup: corruption and deletes replicate. Keep point-in-time and immutable copies.

## Service tiers (default targets)

| Tier | Examples | Availability SLO | RPO | RTO | Default strategy |
|------|----------|------------------|-----|-----|------------------|
| 0 | Auth, payments core, revenue-critical customer path | 99.99 percent | Near 0 to 1 min | Under 15 min | Multi-AZ plus warm standby or active-active |
| 1 | Customer-facing services | 99.95 percent | Under 5 min | Under 1 h | Multi-AZ plus warm standby or pilot light |
| 2 | Internal business services | 99.9 percent | Under 1 h | Under 4 h | Multi-AZ plus pilot light or backup/restore |
| 3 | Dev tools, batch, reporting | 99 percent | Under 24 h | Under 24 h | Backup and restore |

Tier assignment is a decision made with the business owner using cost of downtime per hour; values above are defaults, not facts about any specific system (TBD per service).

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Redundancy | Multi-AZ only | Multi-region | RTO of an hour or more is acceptable for a regional loss | Regional loss unacceptable for the tier |
| DR type | Warm standby | Pilot light | RTO under 1 h | RTO several hours, cost-sensitive |
| Failover trigger | Automatic | Manual with runbook | Fast-failing, well-understood failures | Risk of false positives, split brain, data divergence |
| Dependency | Synchronous | Async with retry | Customer needs the result now | Result can settle later; removes it from the series |
| Data | Replicated | Backup plus PITR | Fast recovery to latest state | Corruption and operator error protection (use both) |

## Numbers to know

| Item | Value |
|------|-------|
| Seconds per year | About 31.5 million; 99.99 percent = 52.6 min |
| N AZs, lose one | Load on survivors x N/(N-1) |
| Aurora Global replication lag | Typically under 1 s |
| Aurora cross-region promote | About 1 to 2 min (managed failover) |
| DynamoDB Global Tables | Typically around 1 s replication; last writer wins |
| S3 CRR with RTC | 99.99 percent of objects within 15 minutes |
| RDS Multi-AZ failover | About 60 to 120 s; Aurora typically 30 to 60 s (verify against current AWS documentation) |
| Route 53 failover | TTL plus health-check time, often 1 to 3 min |
| Global Accelerator failover | About 30 s |
| EC2 single-instance SLA | 99.5 percent; Region-level SLA 99.99 percent |

## Worked example

Payments status API: SLO 99.95 percent, Tier 1, RPO 1 minute, RTO 30 minutes.

1. Budget: 99.95 percent = 21.6 min per month. Critical-path dependencies: ALB and compute (3 AZs), Aurora (Multi-AZ, 99.99 percent), auth service (99.99 percent), downstream ledger read (99.95 percent). Serial: 0.9999 x 0.9999 x 0.9995 = 99.93 percent before our own deploy risk, below the SLO. Fix: cache ledger reads for 60 s with stale-if-error so ledger drops out of the series for reads; ceiling rises to about 99.98 percent.
2. AZ loss: 3 AZs at peak 6 000 rps; capacity per AZ 3 000 rps, so 2 AZs carry 6 000 at 100 percent: too tight. Provision 4 000 rps per AZ (normal 50 percent), so after loss 75 percent.
3. Region loss: warm standby in a second region with Aurora Global (lag under 1 s so RPO is under 1 minute), compute at 25 percent, quotas pre-raised, Global Accelerator failover. Runbook: confirm, promote, scale to 100 percent (about 6 min), shift traffic, validate with synthetic canary. Expected RTO 15 to 20 min; measured in a drill twice a year, with the drill report attached to the ORR.
4. Data safety: AWS Backup daily plus PITR, copied to a separate backup account and region, Vault Lock 35 days, quarterly restore test measures 22 minutes for a 600 GB cluster.

## Anti-patterns

> **Anti-pattern:** Promising a number higher than the product of your hard dependencies. The arithmetic is checkable before launch.

- Single-AZ production or a "multi-AZ" deployment whose data tier is single-AZ.
- Treating parallel redundancy as independent when the copies share a deploy, config or bug.
- DR runbooks that need the control plane in the failed region, or IAM changes at recovery time.
- Replication as the only backup.
- Active-active adopted for resume value, without conflict resolution or cost justification.
- Failover tested only in the design document.
- Standby capacity limited by quotas that were never raised.
- Measuring availability by uptime of hosts instead of customer request success.

## Review questions a Bar Raiser will ask

- Show the availability budget: which dependencies are in series, and what is the ceiling?
- What happens when an AZ disappears at peak? Show per-AZ capacity and utilization.
- What are RPO and RTO, and when did you last measure them in a real drill?
- Does recovery depend on any control-plane action or resource creation in the failed region?
- How do you tell a region problem from a service problem, and who decides to fail over?
- How do you protect against deletion or corruption that replication would copy?
- What is the cost of the chosen DR strategy versus the cost of an hour of downtime?

## Related pages

- [Resilience Patterns](resilience-patterns.md)
- [Load Balancing](load-balancing.md)
- [Capacity Planning and Cost](capacity-planning-and-cost.md)
- [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
- [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md)
- [Well-Architected Reviews](../04-aws-cloud-enforcement/well-architected-reviews.md)
