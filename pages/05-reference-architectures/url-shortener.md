---
title: Reference: URL Shortener
labels: reference-architecture, caching, id-generation
status: draft
owner: TBD
---

A URL shortener maps a long URL to a short code and redirects visitors who present the code. It looks trivial, which is why it is the best teaching case for three things: generating unique IDs without a coordination bottleneck, serving a 100:1 read-heavy workload from cache, and deciding which consistency guarantees actually matter. Use this page as the baseline for any system with a small write path and a very large read path.

> **Tenet:** Protect the read path first. A redirect that takes 300 ms or fails is the product failing; a slow create call is an annoyance.

## In 60 seconds

- **Design question it answers:** How do we serve a huge read load, about 100 reads per write, with short unique codes?
- **Why it matters:** A printed link that stops working is the product failing. Customers fear this most, so redirects must stay up even when creating links is down.
- **What you do:**
    1. Protect the redirect path first: 99.99 percent available, p99 under 50 ms.
    2. Use random 7-character base62 codes with a conditional write and up to 3 retries.
    3. Cache in three layers: edge, Redis, then the database.
    4. Default to 302 redirects so owners can disable or change links.
    5. Keep click counting off the redirect path, using a stream.
- **Start with:** [Caching](../03-scaling-and-reliability/caching.md), for the time-to-live and invalidation patterns the read path relies on.
- **Where it fits:** Use it as a benchmark while writing the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Problem and customer

Press release (working backwards): Today we launched Short Links, which lets any team publish a compact, trustworthy link for emails, SMS and printed material. A link created in under 200 ms resolves in under 50 ms at the 99th percentile from anywhere our customers are, and keeps working for years. Customers told us the thing they fear most is a printed link that stops working, so redirects are designed to stay available even when the create path is down.

## Requirements

Functional:
- Create a short link for a long URL, optionally with a custom alias and an expiry.
- Redirect a short code to the long URL (HTTP 301 or 302).
- Owners can disable or delete a link and view click counts.

Non-functional (explicit targets):

| Attribute | Target |
|---|---|
| Redirect availability | 99.99% monthly |
| Redirect latency | p99 < 50 ms at the edge, p99.9 < 150 ms |
| Create latency | p99 < 200 ms |
| Durability | No acknowledged link lost (11 nines object-class durability for the system of record) |
| Consistency | A created link is readable within 1 s everywhere (read-your-writes for the creator) |
| Code length | 7 characters, base62 (62^7 = 3.5 trillion codes) |
| Retention | Links live 5 years by default, extendable |

Out of scope: link previews, deep analytics, malware reputation (covered only as a hook).

## Capacity estimation

Assumptions: 100M new links per month, read:write ratio 100:1, average record 500 bytes (long URL up to 2 KB, but median is small), 5-year retention.

- Writes: 100M / (30 x 86,400 s) = 100M / 2.6M = about 40 writes/s average. Peak at 10x = 400/s.
- Reads: 40 x 100 = 4,000 reads/s average, peak 10x = 40,000/s (a viral campaign can exceed this; see scaling).
- Storage: 100M x 12 months x 5 years = 6B records x 500 B = 3 TB. With 3x replication and indexes, about 10 TB. This fits a single partitioned key-value table with room to spare, which is itself a finding: no sharding design is needed on day one.
- Cache: Pareto holds for links (roughly 20% of links get 80% of traffic). Cache the hottest 1% = 60M records x 500 B = 30 GB, which fits in one small Redis or ElastiCache cluster. Target cache hit rate above 95%, which leaves about 2,000 reads/s (5% of 40,000) reaching the database at peak.
- Bandwidth: redirect responses are about 500 B, so 40,000/s x 500 B = 20 MB/s. Trivial; the edge absorbs it.

## API design

```text
POST /v1/links
  { "longUrl": "https://example.com/very/long?x=1", "alias": "spring-sale", "expiresAt": "2027-12-31T00:00:00Z" }
  Idempotency-Key: 7c1f...            (header, recommended)
  -> 201 { "code": "aZ3k9Qx", "shortUrl": "https://sho.rt/aZ3k9Qx" }
  -> 409 if alias already taken
  -> 422 if URL fails validation or is on the blocklist

GET /{code}
  -> 302 Location: <longUrl>      (301 only if the owner opts in; see trade-offs)
  -> 404 unknown, 410 expired or disabled

DELETE /v1/links/{code}           (owner only; soft delete then tombstone)
GET /v1/links/{code}/stats        (eventually consistent counts)
```

Rules: validate scheme (https and http only), maximum length 2,048, resolve and reject loops to the shortener's own domain. Return `Cache-Control: public, s-maxage=60` for 302: CloudFront (a shared cache) may hold it for 60 s, browsers do not keep it, and owners can disable links within that 60 s window. `private` would stop CloudFront caching the redirect.

