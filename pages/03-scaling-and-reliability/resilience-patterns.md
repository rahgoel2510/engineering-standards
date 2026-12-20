---
title: Resilience Patterns
labels: reliability, resilience, aws, retries
status: draft
owner: TBD
---

Resilience is the property that a failure in one component does not become a failure of the whole system. Every remote call can be slow, fail, or return wrong answers, and the defaults in most libraries (infinite timeouts, immediate retries) turn small failures into outages. This page sets concrete defaults for timeouts, retries, budgets, circuit breakers, bulkheads, rate limiting, load shedding, graceful degradation and static stability. It comes up in every design with more than one network call.

> **Tenet:** Protect the server from its clients, and the client from its dependencies. Every call has a timeout, every retry has a budget, and every dependency has a defined failure behavior.

## In 60 seconds

- **Why it matters:** One slow dependency with no timeout fills every thread. Three layers retrying three times send 27 times the load to the weakest service, and the outage outlives the fault.
- **What you do:**
    1. Set explicit connect and request timeouts on every remote call, never infinite.
    2. Allow at most 3 attempts, with exponential backoff and full jitter.
    3. Cap retries with a budget of 10 percent of requests, at one layer.
    4. Use separate thread or connection pools per dependency, so one cannot starve the rest.
    5. Define a degraded mode per dependency and shed low-priority work first.
- **Where it fits:** Apply it at EWP design, when each remote call is drawn, and prove it at validate with fault injection.
- **Start with:** [Load Balancing](load-balancing.md): shows how overload is rejected at the edge.

## Why this matters

Scenario: service A calls B calls C. C slows from 20 ms to 8 s. B has no timeout, so its threads fill with waiting requests. A retries B three times on timeout, so B sees 4x traffic. B's health check also stalls, the load balancer ejects B hosts, and the remaining hosts take more load. Within minutes A, B and C are all down, and they stay down after C recovers because the retry load keeps them saturated. This is a metastable failure. Timeouts, budgeted retries, breakers and load shedding each remove one link in that chain.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every remote call has an explicit connect timeout (at most 1 s intra-region) and request timeout derived from the dependency's p99.9, never infinite or library default | Code review, lint rule, client config check |
| Must | Retries use exponential backoff with full jitter, a maximum of 3 attempts total, and only on idempotent operations or with idempotency keys | Code review, shared client library |
| Must | Retry volume is bounded by a retry budget (at most 10 percent of requests) or token bucket; retries happen at one layer only | Library config, design review |
| Should | Calls to dependencies that can fail wholesale use a circuit breaker with documented thresholds | Design review, ORR |
| Must | Failure domains are isolated by bulkheads: separate thread pools, connection pools or queues per dependency and per priority | Design review |
| Must | Services enforce rate limits per caller and shed load by priority at a concurrency cap, returning 429 or 503 with `Retry-After` | Load test, ORR |
| Must | Each dependency has a documented degraded mode (fallback, stale data, feature off) and it is exercised in tests | Game day evidence |
| Must | The data plane must not depend on control plane availability at request time (static stability) | Design review, fault injection |
| Should | Deadlines propagate: each hop passes remaining budget and rejects expired work | Tracing, integration tests |
| Must | Resilience mechanisms have metrics (retry rate, breaker state, shed count) and alarms | Dashboard, alarm in IaC |

## Core concepts

- **Timeout.** The upper bound a caller waits. A call without one holds a thread, socket and memory indefinitely.
- **Retry amplification.** If each of N layers retries R times, the bottom layer sees R^N times the load. With 3 attempts at 3 layers: 27x.
- **Idempotency.** A repeated request has the same effect as one. Required for safe retries.
- **Backoff and jitter.** Delay between retries grows exponentially; jitter randomizes it so clients desynchronize.
- **Metastable failure.** A system that stays in a failure state after the trigger is gone, sustained by its own retries and queues.
- **Blast radius.** The share of customers or traffic affected by a failure.
- **Static stability.** After a dependency fails, the system keeps operating with what it already has, without needing to make changes.

