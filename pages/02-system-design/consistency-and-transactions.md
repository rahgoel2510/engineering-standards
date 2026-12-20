---
title: Consistency and Distributed Transactions
labels: data, consistency, distributed-systems, sagas
status: draft
owner: TBD
---

Consistency describes what a reader sees after a write; transactions describe what a group of writes guarantees together. In a single database both are cheap and well understood. Across services, regions and caches they become design decisions with real cost. This page covers CAP and PACELC, consistency models, isolation levels, optimistic and pessimistic concurrency, quorum arithmetic, sagas, two-phase commit, idempotency and conflict resolution. It comes up whenever a design spans more than one datastore or says "eventually consistent".

> **Tenet:** Use the weakest consistency that keeps the customer experience correct, and make the guarantee explicit. Keep transactions inside one aggregate or one database, and coordinate across services with sagas and compensation.

## In 60 seconds

- **Why it matters:** A checkout charged a card, then timed out creating the order. The retry made a duplicate order. Customers saw charges with no order.
- **What you do:**
    1. State the consistency each operation needs and what users see when data is stale.
    2. Never use two-phase commit across services; use sagas with compensating actions.
    3. Make every retryable write idempotent with a key or conditional write.
    4. Guard concurrent updates with a version number or conditional write.
    5. Read from the primary when a decision moves money, stock or access.
- **Start with:** [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md), for how services share facts without shared transactions.
- **Where it fits:** Use it when you write the design document for an EWP, the plan that answers an EWR, and the design spans more than one datastore; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a checkout deducts inventory in one service, charges a card in another, and creates an order in a third, with no coordination beyond sequential calls. The card is charged, the order service times out, and the retry creates a duplicate order; separately, inventory is decremented when the charge later fails. Customers see charges with no order and phantom stock-outs. A saga with compensations and idempotency keys makes each failure path explicit and recoverable.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each design states the consistency requirement per operation (strong, read-your-writes, eventual) and the user-visible effect of staleness | Design review gate |
| Must | No distributed transaction (2PC/XA) across service-owned datastores; cross-service workflows use sagas or workflow orchestration with compensating actions | Design review |
| Must | Every write that can be retried is idempotent, using a key or a conditional write | Contract and integration tests |
| Must | Concurrent updates use optimistic concurrency (version or ETag) or conditional writes; lost updates are impossible by construction | Code review, test |
| Should | Replica reads for decisions affecting money, inventory or access go to the primary or use strong-consistency options, with the choice documented | Design review |

## Core concepts

- **CAP theorem.** In the presence of a network partition (P), a system must choose between consistency (C: every read sees the latest write or an error) and availability (A: every request gets a non-error response). Partitions happen, so the real choice is C or A during a partition. It says nothing about normal operation.
- **PACELC.** If Partition then A or C, Else (normal operation) Latency or Consistency. Even without partitions, stronger consistency costs latency (coordination across replicas or regions). DynamoDB defaults to PA/EL; Spanner-style systems choose PC/EC.
- **Linearizability (strong consistency).** Operations appear to occur instantaneously in a single global order consistent with real time. Needed for locks, leader election, unique constraints.
- **Sequential, causal, read-your-writes, monotonic reads, eventual.** Progressively weaker. Causal: if A caused B, everyone sees A before B. Read-your-writes: a client sees its own writes. Monotonic reads: a client never sees older data after newer. Eventual: replicas converge if writes stop.
- **Isolation levels (ACID I).** Read committed, repeatable read, snapshot isolation, serializable. Anomalies: dirty read, non-repeatable read, phantom, lost update, write skew.
- **Quorum.** With N replicas, write to W and read from R; if `R + W > N`, a read intersects the latest write. Example N=3, W=2, R=2 tolerates one failure.
- **Idempotency.** Safe replays; the foundation for at-least-once delivery.

## Consistency models on AWS

| Service | Default | Stronger option | Notes |
|---------|---------|-----------------|-------|
| DynamoDB | Eventually consistent reads | Strongly consistent reads (2x read cost, not on GSIs or Global Tables replicas) | Transactions via `TransactWriteItems`; Global Tables are last-writer-wins, multi-Region eventual |
| S3 | Strong read-after-write for objects and lists | n/a | Concurrent overwrites: last write wins; use versioning and conditional writes (`If-None-Match`) |
| Aurora | Strong on the writer; replica lag typically 10 to 20 ms | Read from the writer; Aurora session consistency for read-your-writes (global write forwarding) | Global Database cross-region lag typically under 1 s |
| RDS read replicas | Asynchronous, lag can be seconds | Read from primary | Do not use replicas for read-after-write flows |
| ElastiCache | Asynchronous replication, may lose recent writes on failover | n/a | Cache, not store of record |
| SQS Standard / FIFO | At-least-once, best-effort order / ordered per group | FIFO dedup (5-minute window) | See [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md) |
| OpenSearch | Near-real-time (refresh about 1 s) | n/a | Derived index |

