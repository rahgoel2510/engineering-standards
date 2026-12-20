---
title: Reference: Rate Limiter
labels: reference-architecture, resilience, redis
status: draft
owner: TBD
---

A rate limiter decides, in microseconds, whether a request may proceed. It protects services from overload, shares capacity fairly between tenants, caps cost, and blunts abuse. The design question is rarely "which algorithm" alone; it is where the decision runs, how counters are shared across many nodes without becoming the bottleneck, and what happens when the limiter itself fails.

> **Tenet:** A rate limiter must be faster and more available than the thing it protects, and it must fail open or closed by deliberate decision, never by accident.

## In 60 seconds

- **Design question it answers:** How do we share capacity fairly between customers, so one noisy caller cannot slow the rest?
- **Why it matters:** Without per-customer limits, one heavy caller slows everyone. A bad rule, such as a limit set to zero, can also trigger a company-wide wave of 429 errors.
- **What you do:**
    1. Default to a token bucket, with a sustained rate and a burst allowance.
    2. Update counters atomically in Redis with a Lua script, one key per call.
    3. Choose fail open or fail closed for each rule, on purpose.
    4. Return 429 with `Retry-After` and remaining-quota headers.
    5. Roll out rule changes in stages, with a canary tenant and automatic revert.
- **Start with:** [API Design](../02-system-design/api-design.md), for the limit and error rules callers will see.
- **Where it fits:** Use it as a benchmark while writing the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Problem and customer

Press release: Today we launched per-customer throttling for our platform APIs. Every customer now gets a predictable, documented quota, and a noisy neighbour can no longer slow down anyone else. Callers who exceed their quota receive a clear 429 with a Retry-After header, and the limiter adds less than 2 ms to the 99th percentile of any request.

## Requirements

Functional:
- Limit by key: API key, tenant, user, IP, or route, singly or combined (for example tenant + route).
- Support burst allowance and sustained rate (for example 100 requests/s sustained, burst 200).
- Return remaining quota and reset time in headers; return 429 when exceeded.
- Rules are configurable at runtime without a deploy and take effect within 30 s.

Non-functional:

| Attribute | Target |
|---|---|
| Added latency | p99 < 2 ms, p99.9 < 5 ms |
| Decision throughput | 500K decisions/s aggregate |
| Availability | 99.99%; higher than any protected service |
| Accuracy | Within 5% of configured limit under normal operation; never more than 2x over the limit during failures |
| Limiter outage behaviour | Fail open for tenant-fairness limits; fail closed for abuse and cost-protection limits |

## Capacity estimation

- Traffic: 500K requests/s peak across the fleet, each needing one decision.
- Keys: 1M active tenants x 5 rule dimensions = 5M live counters. Token bucket state is two numbers (tokens: 8 B, timestamp: 8 B) plus key overhead of about 80 B, so about 100 B each. 5M x 100 B = 500 MB. A single Redis node holds this; the constraint is operations per second, not memory.
- Redis throughput: one shard handles about 100K simple ops/s, a Lua script call about 50K-80K/s. 500K/s needs at least 8 shards with headroom, so plan 12-16 shards (about 30-40K/s each, 40% utilisation).
- Network: 500K x 2 round trips-worth of 200 B = 200 MB/s total, spread across shards. Fine.
- Latency budget: same-AZ Redis round trip about 0.3-0.5 ms. With local pre-check and batching, p99 of 2 ms is achievable; cross-AZ would eat 1-2 ms and is the reason for AZ-local shards or local caching tiers.

## API design

Internal decision API (called by gateway or sidecar):

```text
POST /v1/check
  { "key": "tenant:42:route:/orders", "cost": 1 }
  -> 200 { "allowed": true,  "remaining": 187, "resetMs": 640 }
  -> 200 { "allowed": false, "remaining": 0,   "retryAfterMs": 120 }
```

Edge response contract to external callers:

```text
HTTP/1.1 429 Too Many Requests
Retry-After: 1
RateLimit-Limit: 100
RateLimit-Remaining: 0
RateLimit-Reset: 1
```

Admin API: `PUT /v1/rules/{ruleId}` with `{match, algorithm, rate, burst, window, failMode}`; rules are versioned and audited. A `cost` parameter lets expensive calls (a report export) consume more tokens than cheap ones.

## Data model and storage choice

- Counter state: Redis hash or string per key, with TTL equal to the time to refill fully plus a margin, so idle keys vanish.
- Rules: DynamoDB table (ruleId, match expression, algorithm, params, failMode, version) cached in each limiter node and refreshed every 15-30 s. Rules are tiny and read-mostly; Redis is not the system of record for them.
- Why Redis: in-memory, atomic scripts, TTL, sub-millisecond. DynamoDB conditional updates work for low-rate keys (under 100/s per key) but cost more per decision and have higher tail latency, so they suit cheap "per-day quota" limits, not per-second throttling.

