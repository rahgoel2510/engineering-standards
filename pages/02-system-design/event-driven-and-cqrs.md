---
title: Event-Driven Architecture and CQRS
labels: system-design, events, cqrs, event-sourcing
status: draft
owner: TBD
---

Event-driven architecture (EDA) structures services around facts that happened ("OrderPlaced") rather than commands to do work, so producers do not need to know their consumers. CQRS separates the model that changes data from the model that reads it, and event sourcing stores state as a sequence of events. These patterns buy decoupling, scalability and auditability, and they charge for it in eventual consistency, debugging difficulty and schema discipline. This page covers event types, delivery and ordering, schema evolution, CQRS and event sourcing with when to use each, and the operational standards. It comes up when a design says "publish an event" or when read and write needs diverge.

> **Tenet:** Events are public facts with long lives. Name them in the past tense, version them like APIs, and never use them to hide a synchronous dependency you cannot afford to be wrong about.

## In 60 seconds

- **Why it matters:** A team published a whole internal table row as an event. A column rename then broke six consuming teams, and nobody knew which fields were stable.
- **What you do:**
    1. Name events in the past tense and register them in a catalog.
    2. Publish events in the same step as the state change, using an outbox.
    3. Make every consumer safe against duplicate and out-of-order events.
    4. Change schemas by adding only; dual-publish a new version for 3 months.
    5. Add consumer lag alarms, dead-letter queue alarms and a written replay procedure.
- **Start with:** [Reference: Notification System](../05-reference-architectures/notification-system.md), a worked example of events in practice.
- **Where it fits:** Use it when you write the design document for an EWP, the plan that answers an EWR, and say "publish an event"; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: an order service calls billing, shipping, search, analytics and email synchronously. Each new consumer adds latency and a failure mode; a slow analytics call stalls checkout. Moving to events fixes the coupling, but the team then publishes `OrderUpdated` with the whole internal row. Consumers couple to the internal schema, a column rename breaks six teams, and nobody can tell which fields are stable. Events solve temporal coupling only if the event is a designed contract.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Events are named in the past tense for domain facts (`OrderPlaced`), carry `eventId`, `eventType`, `occurredAt`, `version`, `correlationId` and the aggregate ID, and are registered in a catalog | Schema registry, CI contract check |
| Must | Event schemas evolve additively; breaking changes publish a new event version with a documented dual-publish period of at least 3 months | CI schema compatibility check |
| Must | Events are published atomically with the state change (transactional outbox or CDC); consumers are idempotent and tolerate duplicate and out-of-order delivery | Design review, test with duplicate injection |
| Should | CQRS and event sourcing are adopted only with a written justification of the read/write divergence or audit need, and a rebuild procedure for read models | Architecture review, ADR |
| Must | Every event flow has end-to-end observability: correlation ID in logs and traces, consumer lag and DLQ alarms, and a documented replay procedure | Dashboard, ORR |

## Core concepts

- **Command.** A request to do something; can be rejected (`PlaceOrder`). Directed at one handler.
- **Event.** A statement that something happened; cannot be rejected (`OrderPlaced`). Zero to many subscribers.
- **Query.** A request for data with no side effects.
- **Notification event (thin).** Announces a change with only IDs; consumers call back for details. Small, but creates a runtime dependency and a thundering herd of callbacks.
- **Event-carried state transfer (fat).** Event includes the data consumers need so they need not call back. Decouples, but the schema is a stronger contract and payloads grow (256 KB limits on SQS and EventBridge).
- **Domain event vs integration event.** Domain events are internal to a context; integration events are the stable, published contract. Translate between them deliberately.
- **Event sourcing.** The append-only event log is the source of truth; current state is a fold over events (with snapshots).
- **CQRS.** Command side optimized for validation and writes; query side optimized for reads with denormalized projections (read models) updated from events.
- **Choreography vs orchestration.** See [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md) and [Consistency and Distributed Transactions](consistency-and-transactions.md).

## Patterns

### Publish/subscribe with durable subscriptions

Problem: producer should not know who needs the fact. Solution: publish to a topic or bus; each consumer has its own durable queue (SNS to SQS, EventBridge to SQS) with independent retry, DLQ and scaling. Use when many consumers need the same fact. When not: a single consumer that needs a reply (use a request/response or command queue). Failure modes: a slow consumer is isolated (good), but consumers silently diverge; a poison message needs a DLQ; schema changes break unseen consumers, so keep a consumer registry and contract tests.

### Event-carried state transfer and local projections

