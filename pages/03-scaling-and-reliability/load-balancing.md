---
title: Load Balancing
labels: scaling, aws, load-balancing, reliability
status: draft
owner: TBD
---

A load balancer is the first component that decides whether a traffic spike becomes a good day or an incident. It spreads requests across healthy capacity, hides instance failure from clients, terminates TLS, and, if designed well, sheds load it cannot serve instead of collapsing. This page covers the layers (L4 and L7), the AWS products, the algorithms, health checks, draining, global routing, client-side balancing and overload behavior. It comes up in every design review that has more than one instance of anything.

> **Tenet:** A load balancer that cannot say no will eventually say nothing. Every tier needs a defined overload behavior, and health checks must tell the truth about the ability to serve.

## In 60 seconds

- **Why it matters:** A health check on the Application Load Balancer (ALB) that only says "process is up" keeps sending traffic to slow hosts. Clients retry, and the fleet stays down even after the database recovers.
- **What you do:**
    1. Put internet-facing HTTP services behind an ALB; give no instance a public IP.
    2. Keep health checks shallow; check dependencies only on a separate path.
    3. Set deregistration delay to p99.9 (slowest 0.1 percent) request time plus 5 seconds.
    4. Use least outstanding requests routing unless you document a reason.
    5. Cap concurrent requests per tier; return 429 or 503 with Retry-After above it.
- **Where it fits:** Decide it at EWP design, then prove it at validate with a load test that includes a rolling deploy.
- **Start with:** [Resilience Patterns](resilience-patterns.md): retries and load shedding work together with these health checks.

## Why this matters

Scenario: a service runs ten instances behind an ALB with a health check that returns 200 whenever the process is up. A downstream database slows down. Requests pile up, threads exhaust, but `/health` is served by a separate thread pool and keeps returning 200. The ALB keeps sending equal traffic to all ten. Latency climbs, clients time out and retry, retries add 3x load, and the fleet is in a metastable failure that survives even after the database recovers. Three decisions would have prevented it: a health check that reflects local ability to serve, least-outstanding-requests routing that steers away from slow hosts, and load shedding at a concurrency cap.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every internet-facing HTTP service sits behind an ALB (or CloudFront plus ALB); no instance has a public IP | AWS Config rule, SCP denying public IPs on service subnets |
| Must | Load balancers span at least 2 AZs (3 for quorum systems) with cross-zone enabled on ALB and evaluated explicitly on NLB | Config rule, ORR checklist |
| Must | Health checks are shallow for the load balancer and deep only through a separate monitored path; a failing dependency must not eject the whole fleet | Design review, ORR |
| Must | Deregistration delay is set to at least the p99.9 request duration plus 5 seconds, and services handle SIGTERM by finishing in-flight work | Load test with rolling deploy, deployment pipeline check |
| Should | HTTP target groups use `least_outstanding_requests` routing unless a documented reason requires round robin | Config rule on target group attributes |
| Must | Stickiness is not used for correctness; session state lives in a shared store or the token | Design review |
| Must | Every tier enforces a concurrency or queue-depth cap and returns 429 or 503 with `Retry-After` when exceeded | Load test (see [Performance and Load Testing](performance-and-load-testing.md)), ORR |
| Should | Services emitting more than 1 000 requests per second use a documented balancing strategy for service-to-service calls (client-side, mesh or internal NLB/ALB) | Design review |

## Core concepts

- **L4 (transport) balancing.** Decisions use IP, port and protocol only. The balancer forwards TCP/UDP flows without reading payload. Very low latency (tens of microseconds added), millions of connections, static IPs, source IP preservation. It cannot route by path or header.
- **L7 (application) balancing.** The balancer terminates the client connection, parses HTTP, and opens its own connections to targets. It can route by host, path, header, query string, and method, do redirects, authenticate with OIDC/Cognito, and reuse backend connections. It adds roughly 1 to 5 ms and has per-request cost.
- **Target.** An instance, IP, Lambda function or another ALB that receives traffic from a target group.
- **Health check.** A probe the balancer issues to decide whether a target is eligible. Defines the failure-detection time.
- **Connection draining (deregistration delay).** The window after a target is removed during which in-flight requests may finish but no new requests arrive.
- **Cross-zone balancing.** Whether a node in one AZ may send traffic to targets in other AZs.
- **Overload behavior.** What the tier does when offered load exceeds capacity: queue, shed, or fall over.

## AWS load balancer products and when to use each