## High-level architecture

```diagram
stages: Client | CloudFront / WAF ~ coarse IP rate rules, 5-min windows | ALB | API Gateway / service fleet
title: Limiter SDK / sidecar in the service
stages: 1. Local token cache ~ lease of N tokens | 2. On exhaustion: Redis Lua call | 3. Rules from local cache ~ refresh 15-30 s
band: ElastiCache Redis cluster (hash-slot sharded by limit key): shard 1 ... shard N, each with 1 replica in another AZ
caption: Async: config pushes, metrics | Async: config pushes, metrics
cols: DynamoDB (rules) | CloudWatch (allowed/denied per rule)
```

The flow below follows one request through the layered limiter; the diagram above keeps the full component detail.

```flow
title: One request through the limiter
caption: The edge stops gross abuse cheaply and the service limiter handles per-tenant fairness. Click a stage for details.
lanes: Client | Edge and fleet | Limiter in the service | Shared state
stage: Send the request
  lane: Client
  icon: inbox
  purpose: The request arrives through CloudFront and the web application firewall, which apply coarse IP rate rules.
stage: Reach the service
  lane: Edge and fleet
  icon: cloud
  purpose: The load balancer and API Gateway pass it to the service fleet.
stage: Check the local token cache
  lane: Limiter in the service
  icon: check
  purpose: The limiter library or sidecar spends from a local lease of tokens, using rules cached locally and refreshed every 15 to 30 seconds.
stage: Ask Redis when tokens run out
  lane: Shared state
  icon: code
  purpose: On exhaustion, the limiter makes a Redis Lua call on the shard that owns the limit key.
  gate: Allowed or denied
stage: Record the outcome
  lane: Shared state
  icon: chart
  purpose: Allowed and denied counts per rule go to CloudWatch, and rules live in DynamoDB.
```

Each Redis shard has one replica in another availability zone.

Layering matters: AWS WAF rate-based rules stop gross abuse at the edge cheaply; the application limiter handles per-tenant fairness and business quotas.

## Deep dives

### 1. Algorithm choice

| Algorithm | Memory per key | Burst behaviour | Accuracy | Use when | Avoid when |
|---|---|---|---|---|---|
| Fixed window counter | 1 counter | Allows 2x burst at window edges | Poor at boundary | Coarse quotas (per day) | Strict per-second protection |
| Sliding window log | One entry per request | Exact | Exact | Low-volume, high-value keys (login attempts) | High rates; memory scales with limit |
| Sliding window counter | 2 counters, weighted | Smooth | About 99% accurate | General purpose, cheap | Need exact enforcement |
| Token bucket | 2 numbers | Explicit burst | Exact on average | API throttling with bursts allowed | When no burst is wanted |
| Leaky bucket | 1 queue/level | Smooths output | Exact | Shaping outbound traffic to a fragile dependency | Interactive APIs where queueing hurts latency |

Decision: token bucket as the default (burst is a feature customers expect and it is cheap), sliding window counter for per-minute and per-hour quotas, sliding window log only for security-sensitive limits such as 5 login attempts per 15 minutes.

### 2. Atomic distributed counters with Redis Lua

Read-modify-write from many nodes races; a Lua script executes atomically on the shard. Token bucket script:

```text
-- KEYS[1] = bucket key
-- ARGV: rate (tokens/s), burst, now_ms, cost
local d = redis.call('HMGET', KEYS[1], 'tokens', 'ts')
local tokens = tonumber(d[1]) or tonumber(ARGV[2])
local ts     = tonumber(d[2]) or tonumber(ARGV[3])
local delta  = math.max(0, tonumber(ARGV[3]) - ts)
tokens = math.min(tonumber(ARGV[2]), tokens + delta * tonumber(ARGV[1]) / 1000)
local allowed = 0
if tokens >= tonumber(ARGV[4]) then tokens = tokens - tonumber(ARGV[4]); allowed = 1 end
redis.call('HMSET', KEYS[1], 'tokens', tokens, 'ts', ARGV[3])
redis.call('PEXPIRE', KEYS[1], math.ceil(ARGV[2] / ARGV[1] * 1000) + 1000)
return {allowed, math.floor(tokens)}
```

Notes: pass `now` from the caller or use `redis.call('TIME')`; clock skew between app nodes is a real error source, so prefer Redis server time. One key per script call keeps it single-shard in cluster mode; never write cross-key scripts that span slots. Preload with `SCRIPT LOAD` and call by SHA to avoid sending the script body.

### 3. Reducing the Redis round trip and surviving its failure

