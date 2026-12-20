---
title: Service Boundaries and Domain Design
labels: system-design, ddd, microservices, boundaries
status: draft
owner: TBD
---

Where you draw a boundary decides how often teams block each other, how many network calls a user request needs, and how hard a data change becomes. Boundaries drawn around technical layers or org charts age badly; boundaries drawn around business capabilities and data ownership age well. This page applies domain-driven design (DDD) to service decomposition: bounded contexts, aggregates, ownership of data, integration styles and the signals that a boundary is wrong. It comes up when splitting a monolith, designing a new service, or when two teams argue about who owns a table.

> **Tenet:** A service boundary is a promise: one team, one purpose, one source of truth for its data. If two services must change together, they are one service with an expensive network in the middle.

## In 60 seconds

- **Why it matters:** One shared Customer service became everyone's bottleneck. Teams filed tickets, schema changes needed five approvals, and one slow report hurt checkout.
- **What you do:**
    1. Map each service to one bounded context (a business area with its own language) and one team.
    2. Give each piece of data exactly one system of record.
    3. Connect contexts through published APIs or events, never direct database access.
    4. Keep each transaction inside one aggregate, a small group of records changed together.
    5. Review boundaries when over 20 percent of changes touch more than one service.
- **Start with:** [API Design](api-design.md), because every boundary needs a contract that can change safely.
- **Where it fits:** Use it when you draw the "Data and interfaces" part of the design document for an EWP; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: "Customer" is modeled once and shared. Billing needs credit status, Support needs contact notes, Marketing needs consent flags, Shipping needs addresses. A single Customer service becomes a bottleneck: every team files tickets against it, schema changes require five approvals, and one slow query in Marketing's report degrades checkout. The core mistake was assuming one meaning of Customer. In reality, each context has its own model, and a boundary per context would give each team autonomy.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each service or module maps to one bounded context with a named owning team and a written purpose statement | Service catalog entry, design review |
| Must | Each datum has exactly one system of record; other contexts hold copies or references by ID, never shared tables | Data ownership table in design, review gate |
| Must | Cross-context integration happens through a published contract (API or event), never by direct database access | IAM and network policy, schema ownership check |
| Should | Transactions stay inside an aggregate; cross-aggregate and cross-service consistency uses events or sagas | Design review |
| Should | Boundaries are reviewed when change coupling exceeds 20 percent of changes touching more than one service | Quarterly architecture review, change-coupling report |

## Core concepts

- **Domain.** The business area (retail, payments, logistics). **Subdomain:** a part of it. Types: core (competitive advantage, invest most), supporting (necessary, custom but not differentiating), generic (buy or use standard: auth, email).
- **Bounded context.** The boundary within which a model and its language (ubiquitous language) are consistent. "Order" means different things in Sales, Fulfillment and Finance.
- **Aggregate.** A cluster of entities and value objects treated as one unit for consistency, with one root; invariants are enforced within it in a single transaction.
- **Entity vs value object.** Entity has identity and lifecycle; value object is defined by its attributes and is immutable.
- **Domain event.** A fact that happened in the domain (`OrderPlaced`), named in the past tense.
- **Context map.** The relationships between contexts: upstream/downstream, partnership, shared kernel, customer/supplier, conformist, anti-corruption layer (ACL), open host service with published language.
- **Event storming.** A workshop technique: place domain events on a timeline, add commands, aggregates and policies, then find boundaries where language and ownership change.

## Finding boundaries

Method: run an event storming session with product, engineering and operations.

1. Capture domain events on a timeline (orange notes): `ReturnRequested`, `RefundIssued`.
2. Add commands that cause them, and actors.
3. Group events around aggregates (things that must be consistent together).
4. Look for language shifts: where the same word means different things, or different teams use different terms. Draw context boundaries there.
5. Mark pivotal events and hot spots (disagreements, unclear ownership).
6. Draw the context map and name relationships; decide the integration style for each.

Signals a boundary is right: the team can change its model without asking others; the contract is small and stable; most user stories touch one context; failures stay within it. Signals it is wrong: changes routinely span services, services share tables or call each other in tight cycles, a transaction needs to span two services, one team owns services but cannot deploy independently, or a "god service" everything depends on exists.

## Data ownership

Rule: the service that is the system of record owns the table or item collection; others cannot read or write it directly. In AWS terms, enforce with separate accounts or at least separate databases, per-service IAM roles, and security groups; do not share an RDS schema between services.

How other contexts get data:

| Mechanism | Use when | Staleness | Failure behavior |
|-----------|----------|-----------|------------------|
| Synchronous API call | Need the latest value on the critical path; low volume | None | Caller depends on availability; add timeout, cache, fallback |
| Local replica fed by events | Frequent reads, tolerate seconds of lag, availability matters | Seconds | Works when owner is down; needs backfill and reconciliation |
| Reference by ID plus lazy fetch | Data rarely needed | None at fetch | Fetch failure degrades one field |
| Data in the event payload (event-carried state transfer) | Consumers need a snapshot at the time | Point-in-time | Event schema evolution burden |
| Analytical copy (lake or warehouse) | Reporting | Minutes to hours | Not for operations |

Copying data is not duplication of ownership: the copy is a read-only, eventually consistent projection, with the source named.

## Integration styles and context map relationships

