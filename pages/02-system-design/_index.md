---
title: System Design Fundamentals
labels: system-design, architecture
status: draft
owner: TBD
---

This section is the design foundation for every service we build. It covers how to turn a vague product ask into numbers, how to choose an architecture style, where to cut service boundaries, how to design APIs and data models that survive years of change, and how to reason about consistency and events. Read it before you write a design document, and again before you review one.

> **Tenet:** Design from the customer backwards, and from numbers forwards. A design without estimated load, latency budget and failure behavior is an opinion, not a design.

## How to use this section

- Start with [Requirements and Capacity Estimation](requirements-and-estimation.md). Every design review begins with functional requirements, non-functional targets and a back-of-envelope estimate.
- Choose the shape of the system with [Architecture Styles](architecture-styles.md) and cut it with [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md).
- Define the contracts with [API Design](api-design.md).
- Choose and model your data with [Data Storage and Modeling](data-storage-and-modeling.md), then decide what guarantees you need with [Consistency and Distributed Transactions](consistency-and-transactions.md).
- When services react to facts rather than calls, use [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md).
- Choose where code runs with [Compute Models, Containers and Serverless](compute-models-containers-and-serverless.md), and decide how customers share it with [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md).
- Design the path to your system with [Networking and Edge Design](networking-and-edge-design.md) and protect it with [Security Architecture and Zero Trust](security-architecture-and-zero-trust.md).
- Build analytics on [Data Platforms and Analytics Architecture](data-platforms-and-analytics-architecture.md) rather than on production databases.
- Decide how much provider dependence to accept with [Multi-Cloud Portability and Vendor Risk](multi-cloud-portability-and-vendor-risk.md), and change live systems safely with [Migration and Modernization Patterns](migration-and-modernization-patterns.md).

## Pages in this section

| Page | Question it answers | Sets standards |
|------|---------------------|----------------|
| [Requirements and Capacity Estimation](requirements-and-estimation.md) | What are we building, how big, how fast, how available? | STD-DES-001 to 004 |
| [Architecture Styles](architecture-styles.md) | Monolith, modular monolith, microservices, serverless, or cells? | STD-DES-010 to 013 |
| [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md) | Where do we cut, and who owns what data? | STD-DES-020 to 024 |
| [API Design](api-design.md) | How do we expose capabilities so they can evolve safely? | STD-API-001 to 009 |
| [Data Storage and Modeling](data-storage-and-modeling.md) | Which store, which access patterns, which keys? | STD-DATA-001 to 008 |
| [Consistency and Distributed Transactions](consistency-and-transactions.md) | What guarantees do we need, and how do we get them across services? | STD-DATA-020 to 024 |
| [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md) | When do events beat calls, and what does it cost? | STD-DES-030 to 034 |
| [Compute Models, Containers and Serverless](compute-models-containers-and-serverless.md) | VMs, containers, Kubernetes or functions, and at what cost? | STD-DES-040 to 044 |
| [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md) | How do many customers share a system safely and fairly? | STD-DES-050 to 055 |
| [Networking and Edge Design](networking-and-edge-design.md) | How does a request travel, and what stays private? | STD-DES-060 to 064 |
| [Security Architecture and Zero Trust](security-architecture-and-zero-trust.md) | How do identity, secrets and encryption shape the design? | STD-DES-070 to 076 |
| [Data Platforms and Analytics Architecture](data-platforms-and-analytics-architecture.md) | How do we move data to analytics without hurting production? | STD-DES-080 to 085 |
| [Multi-Cloud Portability and Vendor Risk](multi-cloud-portability-and-vendor-risk.md) | When is multi-cloud worth it, and how do we plan an exit? | STD-DES-090 to 094 |
| [Migration and Modernization Patterns](migration-and-modernization-patterns.md) | How do we change a live system in small, reversible steps? | STD-DES-100 to 104 |

## Principles that run through every page

1. **Two-way doors move fast, one-way doors get a written narrative.** Data model keys, public API shapes and region choices are one-way doors; see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).
2. **Mechanism over intention.** A standard that depends on people remembering is not a standard. Each rule names how it is verified.
3. **Simple first, with an exit.** Pick the simplest architecture that meets the numbers and write down the trigger that makes you leave it.
4. **Failure is a feature requirement.** Every dependency fails; the design states what the customer sees when it does. See [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md).

## Where this connects

- Scaling and failure behavior live in [Scaling and Reliability](../03-scaling-and-reliability/_index.md).
- Worked end-to-end designs live in [Reference Architectures](../05-reference-architectures/_index.md).
- The review process that applies these standards is in [Design Review Process](../06-architecture-governance/design-review-process.md).
- Service selection on AWS is in [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md).
