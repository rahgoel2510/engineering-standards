---
title: Caching
labels: scaling, caching, aws, performance
status: draft
owner: TBD
---

A cache trades freshness and complexity for latency and load reduction. Used well, a 95 percent hit rate cuts backend load 20x and turns 50 ms reads into 1 ms reads. Used badly, it creates stale data bugs, stampedes and a dependency that you cannot lose. This page covers each layer (browser, CDN, application, distributed, DAX), write strategies, invalidation, TTL jitter, stampede protection and hit-ratio math. It comes up whenever a read path is hot or a database is the bottleneck.

> **Tenet:** A cache is an optimization, never a source of truth, and the system must survive its loss. If you cannot say what happens when the cache is empty, you have a dependency, not a cache.

## In 60 seconds

- **Why it matters:** A cache hides how much load the database really takes. When it restarts cold, a database sized for 900 requests per second can suddenly face 90,000.
- **What you do:**
    1. Give every entry a time to live (TTL), plus at least 10 percent jitter.
    2. Test that you still meet your service level objective (SLO) with the cache empty.
    3. Protect hot keys from stampedes with request coalescing, early refresh or locking.
    4. Put the tenant ID in cache keys and encrypt sensitive data.
    5. Write down how stale each dataset may be and how it is invalidated.
- **Where it fits:** Choose layers and TTLs at EWP design, then prove the cold-cache case with a load test at validate.
- **Start with:** [Performance and Load Testing](performance-and-load-testing.md): shows how to test the cache-flush case.

## Why this matters

Scenario: a product catalog behind Redis serves 90 000 rps with a 99 percent hit rate, so the database sees 900 rps. A cache node fails over and the cache restarts cold. Hit rate falls to 0 percent, the database sees 90 000 rps, which is 100x its capacity, and it falls over. The cache hid the real capacity requirement. Standards below force the cold-cache case to be sized, tested or protected with request coalescing and load shedding.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every cache entry has a TTL; no unbounded caches; TTLs carry random jitter of at least 10 percent | Code review, integration test |
| Must | The system must meet its SLO, possibly degraded, with the cache cold or unavailable; this is tested | Game day, load test with cache flush |
| Must | Hot keys with expensive recompute use stampede protection (request coalescing, probabilistic early refresh or locking) | Design review, load test |
| Should | Hit ratio, eviction rate, latency and memory are dashboarded and alarmed per cache | Dashboard, alarm in IaC |
| Must | Cached data classified as sensitive is encrypted in transit and at rest, and keys include tenant ID so tenants cannot read each other | Security review, tests |
| Should | Each cached dataset documents its staleness tolerance and invalidation mechanism | Design document section |

## Core concepts

- **Hit ratio.** `hits / (hits + misses)`. The single most important number; backend load is `request_rate x (1 - hit_ratio)`.
- **TTL (time to live).** Maximum age before an entry is invalid. The simplest, most robust invalidation.
- **Eviction policy.** What leaves when memory is full: LRU, LFU, TTL-based, random. Redis `allkeys-lru` or `allkeys-lfu` for caches; avoid `noeviction` on a cache.
- **Negative caching.** Caching "not found" for a short time (30 to 60 s) so missing keys do not hammer the origin.
- **Cache penetration, avalanche, stampede.** Penetration: requests for keys that never exist. Avalanche: many keys expire together. Stampede (thundering herd): many concurrent misses for one hot key.
- **Cache-aside, read-through, write-through, write-behind.** Who populates and who writes; see patterns.

## Layers of cache

