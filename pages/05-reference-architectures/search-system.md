---
title: Reference: Search System
labels: reference-architecture, search, indexing
status: draft
owner: TBD
---

A search system lets users find relevant documents from a large corpus by keywords, filters and sometimes meaning, in tens of milliseconds. It is a read-optimised derived view of data that lives elsewhere. That framing drives the design: the search index is never the system of record, it must be rebuildable, and the hard problems are keeping it fresh, sharding it so queries stay fast as it grows, and measuring relevance honestly. This page designs search over a product or document catalogue using an inverted index.

> **Tenet:** The index is a disposable, rebuildable projection of the source of truth. Design the rebuild first, then the incremental path.

## In 60 seconds

- **Design question it answers:** How do we let users find things fast in a huge catalogue, while keeping results fresh and permission-safe?
- **Why it matters:** A search index that cannot be rebuilt or kept in step with the source shows stale or deleted items. It can also leak content users should not see.
- **What you do:**
    1. Treat the index as a rebuildable copy; design the full rebuild first.
    2. Feed the index from a change stream of the source, not from dual writes.
    3. Size shards at 30 to 50 GB, and set mappings explicitly.
    4. Filter every query by the caller's identity so people see only allowed items.
    5. Measure relevance offline and online, and block releases that make it worse.
- **Start with:** [Event-Driven Architecture and CQRS](../02-system-design/event-driven-and-cqrs.md), for how read copies are built from events and replayed.
- **Where it fits:** Use it as a benchmark while writing the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Problem and customer

Press release: Today we launched Search. Type a few words and the best result is on the first screen in under 200 ms, spelling mistakes are forgiven, and filters narrow results instantly. When an item changes, search reflects the change within a minute, so customers never find stale or deleted content.

## Requirements

Functional:
- Full-text query with ranking, filters and facets (category, price range, date), pagination, sorting.
- Typo tolerance, prefix autocomplete, synonyms, per-language analysis.
- Per-tenant or per-user visibility filtering (security trimming).
- Index create, update, delete from source systems; full reindex without downtime.

Non-functional:

| Attribute | Target |
|---|---|
| Query latency | p50 < 50 ms, p99 < 200 ms (server side) |
| Query availability | 99.95% |
| Freshness | Updates searchable within 60 s p95; deletes within 60 s (security-relevant) |
| Throughput | 3,000 queries/s average, 10,000/s peak |
| Corpus | 500M documents, 2 KB average indexed text |
| Relevance | Tracked offline (NDCG@10) and online (click-through, zero-result rate) |
| Rebuild | Full reindex in under 12 hours with no query impact |

## Capacity estimation

- Raw corpus: 500M x 2 KB = 1 TB of source text.
- Index size: inverted index plus doc values plus stored fields is typically 1.0-1.5x source text; use 1.5 TB. With 1 replica = 3 TB; with 2 replicas for availability and read throughput = 4.5 TB.
- Shard sizing: target 30-50 GB per shard for fast recovery and merges. 1.5 TB / 40 GB = about 38, round to 40 primary shards. Each shard has about 12.5M documents.
- Query load: 10,000 queries/s peak. Each query touches all 40 shards (scatter-gather), so work per query = 40 shard-searches; total = 10,000 x 40 = 400,000 shard-searches/s at peak. Assume one shard copy handles about 1,000 shard-searches/s at p99 200 ms (an assumption for simple filtered queries; verify with a load test, and expect 200 to 500 for complex queries). Then 400,000 / 1,000 = 400 shard copies in service, which is 400 / 40 = 10 copies per shard (1 primary + 9 replicas) = 10 x 1.5 TB = 15 TB. So read throughput, not storage or availability, dictates replica count. Plan: start with 1 primary + 2 replicas (3 copies per shard, one per AZ, 4.5 TB), which serves 3 x 40 = 120 shard-copies x 1,000 = 120,000 shard-searches/s = 3,000 queries/s; reach 10,000 queries/s by caching results (a result-cache hit ratio of about 70 percent leaves 3,000 queries/s for the cluster) and tenant routing (see deep dive 2), and add replicas by autoscaling if the load test says otherwise.
- Indexing load: 500M docs with 5% daily change = 25M updates/day = 290/s average; bursts 20x (bulk imports) = 5,800/s. Bulk indexing at about 5-10K docs/s per node is available, so ingestion is not the bottleneck; refresh and merge cost is.
- Full reindex: 500M docs at 50K docs/s aggregate cluster throughput = 10,000 s = 2.8 hours; allow a 12 hour budget with throttling.
- Memory: keep hot index segments in OS page cache; rule of thumb is memory for about 50% of the hot index on data nodes plus 50% of RAM (max about 30 GB) for the JVM heap.

