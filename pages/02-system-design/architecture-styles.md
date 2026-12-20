---
title: Architecture Styles
labels: system-design, architecture, microservices, serverless
status: draft
owner: TBD
---

An architecture style is a repeatable shape for decomposing a system and connecting its parts. Choosing one is mostly a decision about team structure, deployment independence and failure isolation, not about technology fashion. This page compares monolith, modular monolith, service-oriented and microservices, serverless, event-driven and cell-based styles, with explicit triggers for moving from one to another. It comes up at the start of any new system and whenever a team argues about splitting or merging services.

> **Tenet:** Start with the simplest architecture that meets the numbers, and write down the trigger that makes you leave it. Microservices are an organizational scaling tool before they are a technical one.

## In 60 seconds

- **Why it matters:** A six-person team split a new product into 14 services on day one. Every feature crossed four services, and 40 percent of their time went to pipelines.
- **What you do:**
    1. Start with a modular monolith unless you can show a need to split.
    2. Name your style, the options you rejected and the trigger to change.
    3. Let each service own its data; nobody else touches its datastore.
    4. Keep synchronous call chains to three services deep, with timeouts and fallbacks.
- **Start with:** [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md), because the next question is where to cut.
- **Where it fits:** Use it while writing the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a six-person team decomposes a new product into 14 microservices on day one. Every feature crosses four services, local development needs 14 containers, a distributed trace is required to debug a form submission, and the team spends 40 percent of its time on deployment pipelines and contract versions. Meanwhile an adjacent 300-person organization runs a single monolith with a 3-hour build and weekly releases, where every deploy is a risk to every team. Both are mismatches between style and context; the right answer for each is different.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Design documents name the chosen architecture style, the alternatives considered and the trigger that would change the choice | Design review gate |
| Must | A service owns its data; no other service reads or writes its datastore directly | Architecture review, IAM and network policy, dependency scan |
| Should | New systems start as a modular monolith or a small number of services (fewer than 1 per 5 engineers) unless independent scaling or deployment is demonstrated | Architecture review |
| Must | Synchronous call chains are at most 3 services deep on the critical path, and each hop has timeouts and a fallback | Design review, tracing analysis |

## Core concepts

- **Coupling.** Degree to which a change in one part forces change in another. Types: build-time, deploy-time, runtime (synchronous dependency), data (shared schema), temporal (both must be up).
- **Cohesion.** How related the responsibilities inside a unit are.
- **Deployment unit.** The thing you ship independently. Independent deployability is the defining property of services.
- **Conway's law.** System structure mirrors the communication structure of the organization that builds it. Choose the architecture and the team structure together (the inverse Conway maneuver).
- **Distributed monolith.** Services that must be deployed together or fail together. It has all the costs of distribution and none of the benefits.
- **Failure domain.** What fails together. Style choices change this: one process, one service, one cell.

## Styles compared

| Style | Description | Use when | Avoid when | Cost |
|-------|-------------|----------|-----------|------|
| Monolith | One deployable, one database | Small team, new product, unclear domain, high change rate across features | Many teams stepping on each other, wildly different scaling profiles | Build and release coupling; scaling is all-or-nothing |
| Modular monolith | One deployable with enforced module boundaries and module-owned tables | Default starting point; clear seams without network cost | Teams need separate release cadence or different runtimes | Needs discipline (ArchUnit, module APIs); one failure domain |
| Service-oriented / macro-services | A few coarse services aligned to business areas | 20 to 100 engineers, a few clear domains | Small teams or unclear boundaries | Cross-service contracts, ops overhead |
| Microservices | Many small independently deployable services, each owning its data | Many autonomous teams, independent scaling and release, polyglot needs | Small teams; chatty domains; weak platform and observability | Distributed systems complexity, platform investment, consistency challenges |
| Serverless (Lambda, Step Functions, API Gateway, EventBridge) | Managed functions and glue; scale to zero | Spiky or low-volume workloads, event processing, glue, small teams | Steady high throughput (cost), long-running or latency-critical with cold starts, heavy local state | Vendor coupling, cold starts, limits (15 min, 10 GB memory, concurrency), local testing |
| Containers (ECS/EKS/Fargate) | Long-running services in containers | Steady load, rich runtimes, portability | Tiny workloads (overhead), no ops skill for Kubernetes | Cluster ops (EKS), cost of idle capacity |
| Event-driven | Components react to events via brokers | Decoupling in time, fan-out, integrations; see [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md) | Need immediate consistent answer | Debugging flow, eventual consistency |
| Cell-based | Many independent full copies of a stack, each serving a subset of customers | High blast-radius concern, large multi-tenant scale; see [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md) | Small scale | Router, N deployments, rebalancing |

