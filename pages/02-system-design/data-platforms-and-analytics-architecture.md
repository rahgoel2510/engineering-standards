---
title: Data Platforms and Analytics Architecture
labels: system-design, data-platform, analytics, streaming, governance
status: draft
owner: TBD
---

Operational databases run the product; data platforms answer questions about it. The two have opposite workloads, and mixing them is how reports take down checkout. This page covers the split between transactional (OLTP) and analytical (OLAP) systems, the lake, warehouse and lakehouse choices, batch versus streaming, change data capture (CDC), data contracts and governance. It comes up when a team wants dashboards, machine-learning features, audit reporting or a data product built on service data, and whenever someone proposes "just querying the production replica".

> **Tenet:** Analytics reads facts that services publish, through contracts, from a store built for analytics. It never reaches into another service's database.

## In 60 seconds

- **Why it matters:** A month-end report ran on the orders replica and delayed replication by 40 minutes. Later, a renamed column left revenue dashboards wrong for nine days.
- **What you do:**
    1. Run analytics on a separate analytical store, never on primary operational databases.
    2. Publish data through a versioned contract naming owner, schema, freshness and quality.
    3. Give every dataset an owner, a classification and a retention rule.
    4. Make pipelines safe to re-run, with quality checks that fail loudly.
    5. Keep raw data unchanged so you can rebuild derived layers.
- **Start with:** [Data Storage and Modeling](data-storage-and-modeling.md), to choose the operational store the analytics will read from.
- **Where it fits:** Use it when you describe data movement in the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a finance team runs a month-end report directly against the orders database replica. The query scans 400 million rows, saturates the replica and delays replication by 40 minutes, so the support tool shows stale order status all afternoon. Months later, the orders team renames a column; the nightly export silently produces nulls and revenue dashboards are wrong for nine days before a customer notices. Neither team did anything unreasonable by local standards. The system had no contract between producer and consumer, no analytical store and no owner for the data after it left the service.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Analytical workloads run on a separate analytical store or replica built for them; they do not query primary operational databases | Architecture review; database access audit |
| Must | Data leaves a service through a published interface (CDC stream, event, or export) with a versioned data contract naming owner, schema, semantics, freshness and quality expectations | Contract registry; schema compatibility check in CI |
| Must | Every dataset has a named owner, a classification (public, internal, confidential, restricted) and a retention rule; personal data is tagged and discoverable | Data catalog completeness report; governance review |
| Must | Pipelines are idempotent and re-runnable, with data quality checks (row counts, null and range checks, freshness) that fail loudly rather than load bad data | Pipeline tests; data quality dashboard; alert on failed checks |
| Should | Freshness and quality targets (SLOs) are defined per data product and monitored, with an on-call route to the owning team | SLO dashboard; data product register |
| Should | Raw data is retained immutably so downstream layers can be rebuilt; derived layers are reproducible from raw plus code | Storage policy review; rebuild drill result |

## Core concepts

- **OLTP.** Online transaction processing: many small reads and writes, strict consistency, low latency, row-oriented. The system of record for the product.
- **OLAP.** Online analytical processing: few large scans and aggregations over many rows and few columns, column-oriented, tolerant of seconds to minutes.
- **Data lake.** Cheap object storage holding raw and semi-structured data in open file formats, processed by engines on demand.
- **Data warehouse.** A managed, columnar, SQL-first store with strong schema, governance and performance for BI.
- **Lakehouse.** A lake with table formats that add transactions, schema evolution and SQL performance on object storage (open table formats such as Apache Iceberg, Delta Lake, Apache Hudi).
- **CDC.** Change data capture: reading the database's change log to emit every insert, update and delete as an event, without querying tables.
- **Data contract.** An explicit, versioned agreement on schema, meaning, quality and freshness between a producer and its consumers.
- **Data product.** A dataset owned like a service: documented, quality-monitored, with consumers and SLOs.
- **Medallion layers.** A common naming for raw (bronze), cleaned and conformed (silver), and business-ready (gold) layers.

