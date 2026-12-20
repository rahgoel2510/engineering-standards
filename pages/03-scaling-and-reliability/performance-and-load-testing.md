---
title: Performance and Load Testing
labels: performance, testing, scaling, reliability
status: draft
owner: TBD
---

Performance work has two halves: knowing what your system does under load (measurement) and proving it will keep doing it (testing). This page covers percentile-based latency goals, test types (load, stress, soak, spike, breakpoint), workload modeling, avoiding coordinated omission, tooling on AWS, profiling and game days. It comes up before every launch, after every significant architecture change, and in every capacity review.

> **Tenet:** If you have not tested it at the load and failure conditions you claim to support, you do not support them. Measure percentiles from the customer's side, and test failure together with load.

## In 60 seconds

- **Why it matters:** A test showed an 80 ms average and passed. Real traffic then saw a p99 (slowest 1 percent) of 4 seconds, because the test hid the tail.
- **What you do:**
    1. Load test at 2x forecast peak before launching Tier 0 or Tier 1 services.
    2. Report p50, p99 and p99.9 latency, never averages alone.
    3. Send requests at a fixed arrival rate, with production-shaped data and request mix.
    4. Correct for coordinated omission, where a stalled test hides slow requests.
    5. Run failure-under-load game days twice a year.
- **Where it fits:** Run it at validate, before launch, and again before any change that alters the capacity model.
- **Start with:** [Capacity Planning and Cost](capacity-planning-and-cost.md): turn measured capacity into a sizing model.

## Why this matters

Scenario: a load test shows an average latency of 80 ms at 2 000 rps and the team signs off. In production at 1 800 rps, p99 is 4 seconds and customers abandon. The test client waited for each response before sending the next request (closed model), so when the server slowed, the client slowed too and hid the queue; averages hid the tail; and the data set fit in cache, unlike production. Three methodological errors turned a passed test into a false assurance.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Tier 0/1 services run a load test before launch and before any change that alters the capacity model, at 2x forecast peak, with results in the ORR | ORR evidence, test report in repo |
| Must | Latency goals and results are expressed in percentiles (p50, p99, p99.9), never averages alone, measured at the client or load balancer | Dashboard, test report |
| Must | Load tests use open-model (arrival-rate) workloads with production-shaped data, key skew and request mix; tests correct for coordinated omission | Test review |
| Should | A soak test of at least 4 hours (24 hours for stateful services) runs before launch to find leaks and slow degradations | Test report |
| Must | Failure-under-load tests (AZ loss, dependency latency, cache flush) are run at least twice a year for Tier 0/1 as game days | Game day record |

## Core concepts

- **Latency vs throughput.** Latency is time per request; throughput is requests per second; both depend on concurrency via Little's law: `L = lambda x W` (in-flight = arrival rate x time in system).
- **Percentiles.** pXX is the value below which XX percent of requests fall. Averages hide the tail, and at fan-out the tail dominates: if a request calls 10 backends in parallel and each has p99 of 100 ms, then about 10 percent of user requests see at least one 100 ms+ call (1 - 0.99^10). With 100 backends it is 63 percent.
- **Goodput.** Successful, in-SLO responses per second. Throughput that includes errors and timeouts is not capacity.
- **Knee and saturation.** The load level where latency begins to rise sharply; usable capacity is below it.
- **Open vs closed workload.** Closed: N virtual users each wait for a response then think, so load self-throttles when the server slows. Open: requests arrive at a rate regardless of responses, like real internet traffic, and queues grow when the server falls behind.
- **Coordinated omission.** A measurement bug where the load generator stalls with the system and so omits the requests it would have sent during the stall, making latency percentiles look far better than reality. Use tools that record intended send time (wrk2, Gatling open injection, k6 constant-arrival-rate, HdrHistogram correction).
- **Tail at scale.** Hedged requests, request timeouts and tied requests reduce the tail; see [Resilience Patterns](resilience-patterns.md).

## Test types

