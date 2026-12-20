---
title: Capacity Planning and Cost
labels: capacity, cost, scaling, aws
status: draft
owner: TBD
---

Capacity planning answers two questions: will we have enough resources when demand arrives, and are we paying a sensible price for them? Too little capacity is an outage; too much is waste that hides inefficiency. This page covers demand forecasting, headroom, quotas, AWS purchase models, unit economics and how cost becomes a design input rather than a surprise. It comes up at design time (sizing), before events (launches, seasonal peaks) and quarterly (reviews).

> **Tenet:** Know your limits before your customers find them, and know your unit cost before finance does. Capacity and cost are the same conversation about how much service one unit of money buys.

## In 60 seconds

- **Why it matters:** A launch hit 5 times expected traffic and stalled on a quota nobody had listed. In the same quarter, idle dev environments pushed the bill 40 percent over plan.
- **What you do:**
    1. Write a capacity model: demand drivers, per-unit capacity, limits and headroom.
    2. Keep headroom to survive losing one Availability Zone at peak, plus a 2x burst.
    3. List quotas and downstream limits, and alarm at 70 percent use.
    4. Track a unit cost every month, such as cost per 1,000 requests.
    5. Hold a capacity review at least 4 weeks before launches and campaigns.
- **Where it fits:** Size at EWP design, review again at least 4 weeks before launch, and revisit every quarter while you operate.
- **Start with:** [Performance and Load Testing](performance-and-load-testing.md): measures the per-unit capacity your model needs.

## Why this matters

Scenario: a launch drives 5x expected traffic. Compute autoscaled, but the account's regional vCPU quota capped the fleet at 60 percent of need, an RDS instance hit its connection limit, and a third-party API enforced a rate limit nobody had written down. Meanwhile the bill that quarter was 40 percent over plan because dev environments ran 24 hours and 30 percent of instances were under 10 percent CPU. Both problems come from not having a written capacity model with limits, headroom and unit cost.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every Tier 0/1 service has a capacity model: demand drivers, per-unit capacity, current and forecast load, limits, and headroom, reviewed quarterly | Capacity doc, ORR |
| Must | Production headroom: survive loss of one AZ at forecast peak without manual action, and absorb a 2x short burst via autoscale or shedding | Load test, ORR |
| Must | Service Quotas and downstream limits (database connections, third-party rate limits) are inventoried and alarmed at 70 percent utilization | Service Quotas alarms, dashboard |
| Must | Every service reports a unit cost metric (for example cost per 1 000 requests or per active customer), tracked monthly | Cost dashboard, Weekly Business Review |
| Should | Steady baseline usage is covered by Savings Plans or Reserved capacity at 60 to 80 percent coverage; spiky and uncertain load stays on-demand or spot | FinOps report |
| Must | Known events (launches, campaigns, migrations) have a capacity review at least 4 weeks before, including quota increases and a load test | Event readiness checklist |

## Core concepts

- **Demand driver.** The business quantity that causes load (orders per day, active devices, API calls). Forecast drivers, not CPU.
- **Capacity per unit.** What one instance, shard or queue worker can handle at target utilization, measured by load test (see [Performance and Load Testing](performance-and-load-testing.md)).
- **Headroom.** Capacity above expected peak that covers forecast error, failure (N-1 or AZ loss), deploys and bursts.
- **Utilization targets.** The fraction of capacity used at peak before latency degrades (the knee). Queueing theory: waiting time grows as `rho / (1 - rho)`; at 50 percent it is 1x service time, at 80 percent 4x, at 90 percent 9x, at 95 percent 19x.
- **Quota / limit.** A hard cap: AWS Service Quotas, database connections, API rate limits, IP addresses in a subnet, ENIs, Lambda concurrency.
- **Unit economics.** Cost per business unit; the tool that tells you if you are scaling efficiently.

## Capacity model method

1. **List demand drivers and forecast.** Baseline growth (trailing 12-month trend), seasonality, planned launches and marketing. Use three scenarios: expected, high (P90), stress (2x to 3x). Write assumptions down.
2. **Convert to resource demand.** `required_units = peak_rps / (rps_per_unit x target_utilization)` per bottleneck: compute, database IOPS and connections, cache memory, network, queue throughput, third-party limits.
3. **Add headroom.** N-1 across AZs (`x N/(N-1)`), forecast error (15 to 25 percent), deploys (a rolling deploy at 10 percent surge or reduction), and burst (2x for the autoscale lag duration).
4. **Check limits.** Compare against quotas and downstream limits and request increases early (many take days; some regions slower).
5. **Price it.** Convert units to cost by purchase model, compute unit cost and compare to the target.
6. **Review quarterly** and after incidents; track forecast accuracy (MAPE) to improve.

