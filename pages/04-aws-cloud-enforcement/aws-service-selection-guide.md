---
title: AWS Service Selection Guide
labels: aws, service-selection, architecture, defaults
status: draft
owner: TBD
---

AWS offers several services for every job. Teams that choose by familiarity or hype produce a long tail of unmaintained, expensive and unsafe infrastructure; teams forced to ask permission for every choice slow to a crawl. This guide sets defaults: for each workload category it names the default service, the conditions that justify an alternative, and the conditions that rule options out. Choosing the default needs no review. Choosing something else needs a short written rationale in the design document, and some choices are one-way doors that deserve a full design review.

> **Tenet:** Choose boring, managed, and the least operational burden that meets the requirement. Spend innovation budget on the product, not on running databases.

## In 60 seconds

- **Why it matters:** A team chose Kafka for 50 messages per second and now runs brokers that a queue service would handle for a few dollars with no operations.
- **What you do:**
    1. Name your compute, data store, messaging and edge services in the design document.
    2. Use the default for the category; write a rationale to deviate.
    3. Pick the most managed option: serverless, then containers, then instances.
    4. Default relational data to Aurora or RDS; use DynamoDB for known key-based access.
    5. Write an architecture decision record (ADR) and review for one-way-door choices.
- **Where it fits:** Apply it at EWP design, when you choose services; it applies now to new AWS work, and migrated workloads pick their AWS targets with this guide before build (see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)).
- **Start with:** [ADR Template](../09-templates/adr-template.md): record one-way-door choices in this format.

## Why this matters

A team picks MSK for a workload that publishes 50 messages per second because "Kafka scales". They now operate broker upgrades, partition rebalancing, ACLs and a three-broker minimum bill of several thousand dollars a month, to do what SQS plus SNS would do for a few dollars with no operations. Another team picks DynamoDB for a reporting workload needing ad hoc joins and spends a year building secondary indexes and exports to answer questions a relational database answers in a query. Both teams made reasonable local choices and expensive global ones. Defaults capture the experience of the platform so each team does not rediscover it.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Design documents state the chosen service for compute, data store, messaging and edge, citing this guide's default or giving the rationale for deviation. | Design review checklist (see [Design Review Process](../06-architecture-governance/design-review-process.md)) |
| Must | Choose the most managed option that meets requirements (serverless before containers before instances); self-managed software on EC2 needs a documented reason. | Config inventory report of EC2 hosting databases, queues or caches; architecture review |
| Must | Only services on the Approved Services list (TBD, maintained by the platform team) are enabled in Prod OUs; others sit in Sandbox until reviewed. | SCP allow-list per OU where adopted, or Service Catalog; quarterly service usage report from Cost Explorer |
| Must | Relational data defaults to Aurora (PostgreSQL-compatible) or RDS; DynamoDB is chosen when access patterns are known, key-based and need single-digit-millisecond latency at scale. | Design review; Config rules on engine and Multi-AZ |
| Must | Every production data store runs Multi-AZ with automated backups per the baselines in [Security and Network Baselines](security-and-network-baselines.md). | Config `rds-multi-az-support`, `dynamodb-pitr-enabled`; Security Hub RDS.5 |
| Should | Prefer Graviton (arm64) instance families and Fargate or Lambda on arm64 for new workloads unless a dependency blocks it. | Compute Optimizer and cost report; CI build matrix |
| Must | One-way-door choices (primary data store, messaging backbone, container orchestrator, identity model) receive a design review and an ADR. | ADR log entry linked in the design document; see [ADR Log](../06-architecture-governance/adr-log.md) |
| Should | Event buses and queues have a documented schema and versioning approach; messaging choices state delivery semantics (at-least-once vs exactly-once) and ordering needs. | Design review; schema registry or EventBridge schema discovery |
| Must | Public HTTP APIs use API Gateway or an ALB with WAF; direct instance exposure is not allowed. | Config and Security Hub controls from the network baseline |
| Should | Re-evaluate service choices at each Well-Architected Review; if scale or access patterns changed by 10x, revisit. | WAR record; see [Well-Architected Reviews](well-architected-reviews.md) |

## How it works

### Compute

