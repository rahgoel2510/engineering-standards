---
title: Data Storage and Modeling
labels: data, system-design, dynamodb, rds
status: draft
owner: TBD
---

Data outlives code. The choice of store, the access patterns it serves and the shape of keys are among the hardest decisions to reverse, because migration means moving live data while the system runs. This page covers how to choose between relational, key-value, document, wide-column, graph, search, time-series and object stores on AWS, how to model for the access patterns, how indexes and partition keys behave, and how to plan for schema evolution, retention and durability. It comes up in every design where data is persisted, which is every design.

> **Tenet:** Choose the store from the access patterns, not from habit. List the queries first, then the model, then the database. Keys and partitioning are one-way doors; treat them accordingly.

## Why this matters

Scenario: a team stores events in DynamoDB keyed by `date` because "we always query by day". All writes for today land on one partition, throttling at 1 000 WCU per second while the table's provisioned capacity sits mostly idle. Fixing it means a new key design and a data migration of 2 billion items under live traffic. A thirty-minute access-pattern exercise (writes per second per key, queries needed) would have shown the hot partition in the design phase. The opposite error: a team forces a graph-shaped problem into relational joins that need eight self-joins and times out at 100 000 rows.

## The standard

| ID | Level | Statement | Verified by |
|----|-------|-----------|-------------|
| STD-DATA-001 | Must | The design document lists every access pattern (query, frequency, latency target, consistency need) and maps each to a key or index before a store is chosen | Design review gate |
| STD-DATA-002 | Must | Each store of record declares its durability, backup (PITR and cross-account copy), and RPO/RTO consistent with its tier | AWS Backup report, ORR; see [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md) |
| STD-DATA-003 | Must | Partition keys have high cardinality and even access; hot-key risk and mitigation are documented | Design review, DynamoDB Contributor Insights |
| STD-DATA-004 | Must | Schema changes follow expand and contract (additive first, migrate, then remove) and are backward compatible with the previous app version | CI migration lint, review |
| STD-DATA-005 | Must | Data is encrypted at rest (KMS) and in transit, and classified; PII has a documented retention and deletion path | Config rule, security review |
| STD-DATA-006 | Should | Every dataset has a retention policy (TTL, lifecycle) and unbounded growth is alarmed | Dashboard, lifecycle rules |
| STD-DATA-007 | Must | Databases are not shared across services; access is through the owning service | IAM policy, network rules |
| STD-DATA-008 | Should | Connection counts are budgeted (instances x pool size under 80 percent of max) and a pooler (RDS Proxy) is used for Lambda and large fleets | Capacity model |

## Core concepts

- **Access pattern.** A specific query or write: "get orders for customer C in the last 30 days, newest first, p99 under 20 ms".
- **Primary key / partition key / sort key.** In key-value and wide-column stores, the partition key decides placement; the sort key orders items within a partition and supports range queries.
- **Index.** A secondary structure that speeds a query at the cost of write amplification and storage. B-tree (relational), GSI/LSI (DynamoDB), inverted index (search).
- **Normalization vs denormalization.** Normalize to avoid anomalies in relational stores; denormalize in NoSQL to serve queries without joins, accepting duplicated data and update complexity.
- **ACID vs BASE.** ACID: atomic, consistent, isolated, durable transactions. BASE: basically available, soft state, eventually consistent.
- **OLTP vs OLAP.** Transaction processing (many small reads and writes) versus analytics (large scans and aggregations). Do not run both on one database.
- **Durability.** Probability of not losing committed data. S3: designed for 99.999999999 percent annual durability. EBS io2: 99.999 percent. Multi-AZ replication protects against infrastructure loss, not against logical errors.

## Choosing a store

| Store | AWS service | Use when | Avoid when | Notes |
|-------|-------------|----------|-----------|-------|
| Relational | Aurora (PostgreSQL/MySQL), RDS | Complex queries and joins, transactions across rows, reporting-friendly, known entity relationships | Single-digit ms at huge scale with simple access, unbounded write scale | Scale up and read replicas; sharding is manual; Aurora up to 128 TiB, 15 replicas |
| Key-value / wide item | DynamoDB | Known access patterns, massive scale, predictable single-digit ms, serverless ops | Ad hoc queries, many-to-many with unknown patterns, large joins | On-demand or provisioned; GSIs; Global Tables; 400 KB item limit |
| In-memory | ElastiCache (Redis/Valkey), MemoryDB | Caches, sessions, leaderboards, rate limit counters; MemoryDB when Redis must be durable | Primary store of record (ElastiCache) | See [Caching](../03-scaling-and-reliability/caching.md) |
| Document | DocumentDB (MongoDB-compatible), DynamoDB | Flexible nested documents, content, catalogs | Heavy relational joins | DocumentDB has cluster-based scaling |
| Search | OpenSearch | Full-text, relevance ranking, faceting, log analytics | System of record, strong transactions | Eventually consistent derived index |
| Graph | Neptune | Relationship-heavy traversals (fraud, recommendations, identity graphs) | Simple lookups | Different query languages (Gremlin, openCypher, SPARQL) |
| Time series | Timestream | Metrics and IoT with time-based queries and retention tiers | General OLTP | Check current service availability and roadmap |
| Wide-column | Keyspaces (Cassandra-compatible) | Cassandra workloads with managed ops | New designs where DynamoDB fits | |
| Object | S3 | Files, blobs, data lake, backups; cheap and durable | Low-latency random updates, small records | Strong read-after-write consistency since 2020; 5 TB object max |
| Ledger | QLDB (check current status before use) or append-only tables | Verifiable history | | Confirm service lifecycle before adopting |
| Warehouse | Redshift, Athena over S3 | Analytics, BI | OLTP | Separate from operational stores |