## Data model and storage choice

Single logical table, key-value access only, no joins.

| Field | Type | Notes |
|---|---|---|
| code (partition key) | string(7+) | Primary key |
| longUrl | string | |
| ownerId | string | Secondary index for "my links" |
| createdAt, expiresAt | timestamps | TTL attribute drives expiry |
| status | enum | ACTIVE, DISABLED |

Why DynamoDB: access pattern is pure key lookup, the table is 3 TB and growing, single-digit-ms latency at any scale, built-in TTL, and global tables if we need multi-region reads. A relational database would work at this size but would force us to manage sharding at 100x. Click events are not stored in this table; they go to a stream and an analytics store, so counting never contends with redirects.

## High-level architecture

```diagram
stages: Client | CloudFront ~ cache 302 by code, 60 s | ALB / API Gateway
cols: Redirect service (stateless) | Create service
stages: 1. ElastiCache lookup | 2. Miss: DynamoDB get | 3. Async click event
stages: 1. Validate + blocklist | 2. Generate ID ~ see deep dive | 3. Conditional put ~ code absent
band: ElastiCache (Redis) is invalidated on disable by DynamoDB (links)
stages: ElastiCache (Redis) | Kinesis Data Streams | Firehose | S3 | Athena ~ analytics
```

The flow below follows a redirect from the visitor to the click-analytics store; the diagram above keeps the full component detail.

```flow
title: The redirect path
caption: Protect the read path first: most redirects are answered by the edge or the cache. Click a stage for details.
lanes: Visitor | Redirect service | Data and analytics
stage: Request the short code
  lane: Visitor
  icon: inbox
  purpose: The client asks CloudFront for the code, which can serve a cached 302 redirect for 60 seconds.
stage: Look up in the cache
  lane: Redirect service
  icon: run
  purpose: The stateless redirect service checks ElastiCache first.
stage: Read the link on a miss
  lane: Data and analytics
  icon: code
  purpose: On a cache miss, read the link from DynamoDB.
stage: Redirect and emit a click
  lane: Redirect service
  icon: launch
  purpose: Return the redirect, and emit the click event asynchronously.
stage: Store clicks for analytics
  lane: Data and analytics
  icon: chart
  purpose: Events flow through Kinesis Data Streams and Firehose to S3, where Athena queries them.
```

A create request takes a separate path through the create service, which validates, generates an ID and does a conditional put.

## Deep dives

### 1. ID generation and collisions

Options, with the reasoning for the choice:

| Approach | Collision risk | Coordination | Predictable | Verdict |
|---|---|---|---|---|
| Hash long URL (MD5/SHA, take 7 chars) | Yes, birthday collisions at scale | None | Same URL gives same code | Needs collision retry loop; leaks nothing |
| Random 7-char base62 | At 6B codes, 6B / 3.5T = 0.17% occupancy, so about 1 in 600 inserts collides | None | No | Simple; collision handled by conditional put and retry |
| Global counter (base62 of a sequence) | None | A counter bottleneck | Yes (enumerable) | Needs ranges and obfuscation |
| Pre-allocated ranges per node (Snowflake-style) | None | Only to fetch a range | Mostly | Good at 100x |

Decision: random 7-char base62 with a conditional write (`attribute_not_exists(code)`) and up to 3 retries. At 0.17% occupancy the expected retries per create are about 0.002, and p(three consecutive collisions) is about 5 x 10^-9. Re-evaluate when occupancy passes 10% (about 350B codes): at that point move to ranges or lengthen codes to 8 characters (a two-way door for new links, since old codes remain valid).

Enumeration defence: random codes are not guessable in sequence; counters are, so counter-based schemes need a reversible permutation of the counter before encoding.

Custom aliases: same conditional write, but a conflict returns 409 to the caller instead of retrying. Reserve a namespace (`admin`, `api`, `v1`) and a profanity list.

### 2. Read-heavy caching and redirect semantics

Three cache layers: CloudFront (60 s on 302 by code), Redis (TTL 24 h, hot links), DynamoDB. Negative caching: cache 404s for 30 s to blunt scanning attacks that probe random codes. On disable or delete, write the status change, then delete the Redis key, then rely on the 60 s edge TTL; document the 60 s worst-case staleness as the product SLA for takedown, and offer a CloudFront invalidation for urgent abuse cases.

301 versus 302: 301 is cached by browsers indefinitely, so the owner can never change or disable the target and we lose click counts. Default to 302. See [Caching](../03-scaling-and-reliability/caching.md) for TTL and invalidation patterns.

### 3. Consistency of create versus read

