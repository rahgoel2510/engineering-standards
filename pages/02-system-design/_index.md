---
title: System Design Fundamentals
labels: system-design, architecture
status: draft
owner: TBD
---

This section is the design foundation for every service we build. It covers how to turn a vague product ask into numbers, how to choose an architecture style, where to cut service boundaries, how to design APIs and data models that survive years of change, and how to reason about consistency and events. Read it before you write a design document, and again before you review one.

> **Tenet:** Design from the customer backwards, and from numbers forwards. A design without estimated load, latency budget and failure behavior is an opinion, not a design.

## In 60 seconds

- **Why it matters:** A design with no load estimate, latency budget or failure plan is only an opinion. Reviewers cannot challenge it, and the gaps surface in production.
- **What you do:**
    1. Turn the ask into numbers: requirements, peak load, latency and availability targets.
    2. Choose the simplest architecture style that meets those numbers, and cut service boundaries.
    3. Define APIs and data models, then decide what consistency you need.
    4. Choose compute, tenancy, network and security with the same numbers in hand.
    5. Name every one-way door, and say what the customer sees when a dependency fails.
- **Start with:** [Requirements and Capacity Estimation](requirements-and-estimation.md), because every design review begins with the numbers.
- **Where it fits:** Use this section when you write the EWP, the plan that answers an EWR, and its design document and ROM estimate; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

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
| [Requirements and Capacity Estimation](requirements-and-estimation.md) | What are we building, how big, how fast, how available? | 4 rules |
| [Architecture Styles](architecture-styles.md) | Monolith, modular monolith, microservices, serverless, or cells? | 4 rules |
| [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md) | Where do we cut, and who owns what data? | 5 rules |
| [API Design](api-design.md) | How do we expose capabilities so they can evolve safely? | 9 rules |
| [Data Storage and Modeling](data-storage-and-modeling.md) | Which store, which access patterns, which keys? | 8 rules |
| [Consistency and Distributed Transactions](consistency-and-transactions.md) | What guarantees do we need, and how do we get them across services? | 5 rules |
| [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md) | When do events beat calls, and what does it cost? | 5 rules |
| [Compute Models, Containers and Serverless](compute-models-containers-and-serverless.md) | VMs, containers, Kubernetes or functions, and at what cost? | 5 rules |
| [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md) | How do many customers share a system safely and fairly? | 6 rules |
| [Networking and Edge Design](networking-and-edge-design.md) | How does a request travel, and what stays private? | 5 rules |
| [Security Architecture and Zero Trust](security-architecture-and-zero-trust.md) | How do identity, secrets and encryption shape the design? | 7 rules |
| [Data Platforms and Analytics Architecture](data-platforms-and-analytics-architecture.md) | How do we move data to analytics without hurting production? | 6 rules |
| [Multi-Cloud Portability and Vendor Risk](multi-cloud-portability-and-vendor-risk.md) | When is multi-cloud worth it, and how do we plan an exit? | 5 rules |
| [Migration and Modernization Patterns](migration-and-modernization-patterns.md) | How do we change a live system in small, reversible steps? | 5 rules |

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