| Test | Goal | Shape | Pass criteria | Frequency |
|------|------|-------|---------------|-----------|
| Smoke | Is the harness and endpoint working | Minutes at 1 to 5 percent load | Zero errors | Every deploy to pre-prod |
| Load | Validate SLO at expected peak | Ramp to 1x to 1.5x peak, hold 30 to 60 min | p99 within SLO, error rate under 0.1 percent, resource headroom | Before launch and each major change |
| Stress | Find the breaking behavior | Ramp past peak until failure | Degrades gracefully (sheds, no crash, no data loss), recovers when load drops | Before launch, annually |
| Breakpoint / capacity | Find the knee and per-unit capacity | Step increase every 5 to 10 min until SLO breaks | Documented rps per instance at target latency | Quarterly or on change |
| Spike | Flash-crowd response | 1x to 5x in under 1 minute, hold, drop | Autoscale and shedding keep the SLO for priority traffic | Before known events |
| Soak (endurance) | Leaks, drift, compaction, log growth | 1x to 1.2x for 4 to 24+ hours | Flat memory, handles, latency, connection counts | Before launch, after major dependency change |
| Failure-under-load (chaos) | Resilience claims hold | Load plus fault injection | SLO or defined degraded mode holds | Twice a year for Tier 0/1 |

## Workload modeling

A synthetic uniform workload gives optimistic results. Model:

- **Request mix.** Use production access logs: share per endpoint (for example 70 percent read, 20 percent search, 10 percent write), payload sizes, and authenticated versus anonymous.
- **Key skew.** Replay or sample from the production distribution (Zipfian). Uniform keys miss hot-key and cache behavior.
- **Data volume and shape.** Test on a data set of production size (or at least 50 percent) with realistic cardinality; an empty database is fast and a full one is not.
- **Arrival pattern.** Poisson arrivals with the daily curve and burstiness; add retries as the real clients do (including client retry behavior, since it defines production load under error).
- **Think time and sessions** only for closed user-journey models; for APIs, use open arrival rate.
- **Cold and warm.** Test cold start (empty caches, new instances, JIT) as well as steady state.
- **Dependencies.** Prefer real dependencies in a production-like environment; if stubbed, stub with realistic latency distributions (including tails) and failure rates, and never with zero-latency mocks.
- **Environment parity.** Same instance types, sizes, configurations and network path; scale-model results do not extrapolate linearly because of contention (see the Universal Scalability Law in [Scaling Patterns](scaling-patterns.md)).

## Tooling on AWS and beyond

| Tool | Use when | Notes |
|------|----------|-------|
| k6 (Grafana) | Scripted HTTP/gRPC, CI-friendly, constant-arrival-rate executor | JavaScript scripts; correct open model with `constant-arrival-rate` |
| Gatling | JVM, rich scenarios, open injection | Detailed percentile reports |
| Locust | Python-based scenarios | Distributed workers; closed model by default, take care |
| wrk2 | Simple constant-rate HTTP with coordinated-omission correction | Great for micro-benchmarks |
| JMeter | Existing suites, broad protocols | Heavier, watch generator saturation |
| Distributed Load Testing on AWS (solution) | Large-scale tests orchestrated in your account on Fargate | Deploys via CloudFormation, runs JMeter/k6/Locust |
| AWS Fault Injection Service (FIS) | Fault injection: stop instances, throttle, network disruption, AZ power interruption scenario | IAM-scoped, stop conditions tied to alarms |

Load generator rules: generators must not be the bottleneck (monitor their CPU below 60 percent, network, and ephemeral ports), run them in the same region (or in the correct network position for the user path), warn the account owners and AWS support for very large tests per the current AWS testing policy, and never load test third-party or production-shared dependencies without permission. Isolate: test against a production-like environment, or production with traffic shadowing, a dedicated test tenant and safeguards (see [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)).

## Profiling and bottleneck analysis

Use the USE method (Utilization, Saturation, Errors) per resource and the RED method (Rate, Errors, Duration) per service. Order of investigation: client-side and network, load balancer (queue time, `TargetResponseTime`, surge queue for Classic, `RejectedConnectionCount`), application (thread pools, GC pauses, connection pools, lock contention), dependencies (database slow queries, cache misses), host (CPU steal, memory, disk IOPS, network PPS and bandwidth limits, EBS burst). Tools: distributed tracing (X-Ray, OpenTelemetry), continuous profilers (CodeGuru Profiler, async-profiler, pprof, Parca), flame graphs, `EXPLAIN ANALYZE` and Performance Insights for databases. Fix the biggest contributor to p99 first; always rerun the same test to confirm. See [Observability and SLOs](../01-engineering-practices/observability-and-slos.md).

## Latency budgets