DynamoDB reads are eventually consistent by default. After create, the creator typically opens the link within seconds. Use a strongly consistent read on a cache miss only for links younger than 10 seconds (a `createdAt` check), otherwise use eventually consistent reads at half the cost. This applies [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md) selectively instead of paying strong consistency everywhere.

## Scaling and bottlenecks

| Load | What breaks first | Response |
|---|---|---|
| 10x (400K reads/s peak) | Redis single shard throughput (about 100K ops/s) | Cluster mode with 6+ shards; request coalescing for hot keys |
| 10x | Hot partition on one viral code | CloudFront absorbs; add in-process 1-s LRU in the redirect service |
| 100x | Random-code occupancy and DynamoDB write cost | Range-allocated IDs, 8-char codes, DynamoDB on-demand with reserved capacity review |
| 100x | Click-event volume (4B/day) | Kinesis shard scaling, batch aggregation, sampling for unauthenticated counts |

## Failure modes and degradation

- Redis down: redirect falls through to DynamoDB; expect 10x more database reads, so the table must be provisioned (or on-demand with prewarmed limits) to survive a full cache loss. Test this in a game day.
- DynamoDB regional impairment: global table with a second region; Route 53 health-checked failover. Create path may be disabled; redirects continue from the replica.
- Create service down: redirects are unaffected by design (separate deployment units, separate scaling).
- Click pipeline lag: events buffer in Kinesis for 24 h; counts are late, redirects are not. Never make the redirect wait on the stream; use a fire-and-forget producer with a bounded local queue and drop on overflow.

## Security and cost

- Abuse: shorteners are used for phishing. Check URLs against a reputation list at create time, re-scan asynchronously, and support disable-by-domain. Rate limit creates per owner (see [Reference: Rate Limiter](rate-limiter.md)).
- Open redirect risk: never allow the long URL to point to the shortener domain; never include user input in the Location header unencoded.
- Authentication on create and manage endpoints; redirects are anonymous by design.
- Cost: dominated by data transfer and DynamoDB reads. A 95% cache hit rate cuts database reads 20x; CloudFront caching reduces origin requests further. Expect storage cost to be negligible next to request cost.

## Trade-offs and alternatives rejected

| Alternative | Why rejected |
|---|---|
| Relational database with auto-increment IDs | Counter hot spot, enumerable codes, sharding work arrives at 100x |
| Hash-of-URL as code | Collision handling still needed; same URL for two owners breaks per-owner stats and takedown |
| 301 redirects by default | Loses ability to disable and count; browsers cache forever |
| Strongly consistent reads everywhere | Doubles read cost for a window of seconds that matters to a few requests |
| Storing click events in the links table | Write contention on hot keys and unbounded item growth |

## AWS mapping

| Need | Service | Why |
|---|---|---|
| Edge caching and TLS | CloudFront | Absorbs viral spikes, p99 near the user |
| Compute | ECS Fargate or Lambda behind ALB/API Gateway | Stateless, scale on request count |
| System of record | DynamoDB (global tables optional) | Key lookup, TTL, no shard management |
| Hot cache | ElastiCache for Redis | Sub-ms lookups, cluster mode |
| Click pipeline | Kinesis Data Streams, Firehose, S3, Athena | Decoupled, cheap analytics |
| Takedown automation | EventBridge and Lambda | Invalidate cache on status change |

## Operational metrics and alarms

| SLI | SLO | Alarm |
|---|---|---|
| Redirect availability (non-5xx / total) | 99.99% | Burn rate 14.4x over 1 h pages |
| Redirect p99 latency (server side) | < 50 ms | Page if > 100 ms for 10 min |
| Cache hit rate | > 95% | Ticket if < 90% for 30 min |
| Create success rate | 99.9% | Page on 5 min of < 99% |
| Collision retry rate | < 0.5% of creates | Ticket when above 2%; signals occupancy |
| Click pipeline lag | < 5 min | Ticket if > 30 min |

See [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) for burn-rate alarm design.

## Review questions a Bar Raiser will ask

1. What happens to redirects when Redis loses all data at peak? Show the database headroom number.
2. How do you take down a phishing link in under 5 minutes across all cache layers?
3. At what occupancy does random generation stop being acceptable, and what is the migration path?
4. Why is 302 the default, and what does it cost in bandwidth and latency?
5. How would you detect and stop code enumeration by a scanner?
6. What is your plan if the 100:1 read ratio is actually 10,000:1 for one customer?

## Related pages

- [Caching](../03-scaling-and-reliability/caching.md)
- [Load Balancing](../03-scaling-and-reliability/load-balancing.md)
- [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md)
- [Requirements and Capacity Estimation](../02-system-design/requirements-and-estimation.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