## Patterns

### Optimistic and pessimistic concurrency

Optimistic: read a version, write with a condition that the version is unchanged; retry on conflict. Best when conflicts are rare. In DynamoDB: `ConditionExpression: version = :v` and increment. In SQL: `UPDATE ... WHERE id = ? AND version = ?` checking row count. In HTTP: `ETag` with `If-Match`. Pessimistic: lock rows (`SELECT ... FOR UPDATE`) or a distributed lock; best when conflicts are frequent and retries expensive, but locks reduce throughput and risk deadlock; keep them short and always set timeouts. Distributed locks with leases (DynamoDB conditional writes with TTL, Redis `SET NX PX`) must tolerate clock pauses: use fencing tokens (monotonic counter checked by the resource) because a paused client can resume after its lease expired.

### Atomic counters and unique constraints

Use database atomics (`UPDATE inventory SET qty = qty - 1 WHERE sku = ? AND qty > 0`, DynamoDB `ADD` with a condition) instead of read-modify-write in application code. Uniqueness (usernames, order numbers) needs a linearizable check: a unique index or conditional put (`attribute_not_exists`), not a query followed by an insert (a race).

### Sagas

Problem: a business transaction spans services, and a distributed ACID transaction is not available or desirable. Solution: break it into local transactions T1..Tn, each with a compensating action C1..Cn-1 that semantically undoes it. If Tk fails, run Ck-1 down to C1. Compensation is business-level (refund, release reservation), not rollback; it must itself be idempotent and retriable.

| Variant | Mechanism | Use when | Avoid when |
|---------|-----------|----------|-----------|
| Orchestrated | A central workflow (AWS Step Functions, Temporal) calls steps and compensations | Many steps, branching, timeouts, need for audit and visibility | Trivial flows |
| Choreographed | Services react to events and emit new events | 2 to 4 steps, loose coupling | Complex flows (hard to see the whole) |

Design rules: persist saga state; every step and compensation idempotent; define timeouts; use semantic locks or pending states (`RESERVED`, `PENDING`) to prevent others acting on in-flight data; make intermediate states visible and safe ("order pending payment"); alarm on sagas stuck beyond a threshold; and add a manual resolution path for compensation failures. Step Functions standard workflows give durable state up to a year and built-in retry and catch.

```diagram
title: Order saga (orchestrated)
stages: 1 ReserveInventory ~ fail: end, nothing to undo | 2 AuthorizePayment ~ fail: C1 ReleaseInventory | 3 CreateShipment ~ fail: C2 VoidAuthorization, C1 | 4 CapturePayment ~ fail: C3 CancelShipment, C2, C1 | 5 ConfirmOrder
band: Each step: idempotency key = orderId + stepName; retries 3 with backoff; timeout per step
```

The cards below compare the ways to keep a business transaction consistent across services.

```compare
title: Choose how to coordinate a multi-service transaction
caption: Prefer a saga across services and keep two-phase commit inside one database engine.
option: Orchestrated saga | A central workflow, such as Step Functions or Temporal, calls steps and compensations. | Many steps, branching, timeouts, and a need for audit and visibility | Trivial flows
option: Choreographed saga | Services react to events and emit new events. | 2 to 4 steps and loose coupling | Complex flows, because the whole is hard to see
option: Two-phase commit | A coordinator asks all participants to prepare, then commits if all agree. | Atomicity inside a single database engine or cluster that implements it natively | Across services; it blocks if the coordinator fails, holds locks and cuts availability
```

The next section explains why two-phase commit is rarely the right answer.

### Two-phase commit and why we avoid it

2PC: a coordinator asks all participants to prepare, then commits if all agree. It gives atomicity but blocks if the coordinator fails after prepare, holds locks across network round trips (latency and contention), reduces availability to the product of participants', and is unsupported by most managed and NoSQL stores. Use it only inside a single database engine or cluster that implements it natively (for example DynamoDB transactions within one region, Aurora distributed within the cluster). Across services, use sagas.

### Transactional outbox and inbox

The outbox makes "update my database and publish an event" atomic; the inbox (a deduplication table keyed by message ID) makes handling the event idempotent. Together they give effectively exactly-once effects over at-least-once delivery. Details in [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md).

### Read-your-writes with replicas and caches

Options: route the writer's reads to the primary for a short window (for example 5 seconds after a write, tracked in a cookie or session), pass a version or LSN token and wait until a replica catches up, write through the cache, or return the written value in the response and update the client state. Document which screens need it; most do not.

### Conflict resolution in multi-writer systems