| Product | Layer | Use when | Avoid when | Notes |
|---------|-------|----------|-----------|-------|
| Application Load Balancer (ALB) | L7 HTTP/HTTPS/gRPC/WebSocket | Default for web and API services; path or host routing, OIDC auth, Lambda targets, WAF | You need static IPs, non-HTTP protocols, or extreme connection counts | Scales automatically in minutes; pre-warm via AWS support for known step-function spikes. Cross-zone always on |
| Network Load Balancer (NLB) | L4 TCP/UDP/TLS | Non-HTTP protocols, static or Elastic IPs, PrivateLink endpoint services, ultra-low latency, millions of flows | You need header-based routing or WAF directly | Cross-zone off by default (extra inter-AZ cost if enabled). Preserves client IP. Flow hashing keeps a connection on one target |
| Gateway Load Balancer (GWLB) | L3 plus GENEVE | Inserting inspection appliances (firewalls, IDS/IPS) transparently | Application traffic distribution | Transparent bump-in-the-wire; see [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md) |
| Classic Load Balancer | L4/L7 | Never for new work | Always | Legacy; migrate |

Decision rule: HTTP or gRPC means ALB. Anything else, or a hard need for static IPs or PrivateLink, means NLB. Appliance chaining means GWLB. A common composition is NLB in front of ALB (NLB gives static IPs, ALB gives routing), at the cost of an extra hop.

## Balancing algorithms

| Algorithm | How it picks | Strength | Weakness | Use when |
|-----------|--------------|----------|----------|----------|
| Round robin | Next target in rotation | Simple, even for uniform short requests | Ignores request cost and host speed; a slow host keeps getting its share | Homogeneous, short, similar-cost requests |
| Weighted round robin | Rotation proportional to weights | Canary (5 percent) and heterogeneous fleets | Weights are static | Gradual rollouts, mixed instance sizes |
| Least connections | Fewest open connections | Adapts to long-lived connections | Counts connections, not work; multiplexed HTTP/2 hides load | TCP and WebSocket workloads |
| Least outstanding requests (LOR) | Fewest in-flight requests | Naturally avoids slow or failing hosts | Needs per-request accounting | Default for ALB HTTP services |
| Power of two choices (P2C) | Sample two targets at random, send to the less loaded | Near-optimal with O(1) state; avoids herd on the single least-loaded host | Needs load signal; randomness | Client-side and mesh balancing, large fleets |
| Consistent hashing | Hash key to a ring; node owns an arc | Cache and shard affinity; minimal reshuffle on membership change | Hot keys, uneven arcs unless virtual nodes are used | Caches, stateful sharded services |
| Ring hash (Envoy) | Consistent hash with many virtual nodes per host | Smooth distribution with weights | Slower to rebuild; imbalance at small host counts | Session affinity without cookies |
| Maglev | Lookup table built by permutation preference | Very even spread, fast lookup, minimal disruption | Table rebuild cost; not exact minimal reshuffle | High-throughput L4 and Envoy maglev policy |

The cards below pick out the algorithms most teams choose between; the table above lists all eight.

```compare
title: Choose a balancing algorithm
caption: Start from the request shape: short and uniform, long-lived, or tied to a key.
option: Round robin | The next target in rotation. | Simple and even for uniform short requests | Ignores request cost and host speed
option: Least outstanding requests | The fewest in-flight requests. | Naturally avoids slow or failing hosts; default for ALB HTTP services | Needs per-request accounting
option: Least connections | The fewest open connections. | Adapts to long-lived connections such as TCP and WebSocket | Counts connections, not work
option: Power of two choices | Sample two targets at random and send to the less loaded. | Near-optimal with little state; good for client-side and mesh balancing | Needs a load signal
option: Consistent hashing | A hash of the key maps to a node on a ring. | Cache and shard affinity with minimal reshuffle | Hot keys and uneven arcs unless virtual nodes are used
```

The two paragraphs below explain why the last two algorithms work.

Why P2C works: if you choose a random target, the maximum load on any server is about log n / log log n times the average. If you sample two and pick the lesser, it drops to about log log n, an exponential improvement, with almost no state. This is the algorithm to reach for when you cannot see global load.

Consistent hashing detail: map each node to many points (100 to 200 virtual nodes) on a ring. A key goes to the first node clockwise. Adding or removing a node moves only about 1/N of keys, versus nearly all with `hash(key) mod N`. Bounded-load variants cap any node at (1 + epsilon) times the average to survive hot keys.

## Health checks

Health checks define failure detection time and whether a partial dependency failure becomes a total outage.