## OLTP versus OLAP

| Dimension | OLTP | OLAP |
|-----------|------|------|
| Purpose | Run the product | Understand and learn from the product |
| Access pattern | Point reads and writes, short transactions | Scans, joins and aggregations over large ranges |
| Storage layout | Row-oriented | Column-oriented |
| Latency target | Milliseconds | Seconds to minutes |
| Consistency | Strong, ACID | Often eventual, snapshot by load time |
| Concurrency | Thousands of small queries | Tens of big queries |
| Schema | Normalized, owned by service | Modeled for questions (star schema, wide tables) |
| Typical services | Aurora, RDS, DynamoDB, Azure SQL, Cosmos DB | Redshift, Athena, Azure Synapse, Microsoft Fabric, Snowflake, BigQuery (verify current offerings) |

Selection of the operational store is covered in [Data Storage and Modeling](data-storage-and-modeling.md). Separation protects both sides: analytics cannot hurt checkout, and the analytical model can be shaped for questions instead of transactions.

## Lake, warehouse and lakehouse

| Option | Strengths | Weaknesses | Choose when |
|--------|-----------|-----------|-------------|
| Warehouse | Fast SQL, governance, simple for analysts, concurrency scaling | Cost grows with data and compute; weaker for unstructured data and machine learning | Primarily structured BI and reporting, small data team |
| Lake | Cheapest storage, any format, flexible compute | Governance and quality by discipline, small-file and performance problems, "data swamp" risk | Raw retention, machine learning, semi-structured and large-volume data |
| Lakehouse | One copy, open formats, transactions on files, good for both BI and ML | Younger tooling, more design choices, table maintenance (compaction, vacuum) | Mixed BI and ML needs, avoiding vendor lock-in on data format, large data volume |
| Warehouse over lake (federated) | Query without copying | Latency and cost surprises, weaker performance | Occasional queries over archives |

Cloud mapping (verify current naming): AWS S3 plus Glue Data Catalog, Athena, Redshift, Lake Formation, EMR; Azure Data Lake Storage Gen2, Synapse, Microsoft Fabric, Purview, Databricks. Both clouds support open table formats; check current engine support before committing.

The flow below follows data from the operational services through the platform layers to the people who query it.

```flow
title: Reference data platform flow
caption: Services publish, the platform stores raw, transforms, and serves. Click a stage for details.
lanes: Producers | Platform | Consumers
stage: Operational services
  lane: Producers
  icon: code
  purpose: Each service owns its transactional (OLTP) stores.
stage: Change capture and events
  lane: Producers
  icon: flag
  purpose: Change data capture and versioned contracts publish data to the platform.
stage: Raw zone
  lane: Platform
  icon: cloud
  purpose: Keep an immutable copy in object storage.
stage: Curated layers
  lane: Platform
  icon: build
  purpose: Data is cleaned first, then made business-ready.
stage: Serving
  lane: Consumers
  icon: chart
  purpose: A warehouse and business intelligence (BI) tools serve the results.
```

A catalog, lineage, access policy, quality checks and cost tags apply across every layer.

Guidance:

- **Keep raw immutable.** Land data as it arrived, partitioned by arrival date. Everything downstream is rebuildable.
- **Prefer open file and table formats** (Parquet plus an open table format) for the durable layer. Engines change faster than data.
- **Do not build a lake without a catalog.** Without schemas, owners and discoverability, the lake is a swamp.
- **Start with a warehouse** if the team is small and data is structured; add a lake or lakehouse when volume, variety or ML needs justify it.

## Batch versus streaming