Default order of consideration: S3 for objects; DynamoDB for known key access at scale; Aurora PostgreSQL for relational needs; ElastiCache for caching; OpenSearch for search; others by justified need. See [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md). A new technology outside this list is a design review decision with an ADR, since operating a new database engine is a long-term cost.

## Modeling

### Relational modeling

Normalize to third normal form for the system of record; use surrogate keys (UUIDv7 or ULID for index locality, avoid random UUIDv4 as clustered key on large tables), foreign keys where integrity matters, and explicit constraints. Index for the queries you run: composite indexes ordered by equality then range columns; covering indexes for hot queries; avoid more than about 5 to 8 indexes on write-heavy tables (each insert updates all). Use `EXPLAIN ANALYZE` on production-sized data. Partition large tables by time or tenant (Postgres declarative partitioning) to keep indexes small and drop old data cheaply. Keep transactions short; set statement and lock timeouts.

### DynamoDB modeling (single-table or few-table)

Process: list access patterns, choose partition and sort keys that satisfy the most critical ones, add GSIs for the rest, and shape items so one query returns what a screen needs.

| Entity | PK | SK | Notes |
|--------|----|----|-------|
| Customer | `CUST#123` | `PROFILE` | Get profile |
| Order | `CUST#123` | `ORDER#2026-07-01#o-789` | Query customer's orders by date range (begins_with, between) |
| Order item | `ORDER#o-789` | `ITEM#001` | Query items in an order |
| GSI1 (status) | `STATUS#PENDING#<shard 0-9>` | `CREATED#timestamp` | Work queue by status; sharded to avoid a hot partition |

Rules: avoid scans in production paths; design for even key distribution (add a write shard suffix for hot keys); use sparse GSIs to index only relevant items; use TTL for expiry; use transactions (`TransactWriteItems`, up to 100 items, 2x cost) only where needed; choose eventually consistent reads (half the cost) unless you need strong consistency; keep items small (cost scales per 4 KB read and 1 KB write); store large payloads in S3 with a pointer. Costs: on-demand about 1.25 USD per million writes and 0.25 USD per million reads (indicative; check pricing).

### Denormalization and derived views

Duplicate data to serve queries, but keep one source of truth and update copies through events or streams (DynamoDB Streams to Lambda, CDC) with reconciliation jobs. Document the staleness. Search indexes, caches and read models are derived data: rebuildable from the source of record. See [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md).

### Polyglot persistence

Use different stores for different needs (Aurora for orders, OpenSearch for search, S3 for documents), each with a clear owner and a single system of record per dataset. Cost: operational breadth. Keep the count small; each store needs backups, monitoring, upgrade paths and on-call skill.

## Indexing and query performance

- A query should touch the index, not scan the table; latency grows with rows examined.
- Selectivity matters: an index on a boolean is rarely useful.
- Pagination with keyset conditions rather than large offsets (see [API Design](api-design.md)).
- Avoid N+1: batch reads (`BatchGetItem`, `IN` queries, joins).
- Write amplification: each index multiplies write cost; DynamoDB GSIs consume their own write capacity and are eventually consistent.
- Hot partitions: see [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md).

## Schema evolution

Expand and contract for relational changes: (1) add the new column or table nullable, (2) deploy code that writes both old and new, (3) backfill in batches with throttling, (4) switch reads, (5) stop writing old, (6) drop old after a soak period. Never rename or drop in the same release as the code change. Online DDL tools (pg_repack, gh-ost, Aurora fast DDL) avoid long locks; set `lock_timeout` to avoid blocking production. For DynamoDB: items are schemaless, so version with an attribute (`schemaVersion`) and tolerate old shapes in readers (lazy migration on read, or a backfill job). Event and API schemas follow additive-only rules.

## Retention, durability and protection