- **Shallow check.** Process is up, listener accepts, thread pool has capacity, local config loaded. Cheap, safe for the load balancer.
- **Deep check.** Verifies dependencies (database, downstream). Dangerous as a load balancer signal: if a shared dependency blips, every target fails together and the balancer ejects the entire fleet (or, with fail-open, ignores all checks). Use deep checks for canaries, synthetic monitors and dashboards, not for target eligibility.
- **Fail-open.** When all targets are unhealthy, ALB routes to all of them rather than none. Do not rely on it, but know it exists.

Interval math: detection time is about `interval x unhealthy_threshold`. With the default ALB interval of 30 s and threshold 2, a dead host receives traffic for up to 60 s. For a user-facing API use interval 10 s, unhealthy threshold 2, healthy threshold 3, timeout 5 s (below interval): detection in 20 s. Faster intervals multiply probe load on small services (10 s interval across 3 balancer nodes per AZ is still trivial; 1 s intervals on 1 000 targets is not). NLB minimum interval is 10 s; use connection-level failures and passive signals (resets, timeouts) for faster ejection.

Return codes: 200 only when the instance can accept a request now. Return 503 during startup, shutdown and when the local concurrency cap is saturated by more than, say, 90 percent for a sustained window (and understand this can eject a loaded host and push load onto peers; pair it with autoscaling).

```text
GET /health/lb       -> shallow: process, event loop, thread pool, local circuit state
GET /health/ready    -> readiness: warm caches, config loaded (used at deploy, not by LB)
GET /health/deep     -> dependency checks (used by canary and dashboards only)
```

## Connection draining, deregistration delay and slow start

- **Deregistration delay.** Default 300 s on ALB/NLB target groups, which makes deploys slow and scale-in glacial. Set it to p99.9 request duration plus a buffer: for a 2 s API, 15 to 30 s; for long uploads or WebSockets, size to the session or force reconnect with a client-side jittered retry. The target keeps its existing connections; new connections go elsewhere.
- **SIGTERM handling.** On SIGTERM: fail the shallow health check immediately, keep serving in-flight work, close idle keep-alive connections with `Connection: close`, exit when drained or after a hard timeout. ECS `stopTimeout` and Kubernetes `terminationGracePeriodSeconds` must exceed the deregistration delay.
- **Slow start.** ALB can ramp a new target's share linearly over 30 to 900 s (`slow_start.duration_seconds`). Use 30 to 120 s for JVM or cache-dependent services. Slow start and LOR do not work together on an ALB (verify against current AWS documentation); choose one. Test the combination you choose.
- **Keep-alive mismatch.** Set the application idle timeout higher than the ALB idle timeout (default 60 s) to avoid 502s from the server closing a connection the balancer thinks is open.

## Sticky sessions and why to avoid them

Cookie-based stickiness (ALB duration cookie or application cookie) pins a client to a target. Problems: uneven load (a few heavy users pin one host), slow scale-in (hosts cannot drain), data loss when the host dies, and it hides statefulness that blocks horizontal scaling. Alternatives: store sessions in ElastiCache or DynamoDB, or use signed stateless tokens (JWT with short expiry). Accept stickiness only for protocols that truly bind to a host (some WebSocket and upload-resume flows) and document the failure behavior on host loss.

## TLS termination

| Option | Use when | Cost and risk |
|--------|----------|---------------|
| Terminate at ALB/NLB with ACM certificate | Default; central cert rotation, offloads CPU | Plaintext inside the VPC unless re-encrypted |
| Terminate at ALB and re-encrypt to targets | Compliance requires encryption in transit end to end | Extra CPU on targets; certs on instances |
| TLS passthrough on NLB (TCP listener) | End-to-end mTLS, client cert validation at the app | No L7 features, app manages certs |
| ALB mTLS (verify or passthrough mode) | Client certificates for B2B or device identity | Trust store management |

Standards: TLS 1.2 minimum, prefer the `ELBSecurityPolicy-TLS13-1-2-2021-06` family, ACM-managed certificates with auto-renewal, HTTP to HTTPS redirect at the listener. See [Security Engineering](../01-engineering-practices/security-engineering.md).

## Cross-zone balancing

With cross-zone on, each balancer node spreads requests across all registered targets in all AZs, so uneven target counts per AZ do not cause uneven load. With it off, each AZ's balancer node only talks to its own AZ's targets, so an AZ with 2 targets next to an AZ with 8 gets the same traffic share per node and the small AZ overheats. Cross-zone costs inter-AZ data transfer on NLB (about 0.01 USD per GB each way) and is free on ALB. Rule: keep AZ target counts equal and use cross-zone on; if you turn it off on NLB for cost or latency, you must have per-AZ capacity to carry a full AZ share and alarms on per-AZ imbalance.