## API design

```text
GET /v1/search?q=wireless+headphones&filter=category:audio&filter=price:[50 TO 200]
               &sort=relevance&facets=brand,color&cursor=<opaque>&limit=20
  -> 200 { "total": 1840, "items": [ {id, title, snippet, score, ...} ],
           "facets": { "brand": [ {value, count} ] }, "nextCursor": "...", "tookMs": 41 }

GET /v1/suggest?q=wire&limit=8                 -> prefix completions
PUT /v1/index/documents/{id}                   (internal; idempotent, versioned)
DELETE /v1/index/documents/{id}
POST /v1/admin/reindex                         (internal; builds new index version)
```

Pagination: use search-after cursors (sort values of the last hit) for deep paging; offset paging past 10,000 results is rejected, because every shard must sort offset + limit hits. Index writes carry the source document's version number so out-of-order updates are discarded (external versioning).

## Data model and storage choice

- System of record: the owning service's database (for example DynamoDB or Aurora). Search never accepts writes that did not originate there.
- Search store: Amazon OpenSearch Service (managed Lucene-based engine). Document model is a denormalised projection: title, body, category, attributes, popularity signals, ACL tokens, updatedAt, version. Denormalise joins at index time, because query-time joins are expensive.
- Mappings are explicit (no dynamic mapping in production): analyzers per field, keyword vs text, doc values for facets and sorts, a `_source` kept for snippets.
- Why not the primary database: relational `LIKE` and even built-in full-text do not give scoring control, facets, typo tolerance, or horizontal read scaling at 500M documents. Why not a custom engine: the engineering cost of segments, merges, scoring and recovery is not a differentiator for this team.
- Index versioning via aliases: `catalog-v7` is built offline, `catalog` alias flips atomically from v6 to v7. Mapping changes are one-way until reindex, so treat them as design reviews (see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)).

## High-level architecture

```diagram
title: Indexing path
stages: Source of truth ~ DynamoDB / Aurora | Change stream ~ DynamoDB Streams / CDC via DMS or outbox | Kinesis / SQS doc-changes | Indexer workers ~ transform, enrich, denormalise, batch 500-1000 | OpenSearch bulk API ~ index alias: catalog
cols: Failures go to DLQ + replay | Master nodes x3 (dedicated) | Data nodes: 40 primary shards x (1 + 2 replicas), across 3 AZ
title: Rebuild path
stages: S3 snapshot export of source | Glue/Batch job | New index catalog-vN | Verify | Alias flip
title: Query path
stages: Client | CloudFront ~ optional, anonymous cacheable queries | API | Search service
stages: 1. Parse + normalise query ~ spell/synonym expansion | 2. Rate limit ~ security filter from caller identity | 3. Result cache lookup ~ Redis, 30-60 s | 4. OpenSearch query ~ scatter-gather, 2-phase: query then fetch | 5. Rerank (optional) ~ top 100 only; build facets and snippets
```

The flow below follows a change into the index and a query out of it; the diagram above keeps the full component detail.

```flow
title: Index a change, answer a query
caption: Indexing runs asynchronously from the source of truth, and queries pass a cache and a security filter. Click a stage for details.
lanes: Indexing | Query
stage: Capture the change
  lane: Indexing
  icon: code
  purpose: A change stream from DynamoDB Streams, change data capture or an outbox feeds Kinesis or SQS.
stage: Index in batches
  lane: Indexing
  icon: build
  purpose: Indexer workers transform and enrich documents and write batches of 500 to 1,000 through the OpenSearch bulk API, sending failures to a dead-letter queue for replay.
stage: Parse the query
  lane: Query
  icon: inbox
  purpose: The search service normalises the query and expands spelling and synonyms.
stage: Limit and filter
  lane: Query
  icon: shield
  purpose: Apply the rate limit and a security filter from the caller identity.
stage: Check the result cache
  lane: Query
  icon: check
  purpose: Look in Redis, where results live for 30 to 60 seconds.
stage: Query OpenSearch
  lane: Query
  icon: run
  purpose: Scatter-gather the query, then fetch, and optionally rerank the top 100 and build facets and snippets.
```

A rebuild writes a new versioned index from an S3 snapshot and flips the alias after verification.

## Deep dives

### 1. Inverted index and query execution