| Aspect | Batch | Micro-batch | Streaming |
|--------|-------|-------------|-----------|
| Latency | Minutes to hours | Seconds to a minute | Sub-second to seconds |
| Complexity | Lowest | Medium | Highest (state, ordering, late data, exactly-once semantics) |
| Cost shape | Pay while running, easy to schedule off-peak | Moderate | Always on |
| Reprocessing | Rerun the job | Rerun the window | Replay from the log; requires retention |
| Fit | Reporting, finance close, model training | Operational dashboards | Fraud, alerting, personalization, real-time features |

Rules:

- **Ask for the freshness number first.** "Real-time" usually means "within 5 minutes", which is micro-batch. Streaming earns its cost when decisions lose value within seconds.
- **Design for late and duplicate events.** Use event time, watermarks and idempotent writes with deterministic keys.
- **Use a replayable log** (Kinesis, Kafka, Azure Event Hubs, Managed Streaming for Apache Kafka) as the backbone, with retention long enough to rebuild a consumer. Details in [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md) and [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md).
- **Lambda and kappa architectures.** Running both a batch and a streaming path doubles the logic; prefer one engine that handles both, or a single streaming path with replay, when the tools allow it.

## Change data capture

CDC turns the operational database's own log into a stream of changes.

| Approach | How | Pros | Cons |
|----------|-----|------|------|
| Log-based CDC | Read write-ahead or binary log (for example AWS DMS, Debezium, Azure Data Factory with CDC, native replication) | Low load on the source, captures deletes, ordered per row | Couples to the physical schema; initial snapshot needed; log retention must cover consumer lag |
| Query-based (timestamp column) | Poll for rows changed since last run | Easy to build | Misses deletes, loads the source, depends on reliable timestamps |
| Outbox pattern | Service writes events to an outbox table in the same transaction; relay publishes them | Events are explicit business facts, decoupled from schema | Service must implement it; see [Consistency and Distributed Transactions](consistency-and-transactions.md) |
| Application events | Service publishes domain events | Clearest semantics | Only what the service chooses to emit |

Prefer outbox or domain events when the meaning matters (an "order placed" fact), and log-based CDC when you need complete table replication for analytics. Do not expose raw table-change streams as a public contract: consumers would couple to your internal schema. Put a transformation or contract layer between them.

## Data contracts

A data contract turns "the export" into an interface.

| Element | Content |
|---------|---------|
| Owner and contact | Team and on-call route |
| Schema | Fields, types, nullability, keys, in a schema registry |
| Semantics | What each field means, units, time zone, how deletes appear |
| Quality | Completeness, uniqueness, valid ranges |
| Freshness | Maximum delay, for example available within 15 minutes of event |
| Compatibility | Rules for change: additive allowed, breaking requires new version and notice period |
| Classification | Data class, personal data fields, retention |

Enforce in CI: producers cannot merge a schema change that breaks compatibility with registered consumers, and a contract test runs against sample data. This is the same discipline as API versioning in [API Design](api-design.md), applied to data.

## Governance

| Area | Practice |
|------|----------|
| Ownership | Every dataset has an owning team; orphan datasets are archived on a schedule |
| Classification and access | Tag columns by sensitivity; grant access through roles and policies (Lake Formation, Purview, warehouse grants), column and row level where needed |
| Privacy | Locate personal data, support deletion and retention across lake layers (hard in immutable stores: design deletion path up front, for example with table formats that support deletes or by keeping personal data separable) |
| Lineage | Record where each dataset came from and who uses it, so changes can be impact-assessed |
| Quality | Automated checks in pipelines; failed checks block publication |
| Cost | Tag by team and dataset; track storage and query cost per consumer; set budgets |
| Retention | Raw and derived retention rules by class; legal holds possible |
| Tenant boundaries | In multi-tenant products, tenant ID is a column in every dataset with row-level access; see [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md) |

Governance that depends on a quarterly review will not keep up. Put the checks in the pipeline and the catalog.

## Worked example

A marketplace needs order analytics for finance (daily), seller dashboards (within 5 minutes) and a fraud model (within seconds).