| Service | Use when | Avoid when | Default for | Rough cost shape |
|---------|----------|-----------|-------------|------------------|
| Lambda | Event-driven, spiky or low-volume, short work under 15 min, glue code | Sustained high CPU, long-running, latency below tens of ms with cold-start sensitivity (consider provisioned concurrency), very large payloads | Event handlers, async processing, APIs under moderate steady load | Per request and GB-second; cheap at low volume, expensive at sustained high volume |
| ECS on Fargate | Containerized services and batch with no node management | GPU, extreme density cost optimization, privileged containers | Default for long-running services | Per vCPU-second and GB-second; more than EC2 per unit, far less ops |
| ECS on EC2 | Steady high utilization, GPU, specialized hardware | Small teams without capacity management ability | Large steady fleets with commitments | Lowest per-unit with Savings Plans; you manage hosts and AMIs |
| EKS | Need Kubernetes API, portability, operators, existing K8s skills at scale | Few services, small teams (control plane and addon burden) | Platform-level orchestration, ML platforms | Control plane fee plus nodes plus operational skill |
| EC2 | Legacy lift-and-shift, licensed software, specific kernel or hardware needs | Anything that fits a managed option | Rare, with justification | Cheapest raw compute with commitments; highest operational cost |
| App Runner / Beanstalk | Simple web apps, quick start | Complex networking or scale | Prototypes only | Convenience premium |
| Batch / Step Functions | Orchestrated or queued jobs; workflows with retries and state | Simple single-step handlers | Long workflows, ETL orchestration | Per state transition or per compute |

Decision flow:

```diagram
caption: First question | Else | Else | Else | Else
stages: Lambda ~ event-driven or spiky, work under 15 min, fits Lambda limits | ECS on Fargate ~ long-running service or container workload, no K8s requirement | EKS ~ need Kubernetes (operators, CRDs, existing platform) | ECS or EKS on EC2 ~ GPU, special hardware or very high steady utilization (Graviton or GPU nodes) | EC2 ~ legacy or licensed software, with an exit plan
```

Numbers to remember: Lambda max 15 minutes, 10 GB memory, 10 GB container image, payload 6 MB synchronous, default regional concurrency 1,000 (request increases ahead of launches). Fargate task up to 16 vCPU and 120 GB. At roughly sustained 25 to 40 percent or more utilization of an instance, EC2 with a Savings Plan usually beats Lambda on cost; re-run the math before migrating.

### Databases

| Service | Use when | Avoid when | Default for | Notes |
|---------|----------|-----------|-------------|-------|
| Aurora (PostgreSQL or MySQL compatible) | Relational with transactions, joins, reporting reads, up to tens of thousands of QPS, fast failover | Simple key-value at extreme scale; tiny dev workloads (use RDS or Serverless v2 min) | Default relational | Multi-AZ storage, up to 15 replicas, failover typically under 30 s |
| RDS (PostgreSQL, MySQL, SQL Server, Oracle) | Engine-specific features or licensing, smaller workloads | Needing Aurora scale features | Relational with licensing constraints | Multi-AZ standby; single writer |
| DynamoDB | Known key-based access patterns, massive scale, serverless ops, single-digit ms latency, global tables | Ad hoc queries, many-to-many relations, heavy analytics | Default NoSQL, session and entity stores | Model access patterns first; on-demand for unpredictable, provisioned plus autoscaling for steady |
| ElastiCache (Redis OSS, Valkey) / MemoryDB | Caching, rate limiting, leaderboards, sub-ms reads; MemoryDB when Redis is the durable store | As the system of record (ElastiCache) | Default cache | Cache invalidation and stampede design required, see [Caching](../03-scaling-and-reliability/caching.md) |
| OpenSearch Service | Full-text search, log analytics, vector search | Primary transactional store; low-volume simple lookups | Search and log analytics | Needs shard sizing and index lifecycle; three-node minimum for HA |
| Redshift / Athena | Analytics warehouse and query-in-place on S3 | OLTP | Analytics | Athena for ad hoc and infrequent; Redshift for steady BI |
| Timestream for InfluxDB, Neptune, Keyspaces, DocumentDB | Specific time-series, graph, Cassandra or Mongo compatibility needs. Timestream for LiveAnalytics has been closed to new customers since 20 June 2025; use Timestream for InfluxDB for new time-series work (verify against current AWS documentation) | Anything a default covers | By exception | One-way door; ADR required |