An inverted index maps each term to a postings list of document IDs (plus frequencies and positions). A query for "wireless headphones" looks up two postings lists, intersects them (skipping with skip lists), scores candidates, and keeps the top K in a heap. Text analysis (tokenise, lowercase, stem, stop-words, synonyms, n-grams for autocomplete) runs identically at index and query time; an analyzer mismatch is the classic cause of "it is in the index but I cannot find it". Segments are immutable: updates mark the old document deleted and write a new one, and background merges reclaim space. Consequences: frequent small updates create many segments and merge pressure; `refresh_interval` of 1 s gives near-real-time visibility but costs, so set 5-30 s (the freshness SLO is 60 s) and raise to -1 during bulk loads. Deletes are tombstones until merge, so security-relevant deletes also need a query-time filter on a `deleted` or ACL field.

### 2. Sharding, replication and query fan-out

Documents route to a primary shard by hash of ID; every query fans out to one copy of every shard and merges (scatter-gather), so latency is the slowest shard (tail amplification: with 40 shards, the probability that at least one is slow in a given query is high, so p99 of the shard becomes roughly p50 of the query). Controls:
- Adaptive replica selection and request hedging to avoid slow nodes.
- Keep shards small and uniform (30-50 GB) so no straggler holds a giant merge.
- Over-sharding is costly: each shard has fixed overhead, so do not create thousands; do not under-shard either since primary count cannot change without reindex (or split).
- Routing: for tenant-isolated corpora, route by tenantId so a query touches 1-3 shards instead of 40; this cuts fan-out 10-40x for multi-tenant products and is the single biggest scaling lever. Watch for whale tenants (give them dedicated indices).
- Time-based or category-based indices (ILM hot/warm/cold) for log-like corpora; not for a catalogue.
- Replicas serve reads and give availability: 3 AZ with at least 1 replica per shard means a full AZ loss leaves all data online. Use shard allocation awareness across AZs.
- Cache: result cache for popular queries (top 1% of queries often produce 20-30% of traffic), plus the engine's filter cache; see [Caching](../03-scaling-and-reliability/caching.md).

### 3. Relevance and the indexing pipeline

Ranking blends text relevance (BM25: term frequency saturating, inverse document frequency, length normalisation) with business signals (popularity, recency, availability, margin). Start simple: field-boosted BM25 (title x3, tags x2, body x1) plus a bounded popularity boost via a function score; do not hand-tune on anecdotes. Make relevance measurable:
- Offline: a judged query set (for example 1,000 queries with graded results); report NDCG@10 and MRR before every ranking change. Gate releases on no regression.
- Online: click-through rate, zero-result rate (target under 3%), query reformulation, time to first click; A/B test ranking changes through interleaving or split traffic.
- Learning to rank is a later step: rerank the top 100 with a model, feature-logged from click data, with BM25 as the fallback.
Indexing pipeline: the change stream is the freshness path; every event is idempotent (document ID plus external version), batched (500-1,000 docs or 5 MB per bulk call, concurrency tuned to keep bulk rejection under 1%), and retried with backoff; poison documents go to a DLQ with replay. Because streams can lose or reorder events, run a periodic reconciliation (compare counts and checksums of ID and version between source and index, repair diffs) and keep the full reindex path in regular use (monthly), so it is known to work. See [Event-Driven Architecture and CQRS](../02-system-design/event-driven-and-cqrs.md) for projections and replay.

## Scaling and bottlenecks

| Load | What breaks | Response |
|---|---|---|
| 10x queries (100K/s) | Scatter-gather CPU; hot shards | Tenant routing, more replicas, result cache; separate coordinating nodes; autoscale replicas on CPU |
| 10x corpus (5B docs) | Shard count and cluster state size | Multiple indices by segment (tenant, category) with a federated query layer; keep shards 30-50 GB |
| 10x writes | Merge storms, bulk rejections | Longer refresh interval, dedicated ingest nodes, write throttling by queue |
| 100x | Single cluster blast radius and cost | Cellular architecture: independent clusters per tenant group, query router; consider tiering cold data (UltraWarm-style storage) |
| 100x | Relevance experimentation cost | Feature store, offline evaluation harness, shadow traffic |

## Failure modes and degradation

