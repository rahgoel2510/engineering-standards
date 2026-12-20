---
title: Scaling Patterns
labels: scaling, aws, autoscaling, sharding
status: draft
owner: TBD
---

Scaling is the ability to serve more load by adding resources without a rewrite and without losing correctness. This page covers the patterns we use in order of preference: make compute stateless, scale it horizontally with autoscaling, scale data with replicas and partitions, and contain blast radius with cells. It comes up whenever a design review asks "what happens at 10x?".

> **Tenet:** Scale out stateless compute freely; scale state deliberately. The hard part of scaling is never the web tier, it is the data and the hot key.

## In 60 seconds

- **Why it matters:** Scaling the web tier hid the real limit. One big customer hit one database partition, writes throttled, and extra web servers pushed even harder.
- **What you do:**
    1. Keep app tiers stateless so any instance can be replaced at any time.
    2. Autoscale with target tracking on the metric tied to the real bottleneck.
    3. Set minimum capacity to survive losing one Availability Zone; scale in slowly.
    4. Document each partition key, its cardinality, expected skew and hot-key plan.
    5. Alarm at 70 percent of every quota and capacity limit.
- **Where it fits:** Settle partition keys and limits at EWP design, then prove them at validate with a skewed-load test.
- **Start with:** [Caching](caching.md): fastest relief for hot reads before you shard.

## Why this matters

Scenario: a retail service doubles traffic for a seasonal event. Compute autoscaled fine, but all orders for one very large customer hash to a single DynamoDB partition key and one Postgres shard. The shard hits its IOPS ceiling, writes throttle, and the stateless tier dutifully scales out to 4x capacity, which hammers the database harder. Scaling the easy tier masked the real limit. The design needed a partition key with enough cardinality, a hot-key plan, and a load test that included skew.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Application tiers are stateless: no local session state, no local disk as source of truth, instance replaceable at any time | Design review, chaos test terminating random instances |
| Must | Autoscaling uses target tracking on a utilization or concurrency metric tied to the real bottleneck, with minimum capacity that survives loss of one AZ | CloudFormation/Terraform policy check, ORR |
| Must | Scale-in is slower than scale-out; instances warming up are excluded from metrics; scale-in protection is set for long jobs | Config review, load test |
| Must | Every partitioned store documents its partition key, cardinality, expected skew and hot-key mitigation | Design review gate |
| Should | Read-heavy workloads use replicas or caches, and every read from a replica states its staleness tolerance | Design review |
| Should | Services with more than 5 percent of company revenue or very high blast radius use cell-based isolation | Architecture review |
| Must | Capacity limits (per-instance, per-shard, account quotas) are known, documented and alarmed at 70 percent | Dashboard, Service Quotas alarms |

## Core concepts

- **Stateless.** Any request can be served by any instance because all durable or shared state lives in a managed store. Not "no state": state moves out.
- **Horizontal scaling (scale out).** More instances. Near-linear when work is independent; bounded by coordination (locks, single leader, shared database).
- **Vertical scaling (scale up).** Bigger instance. Simple, no distribution, but has a ceiling, a blast radius of one big box and often downtime on resize.
- **Partition (shard).** A disjoint subset of data assigned by key. **Replica.** A copy for reads or availability.
- **Hot key / hot partition.** A key whose load exceeds what one partition can serve, regardless of total capacity.
- **Cell.** A complete, independent copy of the service stack that serves a fixed subset of customers. Failures stay inside the cell.
- **Universal Scalability Law.** Throughput grows sub-linearly because of contention (alpha) and coherency cost (beta); beyond a peak, adding nodes lowers throughput.

## Patterns

### Stateless design

Problem: state tied to an instance prevents safe replacement and scaling. Solution: externalize session (signed token or ElastiCache/DynamoDB), uploads (S3 pre-signed URLs), jobs (SQS), config (Parameter Store / AppConfig); make startup idempotent and fast (under 60 s for containers, ideally under 10 s). Use when: always for request-serving tiers. When not: purpose-built stateful systems (databases, brokers) that you do not write yourself. Failure modes: hidden local caches that diverge, in-memory rate limits that multiply by instance count, scheduled tasks running N times (use one scheduler, leader election or EventBridge Scheduler), and local file writes lost on replace.

### Horizontal versus vertical

| Option | Use when | Avoid when | Cost / risk |
|--------|----------|-----------|-------------|
| Vertical | Single-writer relational DB below its ceiling, quick relief, licensing per node | Approaching the largest instance, need for AZ redundancy | Resize may need failover; bigger blast radius |
| Horizontal | Stateless compute, partitionable data | Strong cross-item transactions on shared state | Coordination, distributed failure modes |
| Both | Right-size the node first (price-performance), then add nodes | n/a | Review Graviton and instance family before scaling out |

Practical rule: scale up until the next step costs more than 2x for less than 2x capacity, or until a failure domain argument (one node is more than 25 percent of capacity) forces scale out.