The cards below give the shape of each style at a glance; the table above keeps the full rules.

```compare
title: Choose an architecture style
caption: Start with the modular monolith and move to a more distributed style only when a listed strength is a real need.
option: Monolith | One deployable and one database. | Small team, new product, unclear domain, high change rate across features | Many teams stepping on each other; build and release coupling; scaling is all-or-nothing
option: Modular monolith | One deployable with enforced module boundaries. | Default starting point; clear seams without network cost | Teams that need separate release cadence; needs discipline; one failure domain
option: Service-oriented or macro-services | A few coarse services aligned to business areas. | 20 to 100 engineers with a few clear domains | Small teams or unclear boundaries; cross-service contracts and ops overhead
option: Microservices | Many small services, each owning its data. | Many autonomous teams; independent scaling and release | Small teams, chatty domains, weak platform; distributed systems complexity
option: Serverless | Managed functions and glue that scale to zero. | Spiky or low-volume workloads, event processing, small teams | Steady high throughput, long-running work; vendor coupling and cold starts
option: Containers | Long-running services in containers. | Steady load, rich runtimes, portability | Tiny workloads; cluster operations and idle capacity cost
option: Event-driven | Components react to events through brokers. | Decoupling in time, fan-out, integrations | Needs an immediate consistent answer; harder debugging and eventual consistency
option: Cell-based | Many independent full copies of a stack, each serving some customers. | High blast-radius concern, large multi-tenant scale | Small scale; needs a router, N deployments and rebalancing
```

The worked example later on this page shows the choice applied.

## Patterns

### Modular monolith

Problem: you need clear boundaries without distributed-systems tax. Solution: one deployable, internally split into modules with public interfaces, private internals and module-owned tables (no cross-module joins; communicate through module APIs or in-process events). Enforce with build rules (package visibility, architecture tests) and schema ownership checks. Use when starting or when the domain is not yet understood. When not: independent scaling or release is already required. Failure modes: boundaries erode without tests; one bad module takes the process down; shared database becomes de facto integration.

### Strangler fig migration

Problem: replacing a legacy system in one big bang is a high-risk, one-way door. Solution: put a routing facade in front, move one capability at a time to the new implementation, and retire the old behind the facade. Verify parity with shadow traffic and dual-run comparison. See [Migration Playbook](../06-architecture-governance/migration-playbook.md). Failure modes: the facade becomes a permanent bottleneck, data synchronization between old and new, and an abandoned half-migration.

### Backend for Frontend (BFF) and API gateway

A gateway handles cross-cutting concerns (auth, throttling, routing). A BFF composes responses for a specific client (mobile, web) to avoid chatty clients and over-fetching. Keep business logic out of the gateway. See [API Design](api-design.md).

### Serverless-first with a ceiling

Problem: operating servers is undifferentiated work. Solution: default to managed services and Lambda for event-driven and spiky workloads; move to containers when sustained utilization makes it cheaper or limits bite. Cost crossover: Lambda at 1 million 100 ms 512 MB invocations is about 1 USD in compute; at sustained 100 requests per second with 100 ms duration, container instances are typically cheaper above roughly 30 to 40 percent steady utilization (compute the break-even with current pricing). Cold starts: 100 ms to over 1 s; mitigate with provisioned concurrency, SnapStart, smaller packages, or avoid on the synchronous critical path.

### Choosing service granularity

Heuristics: a service should be owned by one team ("two-pizza", about 5 to 9 people), own a cohesive capability and its data, change for one reason, and be understandable by a new engineer in a few days. Too small ("nano-services") creates chatty networks and transactional pain; too large recreates the monolith. Measure with: percent of changes touching more than one service, number of synchronous calls per user request, deployment frequency per service, and incident blast radius. Boundaries are covered in [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md).

## Decision guide