Data store choices are among the hardest to reverse; follow [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md) and write an ADR.

Rules of thumb: Aurora with 2 instances in 2 AZs gives failover in tens of seconds; DynamoDB item limit is 400 KB and a partition handles about 3,000 read units and 1,000 write units per second, so key design matters more than table size; use RDS Proxy or Data API for Lambda connection management.

### Messaging and streaming

| Service | Use when | Avoid when | Default for | Semantics |
|---------|----------|-----------|-------------|-----------|
| SQS Standard | Decouple producers and consumers, work queues, buffering | Strict ordering, pub-sub fan-out | Default work queue | At-least-once, best-effort order, effectively unlimited throughput |
| SQS FIFO | Ordering per group, dedup within 5 minutes | Throughput beyond 300 msg/s per API (3,000 with batching, higher with high-throughput mode) without need | Ordered per-entity work | Exactly-once processing within dedup window |
| SNS | Fan-out to many subscribers, mobile push, email | Replay needed | Default pub-sub fan-out (SNS to SQS) | At-least-once; filtering policies |
| EventBridge | Event routing across services and accounts, SaaS events, scheduled rules, schema registry | High-volume streaming (limited throughput per bus), strict ordering | Default domain event bus | At-least-once, content-based routing, archive and replay |
| Kinesis Data Streams | Ordered per-shard streaming, replay up to 365 days, real-time analytics, multiple consumers | Simple queueing | Telemetry and clickstream | 1 MB/s or 1,000 records/s per shard write; on-demand mode available |
| MSK (Kafka) | Existing Kafka ecosystem, very high throughput with long retention, Kafka Connect | Small teams, low volume, no Kafka skills | By exception for Kafka-compatibility needs | You manage topics, partitions, upgrades; MSK Serverless reduces some ops |
| Step Functions | Orchestrating multi-step workflows with retries and human approval | Simple event routing | Long-running workflows | Standard (exactly-once, long) or Express (high volume, at-least-once) |

Always pair queues with a dead-letter queue and an alarm on age of oldest message; see [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md).

### Storage

| Service | Use when | Avoid when | Default for |
|---------|----------|-----------|-------------|
| S3 (Standard, Intelligent-Tiering, IA, Glacier tiers) | Objects, data lakes, backups, static assets; 11 nines durability | Low-latency block or POSIX workloads | Default object store; Intelligent-Tiering when access is unknown |
| EBS (gp3 default, io2 for high IOPS) | Block storage for EC2 and databases you must run on EC2 | Shared file access | Instance volumes |
| EFS | Shared POSIX file system across instances or tasks | Cost-sensitive large archives, high-latency tolerant (use S3) | Shared config, CMS, ML shared data |
| FSx (Windows, Lustre, ONTAP, OpenZFS) | Windows file shares, HPC, NetApp migration | General file needs | Specialized |
| AWS Backup / S3 Glacier | Retention and compliance | Active data | Archive |

Defaults: S3 versioning on for important buckets, lifecycle rules to transition to Infrequent Access after 30 days and expire noncurrent versions, gp3 instead of gp2 (about 20 percent cheaper with baseline 3,000 IOPS).

### API Gateway versus ALB

| Criterion | API Gateway (REST / HTTP) | ALB |
|-----------|--------------------------|-----|
| Best for | Public or partner APIs needing auth, throttling, usage plans, request validation, API keys, Lambda integration | HTTP services on containers or instances, internal and external, WebSockets and gRPC |
| Auth | Cognito, JWT authorizers, Lambda authorizers, IAM, mTLS | OIDC and Cognito authentication actions; WAF |
| Throttling and quotas | Built-in per-stage, per-key | None built-in (use WAF rate rules and app-level) |
| Cost at volume | About USD 1.00 per million (HTTP API), 3.50 (REST) | LCU-based; cheaper at high sustained throughput |
| Latency overhead | Tens of ms (REST), lower for HTTP APIs | Low single-digit ms |
| Limits | 29-second integration timeout by default for REST (adjustable per integration; higher with some modes), payload 10 MB | Idle timeout up to 4000 s configurable; large payloads |
| Default | API Gateway HTTP API for Lambda-backed APIs; REST API when you need usage plans, API keys or WAF per stage features | ALB for container and instance-backed services, and internal APIs |