## Global load balancing

| Mechanism | What it does | Use when | Failure behavior |
|-----------|--------------|----------|------------------|
| Route 53 simple/weighted | DNS answers with weights | Canary across regions, blue/green | Clients cache by TTL (use 60 s) |
| Route 53 latency-based | Answers with lowest-latency region | Multi-region active-active | Needs health checks to skip a failed region |
| Route 53 failover | Primary and secondary with health check | Active-passive DR | Failover bounded by TTL plus check time |
| Route 53 geolocation / geoproximity | Routes by user location or bias | Data residency, regional content | Needs a default record |
| Global Accelerator | Anycast static IPs, enters AWS backbone at nearest edge, health-based endpoint routing | Non-cacheable TCP/UDP or HTTP, fast failover (30 s or less), static IPs | No DNS TTL problem; endpoint weights and traffic dials |
| CloudFront | CDN plus origin failover, caching and WAF at edge | Cacheable content, TLS at edge, API acceleration | Origin groups fail over on 5xx or timeouts |

DNS-based failover is limited by client and resolver caching: even with a 60 s TTL, some clients hold records longer. For hard recovery objectives under 2 minutes, prefer Global Accelerator or application-level retry across two endpoints. Health checks used for failover must be evaluated from multiple regions and test a path that proves the region can serve, but see the shallow versus deep warning above: a region-level deep check is appropriate here because the decision is region failover, and it must have a calculated blast radius and a manual override. See [Availability and Disaster Recovery](availability-and-disaster-recovery.md).

## Client-side load balancing and service mesh

Server-side (a load balancer between caller and callee) adds a hop, a cost and a shared failure point. Client-side balancing puts the logic in the caller: it discovers endpoints (Cloud Map, DNS SRV, Eureka, Kubernetes endpoints) and applies P2C or LOR with outlier ejection. Service meshes (Envoy via App Mesh, Istio, VPC Lattice) centralize this in a sidecar or managed layer, adding retries, timeouts, mTLS and telemetry uniformly.

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Internal ALB/NLB | Small number of services, simple ops | Very high east-west volume or latency-critical hops | Per-LCU cost plus extra hop |
| Client-side library | Few languages, strong platform team | Many languages; library skew | Library maintenance |
| Sidecar mesh (Envoy) | Many services, uniform policy, mTLS everywhere | Small teams; operational complexity | CPU and memory per pod, control plane ops |
| VPC Lattice | Cross-VPC and cross-account service networking on AWS | Needs of non-HTTP protocols (check current support) | Per-hour and per-GB fees |

Whichever you choose, enable outlier detection: eject a host after 5 consecutive 5xx for 30 s with exponential increase, but never eject more than 50 percent of hosts (panic threshold) so a systemic failure does not remove all capacity.

## Load shedding and overload behavior