| Question | If yes | If no |
|----------|--------|-------|
| More than about 3 teams working in the same codebase and blocking each other? | Consider service split along domain lines | Stay modular monolith |
| Do parts have very different scaling, runtime or security needs? | Split those parts out | Keep together |
| Is the domain well understood and stable? | Boundaries can be drawn with confidence | Delay splitting; boundaries drawn early are usually wrong |
| Do you have CI/CD, tracing, on-call and platform capabilities? | Microservices feasible | Invest first or stay coarse |
| Is blast radius of a bug unacceptable for the whole customer base? | Cells and strong isolation | Standard multi-AZ |
| Is workload spiky, event-driven, small? | Serverless | Containers or instances |

## Trade-off table

| Dimension | Monolith | Modular monolith | Microservices | Serverless |
|-----------|----------|------------------|---------------|-----------|
| Dev speed at small scale | High | High | Low | High |
| Team autonomy at large scale | Low | Medium | High | Medium to high |
| Operational overhead | Low | Low | High | Low (but many resources) |
| Failure isolation | Poor | Poor | Good | Good |
| Independent scaling | None | None | Yes | Automatic |
| Testing complexity | Low | Low | High (contracts, integration) | Medium to high |
| Latency (in-process vs network) | Best | Best | Added hops | Cold starts |
| Data consistency | Easy (ACID) | Easy | Hard (sagas, eventual) | Hard |
| Cost shape | Steady | Steady | Higher platform cost | Pay per use |

## Numbers to know

| Item | Value |
|------|-------|
| Team size per service | 5 to 9 engineers (two-pizza), at most 1 service per 3 to 5 engineers early |
| Network hop added by a service call | 1 to 5 ms intra-AZ, plus serialization |
| Availability of N serial services | Product of availabilities: 5 at 99.9 percent = 99.5 percent |
| Lambda limits | 15 min timeout, 10 GB memory, 6 MB sync payload, 1 000 default concurrency per region (quota raisable) |
| Cold start | About 100 ms to 1+ s |
| Sync call depth | At most 3 on the critical path |
| Deploy frequency target | Daily or better per service (DORA elite) |

## Worked example

A new e-commerce returns platform, 12 engineers across 3 squads, unclear domain edges, target launch in 4 months.

1. Style: modular monolith (Returns, Refunds, Inventory-Intake, Notifications modules) deployed on ECS Fargate across 3 AZs with one Aurora cluster; each module owns its schema and exposes an interface. Notifications is split out as a Lambda plus SQS from day one because it is event-driven, spiky and has a different release cadence.
2. Triggers to split further, written in the design: (a) a module needs a different scaling profile (p95 CPU sustained above 70 percent while others idle), (b) two squads blocked each other more than 3 times in a quarter, (c) a module needs a different data store (for example search).
3. Review: critical path is Returns to Refunds (in-process, no network), so the refund path has no distributed transaction. External payment is the only network call, with a timeout and idempotency key.
4. Cost: single Aurora cluster plus 6 Fargate tasks plus Lambda, estimated about 4 000 USD per month versus roughly 3x for a 10-service design with 10 databases.

```diagram
title: Modular monolith (ECS, 3 AZ) with split-out
caption: Modular monolith on ECS across 3 AZ | Split-out
stages: Returns ~ module API, own tables | Refunds ~ module API, own tables | Intake ~ module API, own tables | SQS to Lambda ~ Notifications
band: Aurora with module-owned schemas
```

## Anti-patterns

> **Anti-pattern:** The distributed monolith: services sharing a database or requiring lockstep deploys. You pay the network cost and keep the coupling.

- Microservices on day one for a small team and unknown domain.
- Shared database between services as the integration mechanism.
- Chatty synchronous chains of 5 or more services.
- Splitting by technical layer (UI service, business service, data service) instead of by domain.
- Lambda for steady, high-volume, latency-critical paths without a cost and cold-start analysis.
- A "common library" that couples every service to one release train.
- Kubernetes adopted without platform capacity to run it.
- A big-bang rewrite instead of strangler fig.

## Review questions a Bar Raiser will ask

- Why this style? What alternatives did you reject and why?
- What is the trigger that would make you split, merge, or move to cells?
- Who owns each service or module, and who owns its data?
- How many network hops are on the critical path, and what is the combined availability?
- Can each service be deployed independently today? Show the last month of evidence.
- What platform capabilities (CI/CD, observability, on-call) does this style require, and do we have them?
- What is the migration path if the style turns out wrong?

## Related pages

- [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md)
- [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md)
- [Requirements and Capacity Estimation](requirements-and-estimation.md)
- [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