Do not stack both without reason: API Gateway in front of an ALB through a VPC link is justified by external API product features (keys, plans), not by habit.

### Choosing and recording

1. Start from requirements: read and write ratio, access patterns, latency and throughput at p50 and p99, consistency, data volume now and in 2 years, ops capacity of the team, compliance.
2. Pick the default for the category. Deviate only when a requirement rules the default out (state which one).
3. Prototype a realistic load before committing to a one-way-door choice; record numbers in the design document and the ADR.
4. Check the Approved Services list, quotas (Service Quotas) and the team's on-call ability to support it.

## Trade-offs and decisions

| Tension | Lean toward | Because |
|---------|-------------|---------|
| Serverless vs containers | Serverless for variable load; containers for steady | Per-request pricing wins at low and spiky volume, loses at sustained load |
| Managed vs self-managed | Managed | Undifferentiated operations drain team time; self-manage only with a measurable edge |
| Portability vs integration | Accept managed lock-in for core data and messaging unless a regulatory or contractual need exists | Portability layers cost more than most migrations; keep business logic cloud-agnostic, not infrastructure |
| Single-table DynamoDB vs relational | Relational unless access patterns are narrow and stable | Cost of changing access patterns in DynamoDB is high |
| Event bus vs queue | EventBridge for domain events and routing; SQS for work distribution | Different guarantees and consumption styles |
| Kinesis vs MSK | Kinesis unless Kafka ecosystem is required | Lower operations |

## Anti-patterns

> **Anti-pattern:** Resume-driven architecture: picking a service because the team wants to learn it. Learning belongs in Sandbox and in a funded pilot, not in a Tier-1 launch.

- Running a database on EC2 "for control". You now own patching, failover and backups; an RDS or Aurora outage is usually smaller than your first self-managed one.
- Lambda calling Lambda synchronously in chains: compounding latency, costs and failure modes. Use Step Functions or events.
- EKS for three services. The control plane, add-ons and upgrade cadence are a full-time platform concern.
- DynamoDB scans in the request path; Aurora with thousands of connections from Lambda without a proxy.
- One giant SNS topic for all events with no schema discipline.
- Choosing a service outside the Approved list in Prod with no support plan, then discovering it lacks Config or Security Hub coverage.

## Worked example

Requirement: an order-intake API receives up to 200 requests per second at peak (average 20), validates a payload, stores the order, and notifies three downstream systems; p99 under 300 ms for the write acknowledgement; downstream work may take minutes.

Choices: API Gateway HTTP API with a JWT authorizer fronts a Lambda (arm64) that validates and writes to DynamoDB (on-demand; key `customerId` plus `orderId`; access patterns are get-by-id and list-by-customer), then publishes an `OrderPlaced` event to EventBridge. Rules route the event to three SQS queues (one per downstream system) with DLQs and alarms on queue age; consumers run on Fargate where they need long-lived connections and on Lambda otherwise. Reporting runs from a DynamoDB export to S3 queried by Athena, not from the table. Why not alternatives: Aurora would work but the access patterns are key-based and the load spiky, so DynamoDB removes capacity management; MSK is rejected because 200 events per second needs no partitions or brokers; an ALB with ECS would also work but costs a constant floor and needs scaling policy. Cost estimate at average load is a small number of dollars per day for API, Lambda and DynamoDB; the estimate goes in the design document per the cost standard in [Tagging and Cost Governance](tagging-and-cost-governance.md). Recorded in an ADR because the order store is a one-way door.

## Review questions a Bar Raiser will ask

- Which default does this deviate from, and which requirement forced it?
- What is the operational burden of this choice, who is on call for it, and does the team have the skill?
- What does it cost at 1x, 10x and 100x load, and at what point does the choice flip?
- How hard is it to change this decision in 18 months, and have we written an ADR?
- What happens to this design when the service has a regional impairment?
- Which quotas will we hit first?

## Related pages

- [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md)
- [Architecture Styles](../02-system-design/architecture-styles.md)
- [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md)
- [Caching](../03-scaling-and-reliability/caching.md)
- [Load Balancing](../03-scaling-and-reliability/load-balancing.md)
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
- [Technology Radar](../06-architecture-governance/technology-radar.md)
- [Security and Network Baselines](security-and-network-baselines.md)