1. **Separation.** Orders runs on a relational database owned by the orders team. Analytics never connects to it directly.
2. **Capture.** Orders publishes domain events through an outbox for "order placed", "order paid" and "order refunded" with a versioned contract; log-based CDC replicates two reference tables for the warehouse.
3. **Backbone.** Events land on a managed streaming service with 7 days of retention and are also written to the raw zone in object storage, partitioned by event date.
4. **Layers.** Raw (immutable), cleaned (deduplicated by event ID, typed), curated (orders fact table, seller dimension).
5. **Serving.** A warehouse serves finance and BI. Seller dashboards read a 5 minute micro-batch aggregate. The fraud model reads features from a streaming job with a 2 second target, replayable from the log.
6. **Contracts and quality.** Schema registry blocks breaking changes in CI; each pipeline checks row counts against source within 0.5 percent, null rates on keys, and freshness; failed checks page the data owner.
7. **Governance.** Buyer email and address are tagged restricted, masked for analysts by policy; deletion requests propagate through a daily job that rewrites affected partitions.
8. **Cost.** Warehouse compute is auto-suspended off-hours; raw data moves to infrequent-access storage after 90 days (verify storage classes and pricing against current documentation).

## Trade-off table

| Decision | Benefit | Cost |
|----------|---------|------|
| Separate analytical store | Protects production, models for questions | Copy cost, freshness lag |
| Open table formats | Portability, engine choice | Maintenance jobs and design discipline |
| Streaming over batch | Low latency | Operational complexity and always-on cost |
| Log-based CDC | Complete, low load | Schema coupling, operational effort |
| Data contracts | Prevents silent breakage | Producer overhead and process |
| Raw immutable retention | Rebuildable, auditable | Storage cost; privacy deletion complexity |

## Numbers to know

| Item | Value |
|------|-------|
| Columnar file target size | Commonly 128 MB to 1 GB per file; avoid millions of tiny files |
| Typical batch window for finance | Daily, with a defined completion time |
| "Real-time" in practice | Often 1 to 5 minutes; confirm the freshness number |
| Streaming retention | Longer than the longest consumer outage plus rebuild time |
| Reconciliation tolerance | Set per dataset (for example under 0.5 percent for operational analytics, exact for finance) |
| Storage and query prices, service quotas | Verify against current provider documentation |

## Anti-patterns

> **Anti-pattern:** Pointing BI tools at the production database replica "just for now". It becomes permanent and then takes down the product.

- **Shared database as integration.** Analytics reading another service's tables directly and freezing its schema.
- **Data swamp.** A lake with no catalog, no owners and no quality checks.
- **Dashboard-driven pipelines.** Each dashboard has its own bespoke extract, so metrics disagree.
- **Raw CDC as a public API.** Consumers coupled to internal table names.
- **Streaming for its own sake.** Always-on infrastructure for a report read once a day.
- **No replay.** Pipelines that cannot be rerun, so a bug means permanent data loss.
- **Quality by hope.** Bad data loads silently and is discovered by an executive.
- **Governance as a spreadsheet.** Ownership and classification maintained by hand and instantly stale.

## Review questions a Bar Raiser will ask

- Which workloads are operational and which are analytical, and how are they separated?
- What is the required freshness for each consumer, and what does it cost to meet it?
- Is there a data contract, who owns it, and what stops a breaking change?
- How does data get out of the service, and does the consumer depend on internal schema?
- Can you rebuild every derived layer from raw data, and when did you last do it?
- How are late, duplicate and out-of-order events handled?
- Where is personal data, how is access controlled, and how does a deletion request reach every layer?
- Who is paged when the data is wrong or late?

## Related pages

- [Data Storage and Modeling](data-storage-and-modeling.md)
- [Consistency and Distributed Transactions](consistency-and-transactions.md)
- [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md)
- [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md)
- [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md)
- [Multi-Cloud Portability and Vendor Risk](multi-cloud-portability-and-vendor-risk.md)