### Autoscaling policies

| Policy | How it works | Use when | Avoid when |
|--------|--------------|----------|-----------|
| Target tracking | Holds a metric near a target (like a thermostat) | Default; CPU, ALB `RequestCountPerTarget`, SQS backlog per worker | Metric does not move linearly with load |
| Step scaling | Add or remove N based on alarm breach size | Bursty load with known thresholds, multi-stage response | You need smooth behavior; more tuning |
| Scheduled | Time-based min/max | Known daily or event peaks, pre-warming | Unpredictable load (use as a floor only) |
| Predictive | ML forecast of cyclical load, pre-scales | Strong daily or weekly pattern, slow-starting instances | New or erratic workloads |

Parameters and defaults:

- **Metric choice.** Prefer the metric closest to the bottleneck: ALB requests per target for CPU-bound services, concurrency or queue lag for workers. CPU target 50 to 60 percent for latency-sensitive services (headroom for failover and bursts); 70 to 75 percent for batch.
- **Warm-up.** Set the instance warm-up (EC2) or `scaleOutCooldown` (ECS) so a new instance's immature metrics are not counted. Use the real time to ready: image pull plus app start plus cache warm. Typically 60 to 300 s.
- **Cooldown.** Scale-out cooldown short (60 s); scale-in cooldown long (300 to 900 s). Target tracking only scales in when the metric is below target for 15 consecutive minutes by default; keep that asymmetry.
- **Scale-in protection.** Enable for instances holding long jobs; combine with termination lifecycle hooks and SIGTERM handling.
- **Minimum and maximum.** Minimum is set by availability (AZ loss), not by average load. Maximum is a safety brake and a cost cap; alarm when you are within 20 percent of it, and check downstream quotas.
- **Fast signal.** Metrics at 1-minute resolution; avoid 5-minute lag for spiky services. Lambda uses concurrency scaling (burst limits, provisioned concurrency for latency).
- **Downstream awareness.** Scaling out must not exceed database connections. Use RDS Proxy or pooling, and cap max instances by connection budget: `max_instances x pool_size <= db_max_connections x 0.8`.

### Sharding and partitioning strategies

| Strategy | How | Strength | Weakness |
|----------|-----|----------|----------|
| Hash | `hash(key) mod N` or consistent hash | Even distribution | Range scans impossible; resharding cost without consistent hashing |
| Range | Contiguous key ranges | Efficient range scans | Hot ranges (time-ordered keys all hit the newest shard) |
| Directory / lookup | Table maps key to shard | Flexible, tenant moves | Lookup is a dependency and bottleneck; must be cached and replicated |
| Geo | By region or residency | Latency, compliance | Uneven population, cross-region queries |
| Composite | Hash prefix plus range suffix | Even spread with range within a tenant | Design care for access patterns |

Choosing a key: high cardinality, even access, aligned with the dominant access pattern, and stable (a key you never need to change). Time as a leading key is a classic hot partition. Tenant ID alone is hot when tenant sizes follow a power law.

Hot key mitigations: key salting (append `#0..N-1` and scatter-gather on read; DynamoDB write sharding), split big tenants onto dedicated partitions, add a cache in front (see [Caching](caching.md)), batch and aggregate writes (counters buffered then flushed), request coalescing, and adaptive capacity (DynamoDB isolates hot items to some extent but still enforces 3 000 RCU and 1 000 WCU per partition). Detect with DynamoDB Contributor Insights and per-shard metrics.

Resharding: plan for it on day one. Use many logical shards mapped to few physical hosts (for example 256 logical shards on 4 databases) so growth is moving logical shards, not rehashing data.

### Read replicas and replication lag

Replicas scale reads and add failover targets. Aurora replicas share storage with typical lag of 10 to 20 ms; RDS asynchronous replicas can lag seconds under write bursts or long queries; cross-region replicas typically lag 100 ms to seconds.

- Route reads that tolerate staleness to replicas; route read-your-writes and anything feeding a decision on money or inventory to the writer, or use session consistency tokens.
- Monitor `ReplicaLag` and fail reads back to the writer above a threshold (for example 1 s).
- Writes do not scale with replicas. If write throughput is the limit, you need partitioning, not replicas.
- Beware replica overload cascades: when one replica is removed, its load lands on the others.

### Cell-based architecture

Problem: a shared stack means any bug, poison request or capacity event is a global outage. Solution: partition customers into cells, each a full independent deployment (compute, data, queues), behind a thin routing layer that maps customer to cell. Blast radius of a cell failure is 1/N of customers. Cells have a fixed maximum size, so scaling is adding cells (known, tested capacity), not growing one unbounded system. Deploy to one cell first (canary cell).