| Layer | Technology | Typical latency | Best for | Watch out for |
|-------|-----------|-----------------|----------|---------------|
| Browser / client | HTTP `Cache-Control`, ETag | 0 ms | Static assets, immutable content | Cannot invalidate once shipped; use versioned URLs |
| CDN / edge | CloudFront | 5 to 30 ms to nearest edge | Static and cacheable API responses, global users | Cache key design, invalidation cost, personalized responses |
| API gateway cache | API Gateway cache | 1 to 5 ms | Small, simple response caching | Fixed sizes, cost per hour |
| In-process | Caffeine, Guava, lru-cache | Under 1 microsecond to microseconds | Very hot, small, read-mostly reference data | Per-instance divergence, memory pressure, cold start per instance |
| Distributed | ElastiCache for Redis or Valkey, Memcached | 0.3 to 1 ms | Shared data across instances, sessions, counters | Network hop, failover cold start, hot keys, connection limits |
| DynamoDB DAX | DAX cluster | Microseconds for hits | Read-heavy DynamoDB with eventual consistency tolerance | Does not serve strongly consistent reads from cache; item and query caches have separate TTLs; write-through |
| Database buffer cache | Engine internal | n/a | Automatic | Not controllable; do not treat as a plan |

Layering: put the cheapest, farthest-from-origin cache first. A two-level scheme (in-process 5 to 30 s TTL in front of Redis 5 min TTL) removes network calls for the hottest keys but raises staleness to the sum of TTLs.

## Write and population strategies

| Strategy | Mechanics | Use when | Avoid when | Failure modes |
|----------|-----------|----------|-----------|---------------|
| Cache-aside (lazy loading) | App reads cache; on miss reads DB and fills | Default; read-heavy, tolerant of cold start | Strong freshness needs | Stale after DB write unless invalidated; stampede; race: reader fills stale value after writer invalidates |
| Read-through | Cache library loads from origin on miss | Uniform loader, central policy | Heterogeneous sources | Same as above; loader becomes shared dependency |
| Write-through | Write goes to cache and DB synchronously | Reads must see recent writes, write rate moderate | Write-heavy data rarely read | Write latency doubles; cache churn with unread data; DAX is write-through |
| Write-behind (write-back) | Write to cache, flush to DB asynchronously | High write rate coalescing (counters, telemetry), tolerates loss of last seconds | Money, orders, anything that cannot be lost | Data loss on cache failure; ordering; complex recovery |
| Refresh-ahead | Reload hot keys before expiry | Predictable hot keys, expensive loads | Large sparse key space | Wasted loads for keys no longer hot |

The cards below summarise the five ways to populate and write a cache; the table above keeps the full rules.

```compare
title: Choose a cache write strategy
caption: Cache-aside is the default; the others trade freshness, latency and durability.
option: Cache-aside | The app reads the cache and fills it from the database on a miss. | Default; read-heavy and tolerant of a cold start | Strong freshness needs; stale after a database write unless invalidated, and stampede risk
option: Read-through | The cache library loads from the origin on a miss. | Uniform loader and central policy | Heterogeneous sources; the loader becomes a shared dependency
option: Write-through | A write goes to the cache and the database synchronously. | Reads must see recent writes and the write rate is moderate | Write-heavy data rarely read; write latency doubles
option: Write-behind | Write to the cache, then flush to the database asynchronously. | High write rate coalescing, such as counters and telemetry | Money, orders or anything that cannot be lost; data loss on cache failure
option: Refresh-ahead | Reload hot keys before they expire. | Predictable hot keys and expensive loads | Large sparse key space; wasted loads for keys no longer hot
```

Whichever strategy you pick, update the database first and then delete the cache key.

For correctness with cache-aside on writes: update the database first, then delete (not update) the cache key. Updating the cache races with concurrent writers and can leave stale data; deleting lets the next read repopulate. To tighten the race, delay-delete (delete again after about 500 ms) or version the value (`SET` only if version is newer, using Lua or compare-and-set).

## Invalidation

"There are only two hard things in computer science: cache invalidation and naming things." Options in order of robustness:

1. **TTL only.** Accept staleness up to TTL. Simple and self-healing. Right answer for most data.
2. **Versioned keys.** Include a version or content hash (`product:123:v47`, `app.3f9a.js`). Invalidation is writing a new version; old entries age out. Best for CDN assets and config.
3. **Event-driven invalidation.** Publish change events (DynamoDB Streams, CDC, SNS) that delete keys. Fast, but events can be lost or reordered; always keep a TTL as the backstop.
4. **Explicit purge.** CloudFront invalidation (first 1 000 paths per month free, then per path; takes tens of seconds to minutes) or Redis `DEL`. Use sparingly and with wildcard prefix design.
5. **Tag-based.** Group keys by tag (for example in Redis sets) to purge a group. Watch the cost of large sets.

Standard: every cache entry has TTL as the backstop even when event invalidation exists.

## TTL jitter and avalanche protection

If 1 million keys are loaded at deploy time with a 300 s TTL, they all expire in the same second and the origin takes the full load. Add jitter: `ttl = base x (1 + random(0, 0.2))` or `base +/- 10 percent`. Also stagger warm-up after restart, use rate-limited background fill and negative caching for absent keys, and size the origin to survive a partial miss storm or protect it with load shedding.

```python
import random, time

def ttl_with_jitter(base_s: int, jitter: float = 0.2) -> int:
    return int(base_s * (1 + random.uniform(0, jitter)))
```

## Stampede protection

When a hot key expires, N concurrent requests all miss and all hit the origin.

- **Request coalescing (single-flight).** Within a process, the first miss triggers the load and others wait for its result (Go `singleflight`, Caffeine `LoadingCache`). Across the fleet, use a lock key.
- **Distributed lock with short TTL.** `SET key:lock <id> NX PX 5000`; the winner loads, others wait or serve stale. Always give the lock a TTL less than the load time bound and handle crashes.
- **Stale-while-revalidate.** Serve the expired value for a short grace period while one request refreshes. Supported by CloudFront (`stale-while-revalidate`, `stale-if-error`) and easy to implement with a soft TTL and hard TTL.
- **Probabilistic early expiration (XFetch).** Each reader may refresh early with probability that rises as expiry nears: refresh if `now - delta x beta x ln(rand()) >= expiry`, where delta is the load time. No locks needed.
- **Origin shielding.** CloudFront Origin Shield funnels all edge misses through one regional cache, collapsing global misses into one.

## Hit-ratio math

Backend load = `R x (1 - h)`. Average latency = `h x t_cache + (1 - h) x t_origin`.

| Hit ratio | Backend load at 10 000 rps | Average latency (cache 1 ms, origin 40 ms) |
|-----------|----------------------------|--------------------------------------------|
| 50 percent | 5 000 rps | 20.5 ms |
| 80 percent | 2 000 rps | 8.8 ms |
| 90 percent | 1 000 rps | 4.9 ms |
| 95 percent | 500 rps | 2.95 ms |
| 99 percent | 100 rps | 1.39 ms |

Going from 90 to 99 percent cuts origin load 10x; going from 50 to 60 percent only cuts it 20 percent. The marginal value is in the tail. Sizing: for a Zipfian access pattern (typical of web traffic), caching the top 10 to 20 percent of keys often yields 80 percent or more of hits. Memory needed = `hot_keys x (value_size + about 64 B overhead) x replica_factor`. For 20 million entries of 1 KB: about 21 GB per copy; choose r7g or similar nodes with headroom at 70 percent memory.

Cold-cache sizing: the origin must handle `R x (1 - h_cold)` for the minutes the cache needs to warm, or you must throttle. If it cannot, protect it with coalescing, a concurrency limit and shedding.

## Distributed cache (Redis/ElastiCache) specifics