| Relationship | Meaning | Use when | Watch out |
|--------------|---------|----------|-----------|
| Open host service plus published language | Upstream offers a stable public API | Many consumers | Versioning discipline; see [API Design](api-design.md) |
| Customer/supplier | Upstream commits to downstream needs | Teams cooperate | Needs planning and priority agreements |
| Conformist | Downstream accepts upstream's model | Upstream is a vendor or dominant | Downstream model polluted |
| Anti-corruption layer (ACL) | Translation layer protects own model | Integrating legacy or external systems | Extra code to maintain; worth it |
| Shared kernel | Two teams share a small model | Very tight cooperation, small shared piece | High coupling; avoid beyond tiny cases |
| Partnership | Teams succeed or fail together | Co-developed capabilities | Needs aligned roadmaps |
| Separate ways | No integration | Cost exceeds value | Duplication accepted |

## Patterns

### Aggregates and transaction boundaries

Problem: large transactions across many tables cause contention and cannot span services. Solution: design small aggregates sized to the invariant (an `Order` with its `LineItems`, not all of a customer's orders); reference other aggregates by ID; one aggregate per transaction; coordinate others with domain events. Use when modeling write paths. When not: pure reporting views. Failure modes: giant aggregates (lock contention, large documents), and eventual consistency surprises that the design does not make visible to the user.

### Anti-corruption layer

Problem: an external or legacy model leaks into your domain. Solution: a translator at the boundary maps foreign concepts to your language; internal code never sees foreign types. Use when integrating vendors, mainframes, or the monolith during a strangler migration. Cost: extra mapping code and tests, which is cheaper than model pollution.

### Choreography versus orchestration

| Style | Description | Use when | Avoid when |
|-------|-------------|----------|-----------|
| Choreography | Services react to each other's events | Simple, decoupled flows, few steps | Complex flows needing visibility and compensation |
| Orchestration | A coordinator (Step Functions, workflow engine) drives steps | Multi-step business processes, timeouts, compensation, auditability | Trivial two-step flows |

See [Consistency and Distributed Transactions](consistency-and-transactions.md) for sagas.

### Platform and shared services

Generic subdomains (identity, notifications, payments gateway) become platform services with a published, stable contract, strong SLOs and a product mindset. Avoid shared libraries that embed domain logic; share contracts and schemas instead.

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Boundary basis | Business capability / bounded context | Technical layer | Always for services | Never (layers belong inside a service) |
| Shared data | Per-service ownership | Shared database | Always for production services | Short-lived migration step with exit date |
| Cross-context read | API call | Local event-fed copy | Freshness and low volume | Availability and high volume |
| Process coordination | Orchestration | Choreography | Many steps, compensation, audit | Few steps, loose coupling |
| Granularity | Coarser service | Finer service | Unstable domain, small team | Clear domain, separate scaling and teams |

## Numbers to know

| Item | Value |
|------|-------|
| Owning team size | 5 to 9 engineers per service group |
| Services per team | 1 to 3 |
| Synchronous depth on critical path | 3 or fewer |
| Change-coupling alarm | More than 20 percent of changes touching more than one service |
| Aggregate size | Small enough that p99 transaction under 50 ms and lock contention is low |
| Event payload | Keep under 256 KB (SQS, EventBridge limits); prefer references for large data |

## Worked example

Returns platform contexts after an event storm:

- **Returns (core).** Aggregate `ReturnRequest` (items, reason, status). Emits `ReturnRequested`, `ReturnApproved`, `ReturnReceived`.
- **Refunds (supporting).** Aggregate `Refund`. Subscribes to `ReturnReceived`, calls the payment platform through an ACL, emits `RefundIssued`.
- **Inventory (supporting, existing).** Subscribes to `ReturnReceived` to restock; exposes an API for stock queries.
- **Payments (generic, platform).** Stable API with idempotency keys.
- **Customer (reference).** Returns holds `customerId` and a local projection of `name` and `email` from `CustomerUpdated` events for display, because the Returns page must work when Customer is down.

```diagram
stages: Customer ~ CustomerUpdated | Returns projection
stages: Returns ~ ReturnReceived | Refunds ~ via ACL | Payments
stages: Returns ~ ReturnReceived | Inventory
band: Data ownership: ReturnRequest to Returns, Refund to Refunds, Stock to Inventory
```

Check: no shared tables; each context has an owner (TBD for names); the only synchronous calls on the critical path are Refunds to Payments (timeout 2 s, idempotency key, retried via the queue), which keeps depth at 1. Consistency across Returns and Refunds is eventual and shown to the user as "Refund processing".

## Anti-patterns

> **Anti-pattern:** One canonical model for the whole enterprise. It becomes the lowest common denominator and the slowest thing to change.

- The "Customer service" or "Common data" service every other service depends on synchronously.
- Shared database or shared tables between services.
- Services split by CRUD entity (OrderService, OrderItemService, OrderPriceService).
- Distributed transactions (two-phase commit) across services for ordinary workflows.
- Entity-oriented APIs that leak internal schema, forcing consumers to know it.
- Boundaries chosen to match the current org chart without checking the domain.
- Microservices per class or per table.

## Review questions a Bar Raiser will ask

- Which bounded context does this belong to, and what is the ubiquitous language there?
- For each piece of data: who is the system of record, and how do others get it?
- Which operations need a transaction, and does each fit inside one aggregate?
- What happens to this service when each upstream dependency is down?
- If a change is needed to the core model, how many teams must coordinate?
- What does the context map look like, and where are the anti-corruption layers?

## Related pages

- [Architecture Styles](architecture-styles.md)
- [API Design](api-design.md)
- [Data Storage and Modeling](data-storage-and-modeling.md)
- [Consistency and Distributed Transactions](consistency-and-transactions.md)
- [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