- Data node loss: replicas promote; recovery of 40 GB shards takes minutes. Keep disk watermarks (85% low, 90% high, 95% flood stage) alarmed so allocation never stalls.
- Slow queries (leading wildcards, huge facets, deep pagination): query timeouts at 500 ms returning partial results with a flag; reject expensive patterns at the API; circuit breaker on heap usage.
- Cluster red/yellow: yellow means missing replicas (reduced redundancy, still serving), red means missing primaries (partial data); page on red immediately and on yellow after 15 min.
- Indexer lag or outage: search serves stale data; surface freshness lag as a metric, not an outage. Deletes remain protected by query-time ACL filters.
- Bad deploy of a mapping or ranking change: alias flip is reversible; keep the previous index for 7 days; canary on 5% of traffic.
- Degradation order under overload: disable facets and snippets, shrink page size, serve cached results, drop autocomplete, last of all reject.
- Dependency down (spell service, reranker): skip the step, never fail the query.

## Security and cost

- Security trimming: each document carries ACL tokens; every query appends a filter built from the caller's identity (never from the client request). Test for leakage: a user must never see counts, facets or suggestions derived from documents they cannot see.
- Cluster in private subnets, fine-grained access control, encryption at rest and in transit, audit logs; index-level roles for the indexer (write) and search service (read) separately.
- PII: do not index fields that need not be searched; deletion requests must remove from index and caches within the stated window.
- Cost: data nodes dominate. Levers: right-size shards and replicas from measured load, Graviton instance types, storage tiering for cold data, store fewer fields (disable `_source` or doc values where unused), result caching, and routing. Reserved instances once steady (see [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)).

## Trade-offs and alternatives rejected

| Alternative | Why rejected |
|---|---|
| SQL full-text search in the primary database | Limited scoring and facets; read load competes with transactions; poor scale-out |
| Dual-write from the app to DB and index | Inconsistent on partial failure; use change stream from the source of truth |
| Dynamic mapping | Field explosion, wrong types, unreviewed one-way schema decisions |
| One huge shard count "to be safe" | Overhead per shard and slow cluster state; size from data volume |
| Self-managed Elasticsearch on EC2 | Operational burden of upgrades, snapshots and AZ awareness without a differentiating benefit; revisit only for unsupported features |
| Vector-only (semantic) search | Strong for meaning, weak for exact identifiers and filters; hybrid (BM25 plus vector, fused) is the better default if semantic retrieval is needed |
| Real-time refresh of 1 s everywhere | Costly merges; the SLO is 60 s so spend accordingly |

## AWS mapping

| Need | Service | Why |
|---|---|---|
| Search engine | Amazon OpenSearch Service (dedicated masters, 3 AZ, optional UltraWarm) | Managed shards, snapshots, security |
| Change capture | DynamoDB Streams or DMS CDC, outbox | Source-of-truth driven |
| Pipeline | Kinesis or SQS, Lambda/ECS workers, DLQ | Batching and replay |
| Bulk rebuild | S3 export, AWS Glue or Batch | Parallel reindex |
| Result cache | ElastiCache for Redis | Hot query results |
| Edge | CloudFront, WAF | Anonymous query caching, abuse control |
| Snapshots | OpenSearch automated snapshots plus S3 cross-region copy | DR (see [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)) |
| Telemetry | CloudWatch, OpenSearch slow logs | Query and indexing visibility |

## Operational metrics and alarms

| SLI | SLO | Alarm |
|---|---|---|
| Query success (non-5xx, non-timeout) | 99.95% | Burn-rate page |
| Query latency p99 (server side) | < 200 ms | Page above 400 ms for 10 min |
| Freshness lag (source change to searchable) p95 | < 60 s | Ticket at 5 min, page at 15 min |
| Zero-result rate | < 3% | Ticket on step change |
| Cluster status | Green | Page red; ticket yellow over 15 min |
| JVM memory pressure / CPU | < 75% / < 60% | Ticket at 80% heap, page at 92% |
| Bulk rejection rate | < 1% | Ticket above 5% |
| Index vs source count drift | < 0.01% | Ticket above 0.1%; triggers repair job |
| NDCG@10 on judged set | No regression vs baseline | Block release if lower |

## Review questions a Bar Raiser will ask

1. How is the index rebuilt from scratch, how long does it take, and when did you last do it in production?
2. How do you guarantee a deleted or permission-revoked document disappears from results and suggestions within the SLA?
3. Why 40 shards? What happens when you need 80, and what does tenant routing change?
4. How do you know a ranking change is better, and what stops a regression from shipping?
5. What does a full AZ loss do to latency and capacity, and was it tested?
6. What is the plan for dual-write inconsistencies, lost stream events and poison documents?
7. Which mapping choices are one-way doors, and who reviewed them?

## Related pages

- [Caching](../03-scaling-and-reliability/caching.md)
- [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md)
- [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md)
- [Event-Driven Architecture and CQRS](../02-system-design/event-driven-and-cqrs.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Reference: Notification System](notification-system.md)