- Retention: TTL (DynamoDB), partition drops (Postgres), S3 lifecycle (transition to IA at 30 days, Glacier at 90, expire per policy). Align to legal and privacy requirements (TBD per data class).
- Backups: automated, PITR (35 days max for RDS and DynamoDB), cross-account and cross-region copies, tested restores.
- Deletion: soft delete with a retention window for user errors; hard delete workflows for privacy requests; remember to purge backups and derived copies per policy.
- Encryption: KMS customer-managed keys for sensitive data, TLS 1.2 or higher in transit, field-level encryption for the most sensitive attributes.
- Access: least-privilege IAM for DynamoDB by key condition (`dynamodb:LeadingKeys`), IAM database authentication, secrets in Secrets Manager with rotation.

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Primary store | DynamoDB | Aurora | Known patterns, huge scale, low ops | Complex queries, relational integrity |
| Key design | Composite PK/SK | Single PK | Range queries per entity | Pure lookup |
| Capacity mode | On-demand | Provisioned plus autoscaling | Spiky or unknown | Steady, predictable (cheaper) |
| IDs | Time-ordered (ULID, UUIDv7) | Random UUIDv4 | Index locality, sortable | Unpredictability needed (still consider) |
| Normalization | Normalized | Denormalized | Writes and integrity matter | Read-heavy, known queries, scale |
| Search | OpenSearch | Database LIKE queries | Relevance, facets, scale | Tiny data sets |

## Numbers to know

| Item | Value |
|------|-------|
| DynamoDB partition limits | 3 000 RCU, 1 000 WCU, 10 GB per partition |
| DynamoDB item size | 400 KB |
| DynamoDB read / write unit | 4 KB strongly consistent read (half for eventually), 1 KB write |
| DynamoDB transactions | Up to 100 items, double cost |
| Aurora storage / replicas | Up to 128 TiB; up to 15 read replicas |
| Aurora failover | Typically under 30 s |
| RDS Multi-AZ failover | About 60 to 120 s |
| S3 durability / consistency | 11 nines; strong read-after-write |
| S3 object / PUT | 5 TB max, 5 GB single PUT (use multipart above 100 MB) |
| PITR window | Up to 35 days |
| Typical indexed lookup | 1 to 5 ms relational, single-digit ms DynamoDB |

## Worked example

Order history service: 5 000 orders/s peak, query patterns: (1) get order by ID, (2) list a customer's orders newest first, (3) list orders by status for fulfillment workers, (4) search orders by free text for support.

1. Patterns 1 and 2 are key access: DynamoDB with `PK = CUST#<id>`, `SK = ORDER#<ts>#<orderId>`; a GSI on `orderId` for pattern 1 (or `PK = ORDER#id` item copy).
2. Pattern 3 is a work queue: GSI `STATUS#<status>#<shard>` / `CREATED#<ts>` with shards 0 to 9 to spread 5 000 writes per second (500 per shard, under the 1 000 WCU partition limit); workers query all shards.
3. Pattern 4 is search: stream orders via DynamoDB Streams to OpenSearch (eventually consistent, rebuildable); the index is not a store of record.
4. Sizing: 5 000 writes/s x 2 KB = 10 WCU per write = 50 000 WCU peak plus GSI writes (x2 or so); on-demand is the safe launch choice, review after 3 months of data to consider provisioned with autoscaling.
5. Durability: PITR on, daily AWS Backup copy to the backup account and secondary region, TTL not used (7-year retention to S3 Glacier via export).
6. Evolution: `schemaVersion` attribute; readers tolerate absence of new fields.

## Anti-patterns

> **Anti-pattern:** Choosing a database before listing access patterns. The database is a consequence of the queries, not the other way around.

- Time or status as the only partition key.
- DynamoDB Scan on a hot path; unbounded `LIKE '%x%'` in Postgres on large tables.
- Shared database between services.
- Using one database for OLTP and heavy analytics.
- Using a cache or search index as the system of record.
- Renaming and dropping columns in the same deploy as code changes.
- Indexes on everything, slowing writes.
- Storing large blobs in database rows instead of S3 with a pointer.
- Floating-point money; storing PII with no retention or deletion path.
- A new datastore adopted without an operator, backup plan and ADR.

## Review questions a Bar Raiser will ask

- List the access patterns with frequency and latency targets. Which key serves each?
- What is the partition key, its cardinality, and the traffic share of the hottest key?
- What is the system of record for each dataset, and how are derived copies rebuilt?
- What are RPO and RTO, and when was a restore last tested?
- How does the schema change without downtime, and can the previous app version still run?
- What is the growth rate and the retention policy? What does the table cost at 10x?
- Why this database and not one from the default list, and who will operate it?

## Related pages

- [Consistency and Distributed Transactions](consistency-and-transactions.md)
- [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md)
- [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md)
- [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md)
- [Caching](../03-scaling-and-reliability/caching.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
- [Reference: Payments and Ledger](../05-reference-architectures/payments-ledger.md)