- Token leasing: a node requests a lease of, say, 10% of a key's per-second rate from Redis and spends it locally, cutting Redis calls 10-50x for hot keys at the cost of accuracy bounded by leased amount. Use leases for high-rate keys and exact calls for low-rate ones.
- Local fallback: if Redis times out (budget 5 ms), the node falls back to a local limiter set to limit / expected-node-count. Accuracy degrades but never to unlimited, which bounds overshoot to roughly 2x.
- Fail mode is per rule. Fairness limit: fail open. Login throttle, paid-API cost cap: fail closed or local-only. See [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md) for timeouts and circuit breakers on the limiter call itself.
- Hot keys: one tenant doing 50K/s sits on one shard. Split the key into k sub-buckets (`key#0..k-1`), each with limit/k, and pick randomly; accept slight inaccuracy.

## Scaling and bottlenecks

| Load | What breaks | Response |
|---|---|---|
| 10x (5M/s) | Redis shard CPU; Lua calls | Leasing for the top 1% of keys, 100+ shards, client-side routing by hash slot |
| 10x | Cross-AZ latency | AZ-local replicas used for approximate reads, primary for writes; or per-AZ limiters with split quotas |
| 100x | Rule cache fan-out and config propagation | Push via SNS/AppConfig with staged rollout; versioned rules |
| 100x | Cost of per-request network call | Move to sidecar with local approximate counters and periodic gossip/sync (eventual accuracy 1-5%) |

## Failure modes and degradation

- Redis shard failover (10-30 s): requests to that shard use the local fallback; replica promotion restores state minus up to 1 s of writes, which means up to 1 s of extra allowance, acceptable.
- Bad rule deployed (limit set to 0): rules go through staged rollout with a canary tenant and an automatic revert if the 429 rate exceeds 2x baseline. This is a classic self-inflicted outage.
- Retry storms: a 429 without Retry-After causes clients to hammer. Always include Retry-After with jitter guidance and document client backoff (exponential, full jitter).
- Clock drift: use Redis time; never client time.

## Security and cost

- Key identity must come from authenticated context (API key, signed token), not from a spoofable header; for IP limits use the trusted proxy chain from the ALB, not raw X-Forwarded-For.
- Rate limit the rate-limit admin API itself, and audit every rule change.
- Cost: ElastiCache dominates. 16 shards with replicas of a mid-size node is a modest, fixed cost; leasing lowers node count more than any other lever. Compare against the cost of one overloaded-database incident.

## Trade-offs and alternatives rejected

| Alternative | Why rejected |
|---|---|
| Per-node in-memory limits only | Limit multiplies by fleet size and moves with autoscaling |
| DynamoDB atomic counters for per-second limits | Cost per decision and p99 too high; throttles itself at hot keys |
| Fixed window everywhere | Edge-of-window double burst defeats the protection |
| Always fail open | Turns a cache outage into a cost or abuse incident for paid APIs |
| Always fail closed | Turns a limiter outage into a full API outage |
| Centralised limiter as a separate hop | Adds a network hop and a new SPOF; prefer library or sidecar |

## AWS mapping

| Need | Service | Why |
|---|---|---|
| Edge abuse control | AWS WAF rate-based rules, CloudFront | Cheapest place to drop gross abuse |
| Per-tenant quotas at the API tier | API Gateway usage plans for simple cases | No code; limited flexibility |
| Custom counters | ElastiCache for Redis (cluster mode, Multi-AZ) | Atomic Lua, sub-ms |
| Rules store | DynamoDB plus AWS AppConfig for staged rollout | Safe configuration deployment |
| Metrics | CloudWatch embedded metrics | Per-rule allowed/denied |

## Operational metrics and alarms

| SLI | SLO | Alarm |
|---|---|---|
| Limiter added latency p99 | < 2 ms | Page above 5 ms for 5 min |
| Limiter error/timeout rate | < 0.1% | Page above 1% (fallback active) |
| Redis shard CPU | < 60% | Ticket at 70%, page at 85% |
| Denied ratio per tenant | Informational | Alert on step-change of 3x baseline |
| Rule propagation delay | < 30 s | Ticket above 2 min |
| Fallback-mode duration | 0 | Any occurrence creates a ticket |

## Review questions a Bar Raiser will ask

1. What happens to a paid API's cost cap if Redis is unreachable for 10 minutes?
2. Prove the Lua script is atomic and correct across a shard failover. What is the worst-case over-allowance?
3. How does a 50K/s single-tenant key avoid melting one shard?
4. Which limits fail open and which fail closed, and who signed off on each?
5. How do you roll out a rule change without risking a global 429 storm?
6. How do client SDKs behave on 429, and have you load-tested retry amplification?

## Related pages

- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
- [Load Balancing](../03-scaling-and-reliability/load-balancing.md)
- [Caching](../03-scaling-and-reliability/caching.md)
- [API Design](../02-system-design/api-design.md)
- [Reference: URL Shortener](url-shortener.md)