## Patterns

### Timeouts

Set the client timeout slightly above the dependency's p99.9 (not the mean): for a dependency with p99.9 of 400 ms, use 500 to 600 ms. Too low causes false failures and retries; too high holds resources. Rules:

- Connect timeout 100 ms to 1 s; request/socket timeout from the p99.9; never rely on defaults (many HTTP clients default to infinite or 30 to 60 s; the AWS SDK default is often 1 to 60 s depending on language and service).
- The total deadline for an operation must be less than the caller's own timeout: timeouts decrease down the call chain (client 3 s, service A 2.5 s, B 2 s, C 1.5 s) so inner work is cancelled before outer work gives up.
- Lambda: set the function timeout below the upstream's (API Gateway 29 s hard limit), and below the SQS visibility timeout divided by 6.
- Cancel work on timeout: propagate cancellation, or you pay for results nobody reads.

### Retries with exponential backoff and jitter

Retry only transient, retriable errors (timeouts, 5xx, 429, connection resets), never 4xx other than 429, and only if the operation is idempotent. Algorithm (full jitter, from the AWS Architecture Blog analysis, which beats equal jitter and decorrelated jitter in total work):

```python
import random, time

def backoff(attempt, base_ms=100, cap_ms=5000):
    return random.uniform(0, min(cap_ms, base_ms * (2 ** attempt))) / 1000.0

def call_with_retry(fn, max_attempts=3):
    for attempt in range(max_attempts):
        try:
            return fn()
        except Retriable:
            if attempt == max_attempts - 1:
                raise
            time.sleep(backoff(attempt))
```

Defaults: 3 attempts total (1 initial plus 2 retries), base 100 ms, cap 5 s (up to 20 s for background jobs), full jitter. Honor `Retry-After`. Retry at one layer only (usually the one closest to the user or the SDK, not every hop); inner layers fail fast.

### Retry budgets

A retry budget caps retries as a fraction of recent requests so that a total outage does not multiply load. Implement as a token bucket: each success adds 0.1 token (10 percent), each retry spends 1, retries stop when empty. Envoy and gRPC support this (`retry_budget` 20 percent default in Envoy; use 10 percent as our default). The AWS SDK standard retry mode and adaptive mode include token buckets and client-side rate limiting. Math: with budget 10 percent, worst-case load amplification is 1.1x rather than 3x.

### Circuit breakers

States: closed (normal), open (fail fast), half-open (probe). Opens when the failure rate in a window crosses a threshold.

| Parameter | Default |
|-----------|---------|
| Sliding window | 10 s or 100 calls minimum |
| Open threshold | 50 percent failures (or slow calls above timeout), with at least 20 calls in the window |
| Open duration | 30 s, then half-open |
| Half-open probes | 3 to 5 trial calls; close on success |
| Fallback | Cached/stale value, default, or fast error |

Use when: a dependency can fail wholesale and calls are expensive (timeouts). Do not use as the only protection (the breaker itself needs timeouts), and avoid per-instance breakers with tiny samples that flap. Failure modes: thundering herd when it closes (use half-open and slow ramp), and breaker opening on 4xx caused by caller bugs.

### Bulkheads

Separate resource pools so one slow dependency cannot consume everything: per-dependency thread pools or semaphores (for example 20 concurrent calls to the recommendation service out of 200 threads), separate connection pools, separate SQS queues per tenant tier, separate Lambda reserved concurrency, separate ALB target groups for admin and customer traffic. Choose pool sizes with Little's law: `concurrency = target_rps x p99_latency`. Cells and AZ isolation are bulkheads at the architecture level; see [Scaling Patterns](scaling-patterns.md).

### Rate limiting algorithms

