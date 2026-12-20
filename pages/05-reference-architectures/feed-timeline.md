---
title: Reference: News Feed and Timeline
labels: reference-architecture, fan-out, caching
status: draft
owner: TBD
---

A feed shows each user a ranked, time-ordered list of items from the people, groups or sources they follow. Reads dominate, latency is user-visible on every app open, and the follower graph is wildly skewed: most accounts have dozens of followers, a few have tens of millions. The central design decision is when to do the work: at write time (precompute every follower's feed), at read time (assemble on demand), or a hybrid. This page works through that decision with numbers.

> **Tenet:** Do the expensive work on the side of the system that is less frequent and less latency-sensitive, and treat skew as the normal case, not the exception.

## In 60 seconds

- **Design question it answers:** When should we build each user's feed: when a post is written, when it is read, or both?
- **Why it matters:** One post from a 20-million-follower account would take 200 seconds to fan out. The freshness target is 5 seconds, so a pure push design fails.
- **What you do:**
    1. Push post IDs to followers' feeds only for authors under about 10 000 followers.
    2. Pull posts from large accounts at read time and merge them.
    3. Store only post IDs in feeds; check deletes, blocks and mutes when reading.
    4. Skip precomputing feeds for users inactive for 30 days; rebuild them on open.
    5. Use cursor pagination, never offsets.
- **Start with:** [Caching](../03-scaling-and-reliability/caching.md), for stampede protection and hot-key handling the read path needs.
- **Where it fits:** Use it as a benchmark while writing the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Problem and customer

Press release: Today we launched Home Feed. When you open the app, the latest updates from everyone you follow are already there, in under 300 ms, even if you follow a celebrity or have been away for a week. New posts from people you follow appear within 5 seconds, and scrolling is smooth because the next page is always ready.

## Requirements

Functional:
- Publish a post (text, media reference); follow and unfollow; read the home feed with cursor pagination; read a user timeline (their own posts).
- Deletes and edits propagate; blocked or muted accounts are filtered.
- Ranking: reverse-chronological in v1, pluggable ranker later.

Non-functional:

| Attribute | Target |
|---|---|
| Feed read latency | p99 < 300 ms for first page of 20 items |
| Freshness | New post visible to followers within 5 s p99 for normal accounts; 30 s for very large accounts |
| Read availability | 99.99%; stale feed is acceptable, empty feed is not |
| Write availability | 99.9% |
| Consistency | Eventual for other users; read-your-own-writes for the author |
| Scale | 200M DAU, 100M posts/day |

## Capacity estimation

- Posts: 100M/day = 100M / 86,400 = about 1,160 posts/s average; peak 5x = 5,800/s.
- Feed reads: 200M DAU x 10 opens/day = 2B/day = 23,000/s average; peak 3x = 70,000/s. Read:write is about 20:1 on requests.
- Fan-out volume (write-time): average 200 followers per author. 1,160 posts/s x 200 = 232,000 feed inserts/s average; peak about 1.2M/s. Celebrity with 20M followers: one post = 20M inserts; at 100K inserts/s throughput that is 200 s, far beyond the 5 s freshness target. This single number is why pure fan-out-on-write fails.
- Feed storage (precomputed): keep the latest 800 post IDs per user, 8 B each = 6.4 KB per user x 200M = 1.3 TB; with 3x replication about 4 TB in memory-class storage. Feasible, but costly; inactive users (not seen in 30 days) are not precomputed, which cuts the footprint by about 60%.
- Read-time alternative: a user follows 300 accounts; reading each account's last 20 posts = 300 lookups per feed read. At 70,000 reads/s that is 21M lookups/s (batched, partially cached), which is the cost pure fan-out-on-read must absorb.
- Post storage: 100M x 1 KB metadata = 100 GB/day, 36 TB/year; media lives in S3 and is out of scope (see [Reference: File Upload and Processing Pipeline](file-upload-pipeline.md)).

## API design

```text
POST /v1/posts                         { "text": "...", "mediaIds": ["m_1"] }
     Idempotency-Key header            -> 201 { "postId": "p_9f2...", "createdAt": ... }
DELETE /v1/posts/{postId}              -> 204
POST /v1/follows/{userId}  / DELETE    -> 204
GET  /v1/feed?cursor=<opaque>&limit=20
     -> 200 { "items": [ {postId, authorId, text, createdAt, ...} ], "nextCursor": "..." }
GET  /v1/users/{id}/timeline?cursor=...&limit=20
```

Cursors are opaque and encode (timestamp, postId) so pagination is stable under inserts; never use offset pagination on a feed. Post IDs are time-sortable (a ULID or Snowflake-style 64-bit ID), so ordering needs no extra sort key. See [API Design](../02-system-design/api-design.md).

## Data model and storage choice

| Data | Store | Key | Why |
|---|---|---|---|
| Posts | DynamoDB | PK postId | Key lookup, huge write rate, TTL not used |
| Author timeline | DynamoDB | PK authorId, SK postId (time-sortable) | Range query for latest N |
| Follow graph | DynamoDB, two items per edge | (userId -> followees), (userId -> followers) | Both directions needed; paginate for large lists |
| Home feed cache | Redis sorted set or list per user | key feed:{userId}, score = postId | Fast append, trim to 800, range reads |
| Hydrated post cache | Redis / DAX | postId | Avoid N lookups per page |
| Fan-out work | SQS or Kinesis | | Buffering |

The feed cache is derived data and can always be rebuilt from posts plus follows; it is not the system of record. That property makes a cold or lost cache a performance event, not a data-loss event.

## High-level architecture

```diagram
title: Write path
stages: Client | Post service ~ DynamoDB posts + author timeline | Kinesis/SQS post-created | Fan-out workers | Redis feed store ~ sharded by userId
band: Fan-out rule: author followers <= threshold (e.g. 10K) - push post ID into each follower's feed (Redis)
band: Author is a celebrity - do NOT fan out; mark author in celebrity set
title: Read path (Client calls Feed service)
stages: Client | 1. Read precomputed feed ~ Redis, returns post IDs | 2. Read followed celebrities' posts ~ recent, merge (small, cached) | 3. Merge by ID/time ~ filter deleted/blocked/muted | 4. Hydrate posts ~ Redis/DAX multiget, miss to DynamoDB | 5. Return page + cursor
band: Cold or inactive user: build on demand from follow graph, then cache
```

The flow below follows a post from the author to a reader; the diagram above keeps the full component detail.

```flow
title: A post from write to read
caption: The write path pushes to ordinary followers, and the read path merges celebrity posts at read time. Click a stage for details.
lanes: Author | Write path | Reader
stage: Publish a post
  lane: Author
  icon: doc
  purpose: The post service stores the post in DynamoDB and an author timeline.
stage: Fan out
  lane: Write path
  icon: tasks
  purpose: Workers push the post ID into each follower feed in Redis when the author has no more followers than the threshold, for example 10,000.
  gate: A celebrity author is not fanned out and is marked in a celebrity set
stage: Read the precomputed feed
  lane: Reader
  icon: inbox
  purpose: The feed service reads post IDs from Redis and adds recent posts from followed celebrities.
stage: Merge and filter
  lane: Reader
  icon: review
  purpose: Merge by ID and time, and filter out deleted, blocked and muted posts.
stage: Hydrate and return
  lane: Reader
  icon: launch
  purpose: Hydrate posts with a Redis or DAX multiget, falling back to DynamoDB, then return a page and a cursor.
```

A cold or inactive user has a feed built on demand from the follow graph and then cached.

## Deep dives

### 1. Fan-out on write vs fan-out on read vs hybrid

| Approach | Read cost | Write cost | Freshness | Use when | Avoid when |
|---|---|---|---|---|---|
| Fan-out on write (push) | O(1): read one list | O(followers) per post | Fast, if write keeps up | Followers bounded and reads dominate | Celebrities, bursty authors, inactive followers (waste) |
| Fan-out on read (pull) | O(followees) lookups and merge | O(1) | Always fresh | Few followees, small scale | 300+ followees at 70K reads/s |
| Hybrid | O(1) plus a few celebrity pulls | O(followers) only for normal authors | 5 s normal, read-time for celebrities | Skewed graphs (almost always) | Tiny systems where complexity is not paid back |

Decision: hybrid. Threshold: authors above about 10,000 followers are "celebrities" and are pulled at read time. At threshold, one post costs 10K inserts, which at 100K/s of fan-out capacity takes 100 ms, within the freshness target. Users typically follow a handful of celebrities (say 5-20), so read-time merge adds a few cached lookups. The threshold is a tunable, evaluated from measurements; an author crossing it flips mode, and posts made before the flip remain correctly handled because the read path always unions both sources.

Further optimisations: skip fan-out to inactive users (not active for 30 days) and rebuild their feed lazily on next open; batch fan-out writes (pipelined Redis, 500 per batch); prioritise fan-out to active followers first so freshness is felt where it matters.

### 2. Consistency, deletes and edits

The feed is a cache of references, so deletes and edits are handled by hydration: the feed holds post IDs, hydration reads current post state, and deleted posts are filtered and dropped. This avoids a delete fan-out. Author read-your-writes: the post service inserts the new post ID directly into the author's own feed synchronously. Unfollow and block: filter at read time using the current follow set (cached for 60 s) and lazily purge. This is the pragmatic eventual-consistency model discussed in [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md).

### 3. Pagination, cold start and hot keys

- Cursor encodes the last postId seen; next page = items with ID less than cursor. Stable under new inserts.
- Cold start / returning user: if the feed key is absent or older than the last-active gap, rebuild by pulling the last 20 posts from each of up to 300 followees in parallel (bounded concurrency 50, 150 ms budget), merging, and caching. Rebuilds are rate-limited per user and protected by request coalescing so a thundering herd does not hit DynamoDB.
- Hot keys: a celebrity's timeline is read by millions; cache it in-process with a 2-5 s TTL and in Redis with replicas. See [Caching](../03-scaling-and-reliability/caching.md) for coalescing and stampede protection.

## Scaling and bottlenecks

| Load | What breaks | Response |
|---|---|---|
| 10x (700K reads/s, 12M fan-out writes/s peak) | Redis memory and fan-out worker throughput | Shard feed store by userId across 100+ nodes; trim to 400 items; lower celebrity threshold to 5K |
| 10x | Follow-graph reads for large followers lists | Paginated fan-out jobs; store followers in chunks |
| 100x | Cost of keeping all active feeds in memory | Tier: hot 7-day feed in Redis, older entries rebuilt from storage; ranker precomputation becomes the dominant cost |
| 100x | Single-region failure domain | Multi-region with regional feeds; cross-region replication of posts only, rebuild feeds locally |

## Failure modes and degradation

- Redis feed shard lost: users on that shard take the cold-start path; rate-limit rebuilds and serve a shorter page (10 items) to protect DynamoDB. Degraded but alive.
- Fan-out backlog (queue age above 30 s): freshness degrades; read path compensates by pulling the author timelines of top-interaction followees. Alarm on lag, scale workers, and shed fan-out to inactive users first.
- Hydration cache miss storm: serve IDs with minimal fields from the author timeline; return partial items rather than failing the page.
- Ranker failure (future): fall back to reverse-chronological. Always keep the fallback ranker deployed and tested.
- Priority under overload: read path over write fan-out; dropping fan-out work is safe because pull-on-open can repair it, dropping reads is not.

## Security and cost

- Authorisation on every item: private accounts, blocks and visibility rules must be enforced at read time, not only at fan-out time, because relationships change after the post exists.
- Rate limit post creation and follow churn (spam and follow-bots); see [Reference: Rate Limiter](rate-limiter.md).
- Cost: memory for feed stores dominates. Mitigate with inactive-user exclusion, trimming, storing 8-byte IDs not payloads, and sizing from measured active-user ratios. DynamoDB on-demand is simplest at spiky load; move steady portions to provisioned with autoscaling once the pattern is known.

## Trade-offs and alternatives rejected

| Alternative | Why rejected |
|---|---|
| Pure fan-out on write | Celebrity post takes 200 s to fan out at 100K/s; wasted work for inactive followers |
| Pure fan-out on read | 21M lookups/s at peak and unpredictable tail latency |
| Relational join of posts and follows | Cannot meet p99 300 ms at this scale without sharding both sides |
| Storing full post payloads in each feed | 1 KB x 800 x 200M = 160 TB; deletes and edits become fan-out problems |
| Strongly consistent feeds | Cross-user consistency is not valued by users and costs latency and availability |
| Graph database for follows | Fine at depth queries, but our access is two flat lookups; DynamoDB is cheaper and simpler |

## AWS mapping

| Need | Service | Why |
|---|---|---|
| Feed store | ElastiCache for Redis (cluster mode) | Sorted sets, sub-ms, replicas |
| Posts, timelines, graph | DynamoDB (with DAX for hydration) | Scale without sharding work |
| Fan-out transport | Kinesis Data Streams (ordered by author) or SQS | Replay and backlog handling |
| Fan-out workers | ECS Fargate, scale on iterator age | Stateless |
| Media | S3 and CloudFront | See upload pipeline page |
| Ranking features (future) | SageMaker or in-house service, features in a feature store | Isolated failure domain |

## Operational metrics and alarms

| SLI | SLO | Alarm |
|---|---|---|
| Feed read success | 99.99% | Burn-rate page |
| Feed read p99 | < 300 ms | Page above 600 ms for 10 min |
| Post-to-visible p99 (synthetic canary follower) | < 5 s | Page above 20 s |
| Fan-out stream iterator age | < 10 s | Page above 60 s |
| Feed cache hit rate | > 90% | Ticket below 80% |
| Cold-rebuild rate | < 5% of reads | Ticket at 10% |

## Review questions a Bar Raiser will ask

1. How long does one post from a 20M-follower account take to reach followers, and what do the others see meanwhile?
2. What is the cost per active user of the feed store, and what happens to it if DAU doubles?
3. How are blocks and deletes enforced, and how stale can they be?
4. What does a Redis feed shard loss look like to the user and to DynamoDB?
5. How did you choose the celebrity threshold, and how will you re-tune it?
6. How do you roll out a new ranker safely, and what is the rollback?

## Related pages

- [Caching](../03-scaling-and-reliability/caching.md)
- [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md)
- [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md)
- [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md)
- [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md)