- Cluster mode enabled: shard by key slot (16 384 slots); a single hot key still lives on one shard.
- Multi-AZ with automatic failover: replica promotion takes roughly 15 to 60 s; replication is asynchronous so a failover may lose recent writes. That is acceptable for a cache, not for a store of record (use MemoryDB for durable Redis semantics).
- Client: connection pooling, timeouts of 50 to 100 ms on cache calls (a slow cache must fall through to the origin, not hang), and a circuit breaker so a dead cache does not add timeout latency to every request.
- Hot keys: replicate hot values across several keys (`key#0..k`) and read a random one, or add an in-process cache with a 1 to 5 s TTL.
- Big keys: values over about 100 KB block the single-threaded event loop; compress or split.
- Sizing the connection count: instances x pool size must stay below `maxclients` (65 000 default on ElastiCache).

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Location | In-process | Distributed | Tiny hot set, extreme latency | Shared state, large set, consistency across instances |
| Invalidation | TTL | Event-driven | Staleness tolerable | Freshness critical (still keep TTL) |
| Write strategy | Cache-aside | Write-through | Read-mostly | Read-your-write needed |
| DynamoDB reads | DAX | App cache | Many callers, no code change, eventual reads fine | Need control over keys and strong consistency |
| Edge | CloudFront | None | Cacheable by URL and global audience | Fully personalized, uncacheable |

## Numbers to know

| Item | Value |
|------|-------|
| In-process cache hit | Under 1 microsecond to a few microseconds |
| Redis hit in the same AZ | About 0.3 to 1 ms |
| DAX hit | Microseconds to a few hundred microseconds |
| CloudFront edge hit | 5 to 30 ms to the user |
| Redis single node throughput | Roughly 100 000 or more ops per second for small values |
| Redis failover time | About 15 to 60 s |
| Cache call timeout | 50 to 100 ms |
| Negative cache TTL | 30 to 60 s |
| TTL jitter | 10 to 20 percent |

## Worked example

Product detail API: 20 000 rps peak, 40 ms database read, SLO p99 under 100 ms, database capacity 2 000 rps.

1. Required hit ratio: origin load must be at most 2 000 rps with margin, so target `1 - h <= 5 percent` gives 1 000 rps, h >= 95 percent.
2. Layers: CloudFront for images (versioned URLs, 1 year TTL). Detail JSON: Redis cache-aside TTL 300 s with 20 percent jitter, plus in-process 5 s for the top 1 000 products. Estimated hit ratio 97 percent.
3. Cold case: after a Redis failover, origin sees up to 20 000 rps; 10x capacity. Mitigation: single-flight per key, a concurrency limiter of 1 500 on the database path returning stale-if-error from the in-process cache or a 503 with `Retry-After`, and cache warm-up of the top 10 000 keys by a pre-loader. Load test the flush case.
4. Writes: update DB, then delete key; the change event also publishes a delete via SNS to other regions; TTL is the backstop.
5. Alarms: hit ratio below 90 percent for 5 min, evictions above 0 sustained, Redis CPU above 70 percent.

## Anti-patterns

> **Anti-pattern:** Sizing the database for the cached steady state. The first cold start, deploy or failover is then an outage.

- No TTL "because we invalidate on write".
- Updating the cache on write instead of deleting (race leaves stale value).
- Caching authorization decisions beyond a short TTL or across tenants without tenant in the key.
- Cache calls with no timeout; a slow Redis stalls every request thread.
- Storing the only copy of data in the cache.
- Caching personalized responses at the CDN under a shared key.
- Giant values and unbounded key cardinality (user IDs x query strings) that guarantee misses and evictions.

## Review questions a Bar Raiser will ask

- What is the expected hit ratio, and what does the origin see at 0 percent?
- How stale can this data be, who decided, and how does invalidation work when an event is lost?
- What stops a stampede on the hottest key?
- What happens to latency and correctness when the cache is down?
- What is in the cache key? Can one tenant ever receive another's data?
- How do you know the cache is working? Which alarm fires first?

## Related pages

- [Scaling Patterns](scaling-patterns.md)
- [Resilience Patterns](resilience-patterns.md)
- [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md)
- [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md)
- [Performance and Load Testing](performance-and-load-testing.md)
- [Reference: URL Shortener](../05-reference-architectures/url-shortener.md)