| Algorithm | Behavior | Use when | Weakness |
|-----------|----------|----------|----------|
| Token bucket | Tokens refill at rate r up to burst b; request spends one | Default; allows bursts up to b, steady rate r | Needs shared state across instances for exactness |
| Leaky bucket | Constant outflow, queue absorbs bursts | Smooth output to a fixed-rate backend | Adds queueing latency |
| Fixed window | Count per window | Simple quotas (per minute, per day) | Edge burst: up to 2x at window boundary |
| Sliding window log | Timestamps stored | Exact limits | Memory heavy |
| Sliding window counter | Weighted two-window approximation | Good accuracy, low memory | Approximate |
| Concurrency limit | Cap in-flight requests | Protect CPU or downstream pools | Needs tuning (adaptive variants help) |

Implementation: distributed counters in Redis (Lua script for atomic token bucket), API Gateway usage plans and throttling (token bucket per key/stage, default 10 000 rps account level and 5 000 burst, check current quotas), AWS WAF rate-based rules for abusive IPs. Dimension limits per customer, per API key and per operation; protect expensive endpoints with lower limits. Full design in [Reference: Rate Limiter](../05-reference-architectures/rate-limiter.md).

### Load shedding

See also the per-tier concurrency caps and overload behavior in [Load Balancing](load-balancing.md#load-shedding-and-overload-behavior).

Reject excess work early to keep goodput. Triggers: concurrency above cap, queue age above threshold, CPU above 90 percent, downstream breaker open. Policy: shed by priority (health checks and writes of paid customers last; batch, prefetch, analytics first). Cheap rejection: check before parsing the body, before auth if possible (or after a cheap token check). Return 503 with `Retry-After: random(1..5)`. Details in [Load Balancing](load-balancing.md).

### Graceful degradation

Define per dependency what the customer sees without it: recommendations fall back to a static popular list; a search outage returns browse-only; a pricing-personalization failure uses list price; the review service times out so the page renders without reviews. Rules: degrade optional features first, keep the critical path minimal (checkout needs inventory, payment, and order write only), return partial results with a flag instead of a failure when safe, and test the degraded mode regularly (feature flags and fault injection).

### Static stability

A statically stable system keeps working during dependency impairment without taking new actions. Examples: pre-provision capacity across AZs so losing an AZ does not require launching instances (over-provision by 50 percent in 3 AZs to survive one loss: 3 x 0.5 = 1.5 of required, of which 2 AZs provide 1.0); cache and use the last known config and credentials when the config service or control plane is unavailable; keep routing tables local; do not make the data plane call IAM, STS, or an ASG API on the request path; use the data-plane endpoints of services (Route 53 health checks and failover records are data plane; creating records is control plane). During a regional event, control planes are often impaired first, so recovery plans that depend on creating new resources are fragile (see [Availability and Disaster Recovery](availability-and-disaster-recovery.md)).

## Trade-off table

| Mechanism | Use when | Avoid when | Cost |
|-----------|----------|-----------|------|
| Timeout | Always | Never omit | Tuning to p99.9; false failures if too tight |
| Retry | Transient errors on idempotent calls | Non-idempotent without keys; overloaded dependency without budget | Load amplification |
| Circuit breaker | Wholesale dependency failure, costly timeouts | Low-volume calls with noisy stats | Flapping; fallback code |
| Bulkhead | Shared fate between callers or features | Tiny services | Underused reserved capacity |
| Rate limit | Multi-tenant fairness, abuse | Internal trusted batch (use concurrency) | Shared state, false rejection |
| Load shedding | Overload possible | Never absent in a tier that can saturate | Customer-visible rejects |
| Static stability | High availability tiers | Low-criticality batch | Extra standing capacity |

The cards below summarise when to reach for each mechanism; the table above has the full guidance.

```compare
title: Choose a resilience mechanism
caption: Timeouts and load shedding are never optional; the rest depend on the failure you expect.
option: Timeout | Bound how long a call may take. | Always | Never omit; tune to p99.9 to avoid false failures
option: Retry | Repeat a failed call. | Transient errors on idempotent calls | Non-idempotent calls without keys, or an overloaded dependency without a budget
option: Circuit breaker | Stop calling a failing dependency. | Wholesale dependency failure and costly timeouts | Low-volume calls with noisy statistics; flapping
option: Bulkhead | Isolate capacity per caller or feature. | Shared fate between callers or features | Tiny services
option: Load shedding | Reject work when overloaded. | Any tier that can saturate | Customer-visible rejects
```

The numbers below give starting values for each mechanism.

## Numbers to know

| Item | Value |
|------|-------|
| Max attempts | 3 total |
| Backoff base / cap | 100 ms / 5 s (online), up to 20 s (background) |
| Retry budget | 10 percent of requests |
| Breaker open duration | 30 s |
| Breaker open threshold | 50 percent failures over at least 20 calls |
| Connect timeout | 100 ms to 1 s |
| Request timeout | p99.9 plus 20 to 50 percent |
| Amplification with 3 layers x 3 attempts | 27x |
| Outlier ejection cap | 50 percent of hosts |
| Concurrency (Little's law) | rps x latency |

## Worked example

Checkout calls Inventory (p99.9 300 ms), Payment (p99.9 1.2 s), Recommendations (p99.9 200 ms, optional). User-facing deadline 3 s.

1. Timeouts: Inventory 400 ms, Payment 1.5 s, Recommendations 250 ms. Total worst-case serial path: 0.4 + 1.5 = 1.9 s plus 0.5 s of local work, within 3 s even with one retry of Inventory (0.4 + 0.1 backoff + 0.4).
2. Retries: Inventory GET is idempotent: 3 attempts with full jitter, budget 10 percent. Payment POST: retry only with `Idempotency-Key` and only on connection errors and 5xx, 2 attempts.
3. Breaker on Recommendations (50 percent over 20 calls, 30 s open) with a static fallback list. Failing open costs nothing; failing closed would take down checkout.
4. Bulkheads: separate pools of 30 for Inventory, 20 for Payment, 5 for Recommendations out of 100 threads.
5. Shedding: the checkout service caps concurrency at 400; above that it returns 503 for browse and keeps capacity for purchase endpoints.
6. Test: inject 10 s latency into Recommendations and 30 percent errors into Inventory; checkout success must stay above 99 percent and p99 under 3 s.

## Anti-patterns

> **Anti-pattern:** Retrying at every layer. Three layers with three attempts each turn one failure into 27 calls to the weakest dependency.

- Infinite or default timeouts, and timeouts that grow down the chain.
- Immediate retries with no backoff or jitter (synchronized retry storms).
- Retrying non-idempotent writes without an idempotency key.
- Circuit breaker with no fallback and no metric.
- One shared thread pool for all dependencies.
- Rate limiting by instance count rather than by customer.
- Health checks that call dependencies.
- Control-plane calls on the request path (fetching config or credentials per request).
- Fallbacks that are never exercised and rot.

## Review questions a Bar Raiser will ask

- What is the timeout for each remote call, and how was it derived? Do they shrink down the chain?
- Which layer retries? What is the worst-case amplification and the retry budget?
- Is every retried operation idempotent? Show the key.
- What does the customer see when dependency X is down? Has this been tested in the last quarter?
- What happens at 2x capacity? Which requests are shed first?
- What does the system need from the control plane during a regional impairment?
- How would you know a retry storm is under way?

## Related pages

- [Load Balancing](load-balancing.md)
- [Scaling Patterns](scaling-patterns.md)
- [Availability and Disaster Recovery](availability-and-disaster-recovery.md)
- [Async Messaging](async-messaging.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
- [Reference: Rate Limiter](../05-reference-architectures/rate-limiter.md)