Autoscaling does not replace this: it needs minimums, quotas, warm pools and downstream capacity, and it is slower than a spike (a 3-minute scale-out against a 30-second flash crowd means the headroom must exist beforehand or shedding must cover it).

## Utilization targets by resource

| Resource | Target peak utilization | Why |
|----------|------------------------|-----|
| Web/API compute (latency-sensitive) | 40 to 60 percent | Headroom for AZ loss and bursts |
| Batch / queue workers | 70 to 85 percent | Throughput-oriented, tolerates delay |
| Database CPU | Below 60 percent | Failover, long queries, maintenance |
| Database storage | Below 70 to 80 percent, autoscaling storage enabled | Growth and index builds |
| Cache memory | Below 75 percent | Avoid evictions and fragmentation |
| Network | Below 60 percent of instance baseline | Burst credits and microbursts |
| Connection pools | Below 70 percent of max | Failover and surge |
| Kinesis shards | Below 70 percent of 1 MB/s | Hot shard variation |

## AWS purchase models

| Model | Discount vs on-demand | Commitment | Use when | Avoid when |
|-------|----------------------|-----------|----------|-----------|
| On-demand | 0 | None | New, spiky, unknown workloads | Stable baseline for months |
| Compute Savings Plan | Up to about 66 percent | 1 or 3 years of $ per hour | Broad baseline across EC2, Fargate, Lambda | Highly uncertain usage |
| EC2 Instance Savings Plan | Up to about 72 percent | 1 or 3 years, family and region | Stable instance family and region | Planned family migration (for example to Graviton) |
| Reserved Instances (RDS, ElastiCache, OpenSearch) | Up to about 60 to 70 percent | 1 or 3 years | Databases and caches with steady use | Short-lived or changing sizes |
| Spot | Up to about 90 percent | None; 2-minute interruption notice | Stateless, fault-tolerant, batch, CI | Stateful, latency-critical without fallback |
| Graviton (arm64) | Typically 10 to 20 percent better price-performance | None | Most Linux workloads after testing | Binaries unavailable for arm64 |

Discounts are indicative; check current AWS pricing. Rule: commit to the 60 to 80 percent of usage you are confident of for the next 12 months, not 100 percent. Review coverage and utilization monthly. See [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md).

## Cost levers (in order of effort and payoff)

1. **Delete and schedule.** Idle resources, unattached volumes, old snapshots, dev and test off nights and weekends (65 percent savings on a 12 by 5 schedule).
2. **Right-size.** Use Compute Optimizer; target 40 to 60 percent peak CPU on latency tiers; move to Graviton.
3. **Right-model.** Savings Plans, Spot for fault-tolerant work, S3 lifecycle and Intelligent-Tiering, gp3 over gp2, DynamoDB on-demand versus provisioned with autoscaling at steady load.
4. **Reduce work.** Caching ([Caching](caching.md)), compression, batching, efficient queries, avoiding cross-AZ and cross-region transfer, VPC endpoints instead of NAT gateway for S3 and DynamoDB (NAT processing about 0.045 USD per GB).
5. **Architecture.** Serverless for spiky low-volume, containers for steady, avoid chatty cross-AZ designs.

Data transfer is the quiet line item: cross-AZ is about 0.01 USD per GB each way, internet egress about 0.09 USD per GB at low volumes, NAT gateway adds hourly plus per-GB. A service moving 50 TB per month cross-AZ spends about 1 000 USD on that alone.

## Unit cost