Consumers keep a local read-only copy of data they need, updated from events, so they continue to work when the source is down. Include enough data and a `version` so consumers can drop stale updates. Provide a snapshot or backfill API for new consumers and for repair, because event streams are not complete history unless retained (Kinesis up to 365 days, Kafka with tiered storage, EventBridge archive).

### Event schema design

| Rule | Reason |
|------|--------|
| Envelope plus payload (`id`, `type`, `source`, `time`, `specversion`, `data`) | CloudEvents-style consistency across producers |
| IDs not internal row shapes; stable business names | Isolate consumers from internal refactors |
| Additive changes only within a version; unknown fields ignored | Compatibility |
| Never reuse or repurpose a field; deprecate and remove after a window | Avoid silent misinterpretation |
| Include `occurredAt` (domain time) and `publishedAt`; consider `sequence` per aggregate | Ordering and debugging |
| Keep PII minimal; encrypt or reference sensitive fields | Events are copied widely and retained |
| Schema in a registry (EventBridge schema registry, Glue Schema Registry with Avro/Protobuf/JSON Schema) | Validation and codegen |

### Ordering, duplicates and replay

Order per aggregate only (partition key = aggregate ID; SQS FIFO group; Kinesis or Kafka key). Consumers detect stale events by comparing the event `version` with stored state. Duplicates are normal: dedupe by `eventId`. Replay: consumers must be able to reprocess history after a bug fix (idempotent, side effects such as emails suppressed in replay mode). Keep replay tooling and capacity planned; a replay can overload downstream systems, so rate limit it. See [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md).

### CQRS

Problem: the write model (normalized, invariant-heavy) is a poor read model (joins, aggregates, search), and read load is orders of magnitude higher. Solution: commands update the write store; events (via outbox or CDC) update one or more read models (DynamoDB views, OpenSearch, Redis, materialized tables) shaped per query. Use when: read and write shapes or scale diverge sharply, multiple read representations are needed, or read availability must exceed write availability. When not: simple CRUD with balanced load (a single model with a cache is cheaper). Failure modes: read models lag (design the UX: optimistic UI, "processing" states, read-your-writes via the command response), rebuild complexity, and extra moving parts. CQRS does not require event sourcing; most teams should do CQRS-lite (write to Aurora, project to OpenSearch or DynamoDB).

### Event sourcing

Store every state change as an immutable event; rebuild state by replay; snapshots every N events (for example 100) bound replay time. Gains: full audit, temporal queries ("state at 10:03"), easy new projections, debugging by replay. Costs: steep learning curve, event schema versioning forever (upcasting old events), eventual consistency of projections, difficult data deletion (privacy: crypto-shredding by per-subject keys), and ad hoc queries need projections. Use when: the audit trail is the product (ledgers, regulated workflows, trading), or domain is naturally event-shaped. When not: most CRUD services. Implementation options on AWS: DynamoDB as an event store with `PK = aggregateId`, `SK = sequence` and conditional write `attribute_not_exists(SK)` for optimistic concurrency, DynamoDB Streams to publish; Aurora append-only table; EventStoreDB or Kafka for dedicated needs. For money, an immutable ledger of double-entry postings is event sourcing in a form the business already knows; see [Reference: Payments and Ledger](../05-reference-architectures/payments-ledger.md).

The flow below shows a command updating the write side and events updating the read side, which clients query directly.

```flow
title: Commands in, events out, views read
caption: The write side protects invariants and the read side serves queries from its own views. Click a stage for details.
lanes: Write side | Events | Read side
stage: Place the order
  lane: Write side
  icon: inbox
  purpose: The client sends the PlaceOrder command to the order service.
stage: Validate and store
  lane: Write side
  icon: check
  purpose: The order service validates invariants and writes the order and an outbox row in one transaction.
stage: Publish the event
  lane: Events
  icon: flag
  purpose: The event goes to SNS or Kinesis.
stage: Project the views
  lane: Read side
  icon: build
  purpose: Projector A builds a DynamoDB view and projector B builds an OpenSearch view.
stage: Query the views
  lane: Read side
  icon: chart
  purpose: Client queries go straight to the read-side views.
```

The two sides are consistent eventually, so the read side can lag the write side.

### Process managers and workflow events

For long-lived business processes, a process manager listens to events, tracks state, and issues commands (Step Functions, EventBridge Pipes plus workflows). Prefer an orchestrator where the flow has more than 3 or 4 steps or needs compensation.

### Choosing the AWS transport