Split the end-to-end target across hops before building. A 300 ms p99 API budget might be: edge and TLS 30 ms, ALB 5 ms, service logic 40 ms, cache 5 ms, database 60 ms, downstream call 100 ms, serialization and slack 60 ms. Each team owns a line; tracing shows actuals. When one hop exceeds budget, the design review decides whether to optimize, cache, parallelize or change the SLO.

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Environment | Production-like staging | Production (shadow or test tenant) | Safe, repeatable, destructive tests | Parity impossible, data scale matters |
| Workload | Open arrival | Closed users | APIs and internet traffic | Interactive journeys with real think time |
| Dependencies | Real | Stubbed with realistic latency | Integration risk is the question | Third-party limits or cost, isolating one service |
| Frequency | Per release in CI (small) | Quarterly full-scale | Regression detection | Capacity validation |
| Fault tests | Staging | Production with guardrails | Early, safe | Only way to see real dependencies; mature teams with stop conditions |

## Numbers to know

| Operation | Typical latency |
|-----------|-----------------|
| L1 cache reference | 1 ns |
| Main memory reference | 100 ns |
| SSD random read | 100 microseconds |
| Same-AZ network round trip | 0.5 ms |
| Cross-AZ round trip | 1 to 2 ms |
| Cross-region (US east to west) | 60 to 80 ms |
| US east to Europe | 80 to 100 ms |
| Redis GET (same AZ) | 0.3 to 1 ms |
| DynamoDB GetItem | Single-digit ms (p99 under about 10 ms) |
| RDS simple indexed query | 1 to 5 ms |
| S3 GET first byte | 20 to 100 ms |
| TLS handshake (TLS 1.3) | 1 RTT |
| Lambda cold start | 100 ms to a few seconds depending on runtime and VPC |
| Fan-out tail | 1 - 0.99^N probability of hitting a p99 call |

## Worked example

Search API: target p99 under 250 ms at 2 000 rps, 3 AZs, forecast peak 2 000, test goal 2x.

1. Harness: k6 `constant-arrival-rate`, 4 Fargate generators at under 50 percent CPU, production request mix from logs (70 percent queries from a Zipfian set of 100 000 terms, 30 percent filters), data set 200 million documents.
2. Breakpoint: steps of 250 rps every 5 min. At 2 750 rps p99 crosses 250 ms and CPU on the index nodes is 72 percent; the knee is about 2 500 rps for the cluster, so per-node capacity is 2 500 / 9 nodes = 278 rps, rounding to 270 for planning.
3. Load: 3 000 rps (1.5x) for 60 minutes; p99 190 ms, errors 0.02 percent.
4. Spike: 500 to 4 000 rps in 30 s; autoscale lags 3 minutes; shedding returned 503 for 18 percent of low-priority requests while priority queries held p99 at 230 ms.
5. Failure under load: terminate one AZ's nodes at 2 000 rps; p99 peaked at 310 ms for 2 minutes then recovered after scale-out; accepted with a mitigation to raise the minimum by 2 nodes per AZ so AZ loss stays under 250 ms.
6. Soak: 8 hours at 1 500 rps; heap flat; one slow memory leak found in a client library (fixed).

Result goes into the ORR as evidence and into the capacity model as per-node capacity.

## Anti-patterns

> **Anti-pattern:** Reporting average latency. Averages hide the tail that customers actually feel and that dominates fan-out systems.

- Closed-model tests that slow with the server (coordinated omission).
- Empty or tiny data sets, uniform keys, fully warm caches.
- Load generators that saturate before the system under test.
- Zero-latency mocks for dependencies.
- One-time pre-launch test never repeated while the code and data change.
- Testing only the happy path, never failure under load.
- Chasing p50 while p99.9 is broken.
- Running destructive tests without stop conditions and an owner.

## Review questions a Bar Raiser will ask

- What load did you test, why that number, and did you test beyond it until it broke?
- Is the workload open or closed? How do you know the results are not coordinated-omission-flattered?
- Show p99 and p99.9, not averages. What do the tail requests have in common?
- How does the data set size and key distribution compare with production?
- What happened in the test when an AZ went away or a dependency slowed?
- What is the measured capacity per instance, and where is it recorded?
- When will this be tested again, and what triggers a retest?

## Related pages

- [Capacity Planning and Cost](capacity-planning-and-cost.md)
- [Scaling Patterns](scaling-patterns.md)
- [Load Balancing](load-balancing.md)
- [Resilience Patterns](resilience-patterns.md)
- [Testing Strategy](../01-engineering-practices/testing-strategy.md)
- [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