```diagram
stages: Clients | Cell router ~ thin, stateless, highly available; customer to cell map
caption: Cell 1 (5%) | Cell 2 (5%) | Cell N (5%)
stages: Cell 1 ~ ALB, services, DB, queues | Cell 2 ~ ALB, services, DB, queues | Cell N ~ ALB, services, DB, queues
band: Each cell: max size fixed and load tested
band: No cross-cell calls on the request path
```

Use when: blast radius matters more than efficiency, multi-tenant SaaS, strict availability goals. When not: small services where N cells waste capacity and add operational overhead. Failure modes: the router becoming the single point of failure (keep it dumb, static and cached), cross-cell dependencies reintroducing shared fate, uneven cell load (use placement by measured load, not round robin), and operational toil from N deployments (automate fully). Related: static stability in [Resilience Patterns](resilience-patterns.md).

### The scale cube

Abbott and Fisher's three axes:

- **X axis: clone.** Run identical copies behind a load balancer. Easy; limited by data and cache size.
- **Y axis: functional decomposition.** Split by function or service. Scales teams and isolates failure; costs distribution complexity. See [Service Boundaries and Domain Design](../02-system-design/service-boundaries-and-domain-design.md).
- **Z axis: data partitioning.** Split by customer or key (shards, cells). Scales data and isolates tenants; costs routing and rebalancing.

Order of use: X first (cheap), Z when data outgrows one node, Y when team and deployment independence demand it.

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Scale mode | Scale out | Scale up | Stateless, partitionable | Single-writer DB below ceiling |
| Autoscaling | Target tracking | Step | Smooth, proportional load | Spiky, threshold-based response |
| Partitioning | Hash | Range | Even load, point lookups | Range scans, ordered data |
| Read scaling | Replica | Cache | Fresh-ish, complex queries | Very hot, simple reads, high hit rate |
| Isolation | Shared stack | Cells | Low scale, low blast radius | High scale, high blast radius |

## Numbers to know

| Item | Value |
|------|-------|
| DynamoDB per partition | 3 000 RCU, 1 000 WCU, 10 GB (partitions split automatically) |
| Aurora replica lag | Typically 10 to 20 ms |
| RDS max connections | Roughly memory-bound; Postgres tens to a few hundred per GB-scale instance without a pooler |
| EC2 warm-up | 60 to 300 s typical |
| Lambda burst concurrency | Account and region specific; request quota increases early |
| Single relational primary | Often 5 to 20 thousand writes per second on large instances, workload dependent |
| Target CPU for latency tier | 50 to 60 percent |
| Scale-out versus scale-in | React in 1 to 3 minutes out, 15 or more minutes in |

## Worked example

Order service, 1 200 write rps average, 3 600 rps peak, 5 KB per order, DynamoDB.

1. Writes: 3 600 WCU per second at 5 KB items need 5 WCU each (1 KB per WCU) = 18 000 WCU. At 1 000 WCU per partition, minimum 18 partitions. Key `customerId` alone: top customer sends 8 percent of traffic = 1 440 WCU, over a single partition's 1 000 limit. Use `customerId#shard(0..3)` for large tenants (shard chosen by `orderId` hash), query across shards on read.
2. Compute: 3 600 rps at 300 rps per instance at 60 percent CPU target gives 12 instances; with 3 AZs and AZ-loss tolerance, min 9 and max 24, target tracking on `RequestCountPerTarget` at 300 x 0.6 = 180 per minute per target equivalent, warm-up 120 s, scale-in cooldown 600 s.
3. Connections: 24 instances x 20 pool size = 480 less than 80 percent of the downstream limit.
4. Test: skewed load (top customer at 8 percent) and AZ loss. See [Performance and Load Testing](performance-and-load-testing.md).

## Anti-patterns

> **Anti-pattern:** Autoscaling the web tier without checking the downstream. You convert a throttled database into a melted one.

- In-memory sessions or rate limiters on instances behind a load balancer.
- Scaling on CPU for an I/O-bound or queue-driven service.
- Minimum capacity set to average load: the first AZ failure is an outage.
- Using time or a monotonic ID as the leading partition key.
- Replicas to fix a write bottleneck.
- Resharding as a surprise project instead of logical shards from day one.
- Cells that share a database "just for reference data".

## Review questions a Bar Raiser will ask

- What is the first resource to saturate at 10x, and how do you know?
- What is the partition key, its cardinality, and the share of the top key?
- What is the minimum capacity and why? What happens when one AZ is lost?
- What is the scale-out time versus the time load can rise? Does warm-up fit?
- Which reads can be stale and by how much? What is the lag alarm?
- If this service is cellularized, what is the cell size cap and how do you move a tenant?

## Related pages

- [Load Balancing](load-balancing.md)
- [Caching](caching.md)
- [Capacity Planning and Cost](capacity-planning-and-cost.md)
- [Performance and Load Testing](performance-and-load-testing.md)
- [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md)
- [Architecture Styles](../02-system-design/architecture-styles.md)