When two regions accept writes, conflicts occur. Strategies: last-writer-wins by timestamp (simple, can lose data and depends on clock quality; DynamoDB Global Tables), single owner per record (home region routing, avoids conflicts), version vectors, application-level merge, and CRDTs (counters, sets, registers merge without coordination). Choose per data type: carts can merge as a set union; account balances must not use LWW and need a single writer or a ledger of immutable entries.

### Isolation levels in practice

| Level | Prevents | Allows | Typical default |
|-------|----------|--------|-----------------|
| Read committed | Dirty reads | Non-repeatable reads, phantoms, write skew | PostgreSQL, Oracle |
| Repeatable read / snapshot | Dirty and non-repeatable reads (phantoms in some engines) | Write skew | MySQL InnoDB, Aurora MySQL (repeatable read) |
| Serializable | All anomalies | Higher abort rate, retries needed | Opt in (PostgreSQL SSI) |

Write skew example: two on-call doctors each check "at least two on call" and both go off call, leaving none; fixes are serializable isolation, a constraint, or locking the shared row. Choose the lowest level that preserves invariants and test the invariant under concurrency.

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Consistency | Strong | Eventual | Money, inventory, uniqueness, access control | Feeds, counts, search, caches |
| Cross-service atomicity | Saga | 2PC | Always (service-owned data) | Same database engine only |
| Concurrency control | Optimistic | Pessimistic | Rare conflicts | Hot rows, expensive retries |
| Multi-region writes | Single home region | Active-active LWW | Correctness-critical data | Latency-critical, mergeable data |
| Replica reads | Allowed with lag budget | Primary only | Display and analytics | Decisions and read-after-write |

## Numbers to know

| Item | Value |
|------|-------|
| Quorum condition | R + W > N; N=3, W=2, R=2 |
| Majority for failure tolerance | 2f+1 nodes tolerate f failures (3 nodes tolerate 1, 5 tolerate 2) |
| DynamoDB strongly consistent read cost | 2x eventually consistent |
| DynamoDB transaction cost | 2x per item, up to 100 items |
| Aurora replica lag | Typically 10 to 20 ms |
| Aurora Global lag | Typically under 1 s |
| Cross-region RTT | 60 to 150 ms (lower bound for synchronous replication latency) |
| Step Functions Standard max duration | 1 year |
| SQS FIFO dedup window | 5 minutes |
| Saga step timeout | Set per step, commonly 5 to 60 s, total bounded by business SLA |

## Worked example

Place order across Inventory, Payment, Order services, 99.9 percent success, p99 under 3 s for the synchronous part.

1. Boundaries: Order service owns `Order`; Inventory owns stock; Payment (platform) owns authorization. No shared database.
2. Orchestrate with Step Functions Express (synchronous, up to 5 minutes) for the fast path; `orderId` is the idempotency key to each step.
3. Steps: `CreateOrder(PENDING)` (conditional put with `attribute_not_exists(orderId)`), `ReserveInventory` (conditional decrement `qty >= n` with a reservation record and 15-minute TTL), `AuthorizePayment` (idempotency key), `ConfirmOrder` (set `CONFIRMED` conditional on version). Capture happens at shipment (a separate saga).
4. Failures: authorize fails, so release reservation and mark `FAILED`; step times out after 3 retries (backoff 100 ms, jitter), so compensate. Reservation TTL guarantees inventory returns even if the orchestrator crashes mid-flight.
5. Consistency visible to the user: confirmation page reads Order from the primary (read-your-writes); the order list page may lag a second.
6. Invariant tests: concurrency test with 1 000 parallel orders for stock of 100 must result in exactly 100 confirmed, no negative stock, and no duplicate charges when each call is replayed twice.

## Anti-patterns

> **Anti-pattern:** Dual write: updating a database and publishing a message or calling another service as two independent steps, hoping both succeed.

- Read-modify-write in application code without a version or condition (lost updates).
- Checking uniqueness with a query then inserting.
- Reading from replicas for decisions that move money or inventory.
- Distributed 2PC across services, or global locks as a coordination crutch.
- Compensation that is not idempotent, or "rollback" that tries to restore old state instead of applying a business reversal.
- LWW for balances or counters.
- Assuming clocks agree across machines (using timestamps for ordering without a bound or logical clock).
- Calling something "eventually consistent" without a bound or a user-visible plan.

## Review questions a Bar Raiser will ask

- For each operation, what consistency is required and what does the user see if data is stale?
- Where is the transaction boundary? Which invariants cross it, and how are they enforced?
- Walk the failure of each step in the saga. What compensates it, and is the compensation idempotent?
- What prevents lost updates and duplicate processing?
- What happens on a network partition or a regional failover? Which side keeps accepting writes?
- How are conflicts resolved if two writers update the same item?
- How do you test these invariants under concurrency and failure injection?

## Related pages

- [Data Storage and Modeling](data-storage-and-modeling.md)
- [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md)
- [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md)
- [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [Reference: Payments and Ledger](../05-reference-architectures/payments-ledger.md)