Define cost per unit that the business recognizes and compute it monthly: `monthly_cost / units`. Example: cost per 1 000 API requests, per active device, per GB stored. Track the trend; a rising unit cost while volume grows indicates lost efficiency or a missing optimization. Tag resources by service, environment and owner so allocation is automatic. Use unit cost in design reviews: "this design costs about 0.40 USD per 1 000 requests at launch and 0.25 at maturity" is a statement a Senior Manager can challenge. Frugality means achieving the outcome with fewer resources, not shipping worse reliability.

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Headroom | Large static | Autoscale plus shed | Fast, unpredictable spikes | Gradual load, quick scale-out |
| Commitment | Savings Plan | On-demand | Stable baseline | Uncertain or migrating |
| Compute | Spot | On-demand | Interruption-tolerant | Latency-critical, stateful |
| DynamoDB mode | On-demand | Provisioned with autoscaling | Spiky or unknown traffic | Steady, predictable traffic |
| Database sizing | Over-provision for peak | Scale on schedule | Hard to resize, failover cost | Predictable daily pattern, easy resize |

## Numbers to know

| Item | Value |
|------|-------|
| Queueing delay vs utilization | 50 percent: 1x, 80 percent: 4x, 90 percent: 9x, 95 percent: 19x |
| N-1 load factor | 3 AZs: x1.5; 2 AZs: x2 |
| Forecast error buffer | 15 to 25 percent |
| Quota alarm threshold | 70 percent |
| Savings Plan target coverage | 60 to 80 percent |
| Hours per month | About 730 |
| Cross-AZ transfer | About 0.01 USD per GB each way |
| NAT gateway processing | About 0.045 USD per GB plus hourly |
| Typical quota increase lead time | Hours to several days; request 2 to 4 weeks before events |

## Worked example

Thumbnail service: 300 rps average, 1 200 rps peak, p99 target 200 ms. One c7g.large worker does 100 rps at 60 percent CPU (measured).

1. Peak units: 1 200 / 100 = 12 instances at 60 percent target. With 3 AZs and N-1: 12 x 1.5 = 18 instances. Forecast error +20 percent gives 22. Round to 24 (8 per AZ). Baseline average needs only 300 / 100 x 1.5 = 5 instances at 60 percent; the autoscaler runs 9 minimum (3 per AZ) and scales to 24.
2. Quota check: 24 x 2 vCPU = 48 vCPU, well within the quota; Lambda not used; S3 request rate fine; downstream image database limited to 400 rps with connection pool 100; caps max instances accordingly.
3. Cost: 9 baseline instances covered by a 1-year Compute Savings Plan; burst instances on-demand with 30 percent on Spot (stateless workers with SQS retry). Monthly estimate: 9 x 730 h x 0.0725 USD = about 476 USD baseline, plus average 6 burst instances x 730 x 0.0725 = about 318 USD; total about 800 USD. Requests per month about 780 million at 300 rps average, so about 1.0 USD per million requests (0.001 USD per 1 000), the unit cost target.
4. Event: marketing plans a 3x campaign; capacity review 4 weeks before with a load test at 3 600 rps, which reveals the database limit at 400 rps; fix with a cache and read replica before the event.

> **Note:** Review the capacity model after every incident and every launch; each is a free data point on where the real limit sits.

## Anti-patterns

> **Anti-pattern:** Capacity by gut and bill by surprise. The first time you learn your limits should not be in production at peak.

- Planning on average load instead of peak and failure.
- Autoscaling max set far above quota or downstream capacity.
- Forgetting non-compute limits: connections, IOPS, ENIs, IPs, NAT bandwidth, third-party APIs.
- Committing to 100 percent of current usage (then migrating to Graviton or serverless leaves unused commitments).
- Optimizing the bill by removing redundancy or headroom.
- No tagging, so cost cannot be attributed to an owner.
- Treating cost as finance's job rather than a design constraint.

## Review questions a Bar Raiser will ask

- What are the demand drivers, forecast and the assumptions behind them?
- What is the first limit you hit, and how do you know? Show the quota and downstream limit inventory.
- Does the design survive loss of an AZ at forecast peak? Show the arithmetic.
- What is the unit cost today, at 10x, and what is the target?
- Which parts of the baseline are committed, and which are deliberately on-demand?
- How accurate were last quarter's forecasts?

## Related pages

- [Scaling Patterns](scaling-patterns.md)
- [Performance and Load Testing](performance-and-load-testing.md)
- [Availability and Disaster Recovery](availability-and-disaster-recovery.md)
- [Requirements and Capacity Estimation](../02-system-design/requirements-and-estimation.md)
- [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md)
- [Weekly Business Review](../08-operating-rhythm-and-metrics/weekly-business-review.md)