A server has a throughput ceiling. Past it, latency grows without bound if requests queue, goodput (successful responses) collapses because clients time out before service completes, and retries make it worse. Shedding rejects excess work early and cheaply so admitted work finishes. The shedding patterns and triggers are also described under Load shedding in [Resilience Patterns](resilience-patterns.md#load-shedding); keep the two in step.

- **Concurrency cap.** Limit in-flight requests per instance to about 1.5 to 2 times the measured knee of the throughput curve (Little's law: concurrency = throughput x latency). Return 503 or 429 immediately above it.
- **Adaptive limits.** Netflix-style gradient or AIMD concurrency limiters tune the cap from observed latency instead of a guess.
- **Prioritized shedding.** Drop low-priority traffic (batch, prefetch, health of optional widgets) first; protect login, checkout and health traffic. Classify on a header set by the edge, not by the client's self-claim.
- **Queues must be bounded and short.** A queue that lets requests wait longer than the client timeout turns work into waste. Use LIFO or deadline-aware dequeue so the freshest requests are served.
- **Propagate deadlines.** Pass the remaining time budget downstream; reject a request that has already expired.
- **Signal clearly.** 429 for client rate, 503 for server overload, with `Retry-After` and jitter hints. Clients must honor it (see [Resilience Patterns](resilience-patterns.md)).

## Architecture diagram

```diagram
title: Clients to Region A (3 AZs)
stages: Clients | Route 53 ~ latency + health
caption: Static, cacheable | Anycast, TCP/UDP
stages: CloudFront + WAF | Global Accelerator
caption: Region A (3 AZs), cross-zone on
stages: AZ-a ALB node | AZ-b ALB node | AZ-c ALB node
caption: Per AZ: svc x4, cap=200 in-flight
stages: svc x4 ~ cap=200 in-flight | svc x4 ~ cap=200 in-flight | svc x4 ~ cap=200 in-flight
band: Target group: round robin + slow start 60s (LOR is the default; see worked example), dereg delay 30s, shallow health 10s x2
band: Internal east-west calls: client-side P2C + outlier ejection
stages: Downstream tier
```

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Layer | ALB (L7) | NLB (L4) | HTTP routing, WAF, auth | Static IP, non-HTTP, PrivateLink |
| Algorithm | LOR | Round robin | Variable request cost | Uniform tiny requests |
| Health check depth | Shallow | Deep | LB eligibility | Canary and monitors |
| East-west | Internal LB | Client-side or mesh | Few services | Many services, high volume |
| Global | Route 53 | Global Accelerator | Cost, simple, tolerant of TTL | Sub-minute failover, static IPs |

## Numbers to know

| Item | Value |
|------|-------|
| ALB added latency | Roughly 1 to 5 ms |
| NLB added latency | Tens to low hundreds of microseconds |
| ALB default idle timeout | 60 s |
| ALB default deregistration delay | 300 s (override it) |
| Default ALB health check | 30 s interval, threshold 5 healthy and 2 unhealthy |
| NLB flows | Millions of concurrent connections |
| DNS TTL for failover records | 60 s, effective failover often 2 to 5 minutes |
| Global Accelerator failover | About 30 s or better |
| P2C max-load imbalance | O(log log n) versus O(log n / log log n) random |
| Cross-AZ data transfer | About 0.01 USD per GB each direction |

## Worked example

Service: checkout API, peak 4 000 rps, p50 40 ms, p99 250 ms, 3 AZs, instances handle 250 rps at the knee.

1. Concurrency per instance at the knee by Little's law: 250 rps x 0.05 s average = about 12 in-flight. Set the cap at 24 (2x) and return 503 above it.
2. Capacity: 4 000 / 250 = 16 instances at peak. Survive an AZ loss at peak: remaining two AZs must carry 4 000, so 8 instances per AZ minimum, 24 total at steady peak, or 16 with scale-out in under 2 minutes plus acceptance of a brief shed. We choose 18 (6 per AZ) with target-tracking autoscaling and priority shedding: after AZ loss, 12 instances carry 3 000 rps, shed batch traffic, scale to 16 in about 3 minutes.
3. Health check: interval 10 s, unhealthy threshold 2, timeout 5 s. Detection 20 s. Deregistration delay 30 s (p99.9 = 1.2 s plus a buffer for uploads).
4. Algorithm round robin with slow start 60 s so a cold JVM does not receive a full share. Slow start and least outstanding requests do not work together on an ALB (verify against current AWS documentation), so this is the documented reason to depart from the default.
5. Verify with a load test that kills one AZ's targets and confirms goodput holds above 95 percent of the offered priority traffic.

## Anti-patterns

> **Anti-pattern:** Health check that calls the database. A database blip ejects every host at once, converting a partial degradation into a full outage.

- Default 300 s deregistration delay on a 200 ms API: deploys take hours.
- Sticky sessions as the session store.
- Unbounded accept queues and no concurrency cap: latency grows until clients time out and retry.
- Round robin across hosts of unequal speed or after a host gets slow.
- Cross-zone off with unequal target counts per AZ.
- DNS failover with a 24 h TTL.
- One shared internal ALB for every service: a bad rule or a noisy tenant becomes a shared fate.
- Ejecting 100 percent of hosts on outlier detection (no panic threshold).

## Review questions a Bar Raiser will ask

- What does a health check at this tier prove, and what happens to the fleet if the database is down?
- What is the per-instance concurrency cap, and what does the instance return above it?
- How long does a rolling deploy take, and is it bounded by deregistration delay?
- What happens to traffic if an entire AZ disappears at peak? Show the arithmetic.
- Why is this algorithm correct for this request distribution? What about hot keys?
- How is failover across regions triggered, and what is the worst-case client-visible time?
- Which clients retry, and have you shown retries cannot amplify an overload?

## Related pages

- [Scaling Patterns](scaling-patterns.md)
- [Resilience Patterns](resilience-patterns.md)
- [Availability and Disaster Recovery](availability-and-disaster-recovery.md)
- [Performance and Load Testing](performance-and-load-testing.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
- [Reference: Rate Limiter](../05-reference-architectures/rate-limiter.md)
- [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md)