| Need | Use | Why |
|------|-----|-----|
| One fact to many queues, high volume | SNS to SQS | Simple, durable per consumer |
| Route by content, cross-account, SaaS and AWS service events, schema registry, archive and replay | EventBridge | Rules, targets, replay |
| Ordered replayable stream with many readers | Kinesis Data Streams or MSK | Log semantics |
| Point-to-point point-to-point work | SQS | Buffering |
| Point-to-point integration with filtering and enrichment | EventBridge Pipes | Source to target glue |

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Interaction | Event | Synchronous call | Consumers independent, can be late | Caller needs the answer now |
| Event content | Thin | Fat (state transfer) | Consumers need freshest data, low volume | Consumers need autonomy and availability |
| Data model | CRUD plus cache | CQRS | Balanced load | Divergent read and write needs |
| Persistence | State store | Event sourcing | Typical business entities | Audit and temporal queries are core |
| Coordination | Choreography | Orchestration | Few steps | Complex, compensating flows |
| Delivery | At-least-once plus idempotency | Exactly-once claims | Always | Never rely on claims |

## Numbers to know

| Item | Value |
|------|-------|
| EventBridge / SQS / SNS payload | 256 KB |
| EventBridge default put rate | Thousands per second per region (soft limits) |
| Kinesis shard | 1 MB/s or 1 000 records/s in |
| Event retention | SQS 14 d max; Kinesis up to 365 d; EventBridge archive configurable; Kafka configurable |
| Event propagation latency | Typically tens to hundreds of ms; design for seconds |
| Snapshot interval | Every 50 to 500 events per aggregate |
| Schema deprecation window | At least 3 months dual publish |
| Projection lag SLO | For example p99 under 5 s (set per read model) |

## Worked example

Order read model for a customer-facing "My orders" page and a support search tool.

1. Command side: Order service on Aurora validates and writes `orders` plus `outbox` in one transaction; CDC (DMS or Debezium) or a poller publishes `OrderPlaced`, `OrderShipped`, `OrderCancelled` (envelope, `version`, `orderId`, `customerId`, `lines`) to an SNS topic.
2. Read model A (customer): SQS consumer writes `PK=CUST#id, SK=ORDER#ts` items into DynamoDB, discarding events whose `version` is not newer. Page latency p99 under 30 ms, independent of Aurora.
3. Read model B (support): SQS consumer indexes into OpenSearch for free text. If the mapping changes, rebuild by replaying 12 months from the EventBridge archive in 4 hours at a limited rate.
4. Consistency UX: after `PlaceOrder`, the API response returns the order, and the UI shows it from the response; the list page may lag up to 5 seconds, accepted by product.
5. Operability: `correlationId` flows from API to events to projectors; alarms on consumer age greater than 30 s, DLQ greater than 0, projection drift check nightly comparing Aurora counts to DynamoDB counts.
6. Evolution: adding `giftMessage` to `OrderPlaced` is additive; changing `lines[].price` from float to minor units is breaking and ships as `OrderPlaced.v2` with dual publishing for 3 months.

## Anti-patterns

> **Anti-pattern:** Events as remote procedure calls in disguise: the producer publishes and then waits for a specific consumer's reaction. You have the complexity of events and the coupling of a synchronous call.

- Publishing internal table rows as events (`OrderUpdated` with every column).
- No schema registry or compatibility checks; "just add a field to the JSON".
- Dual write instead of outbox or CDC.
- Assuming order and uniqueness of delivery.
- Event sourcing by default for every service.
- One global event bus topic with all event types and consumers filtering in code.
- Using events when the user needs an immediate answer and nothing on screen explains the delay.
- No replay, no DLQ ownership, no way to see where an event went.
- Storing PII in long-retained events with no deletion strategy.

## Review questions a Bar Raiser will ask

- What are the events, who owns the schema, and how do consumers learn about changes?
- How is the event published atomically with the state change?
- What happens if a consumer receives the same event twice, or out of order, or an hour late?
- Can you rebuild each read model from scratch? How long does it take, and what does it do to downstream systems?
- What does the user see while a projection catches up?
- Why CQRS (or event sourcing) here, instead of a single model with a cache?
- How do you trace one business transaction across all consumers?

## Related pages

- [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md)
- [Consistency and Distributed Transactions](consistency-and-transactions.md)
- [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md)
- [Data Storage and Modeling](data-storage-and-modeling.md)
- [Reference: Notification System](../05-reference-architectures/notification-system.md)
- [Reference: News Feed and Timeline](../05-reference-architectures/feed-timeline.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
