---
title: Reference: Payments and Ledger
labels: reference-architecture, payments, consistency
status: draft
owner: TBD
---

A payments system moves money between parties and must be able to prove, at any moment, where every unit of money is and how it got there. Unlike most systems, being wrong is not a degraded experience; it is a financial and regulatory incident. Three ideas carry the design: idempotency so retries never double-charge, an immutable double-entry ledger so balances are derived and auditable, and reconciliation against external reality so we find the discrepancies that inevitably exist. This page designs the internal payment service and ledger that sits in front of external payment processors; it does not design card-network connectivity.

> **Tenet:** Money is never updated, only appended. Every effect is idempotent, every balance is derivable from immutable entries, and every external claim is reconciled.

## In 60 seconds

- **Design question it answers:** How do we move money so a retry never double-charges and every cent can be explained?
- **Why it matters:** Wrong money is a financial and regulatory incident, not a slow page. A customer who taps Pay twice must be charged once.
- **What you do:**
    1. Require an idempotency key on every payment, stored with the effect in one transaction.
    2. Record money as balanced entries that are only appended, never edited.
    3. Store amounts as whole minor units, such as cents, never decimals.
    4. Call the payment processor outside the database transaction, from an outbox.
    5. Reconcile daily against processor and bank files; fix breaks with adjusting entries.
- **Start with:** [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md), for the idempotency and outbox ideas used here.
- **Where it fits:** Use it as a benchmark while writing the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Problem and customer

Press release: Today we launched Payments Platform, one reliable way for any product to charge customers, refund them and pay out partners. A customer who taps Pay twice, loses signal mid-payment or retries from another device is charged exactly once. Finance can explain every cent in any account from an immutable record, and discrepancies with banks and processors are found within a day, not at quarter end.

## Requirements

Functional:
- Create a payment (authorise, capture), refund (full and partial), void; payouts to partners.
- Internal wallets and settlement accounts; transfer between accounts.
- Query payment status and account balances; statements and audit export.
- Webhook events for state changes.

Non-functional:

| Attribute | Target |
|---|---|
| Payment API availability | 99.99% |
| Payment API latency | p99 < 800 ms including processor call; p99 < 150 ms for ledger write |
| Durability | Zero acknowledged entry lost (synchronous multi-AZ commit, PITR, cross-region backup) |
| Correctness | Ledger always balances: sum of debits equals sum of credits, checked continuously |
| Idempotency | Same key returns same result for 24 h minimum (7 days recommended) |
| Auditability | Entries immutable, retained at least 7 years (period per Finance/Legal: TBD) |
| Reconciliation | Daily match rate > 99.9%; all breaks triaged within 1 business day |

## Capacity estimation

- Volume: 10M payments/day = 10M / 86,400 = about 116/s average; peak 10x (sales event) = 1,160/s.
- Ledger entries: each payment produces 2-4 entries (customer receivable, merchant payable, fee, tax) say 4. 40M entries/day = 463/s average, 4,600/s peak.
- Entry size: 250 B with metadata. 40M x 250 B = 10 GB/day = 3.65 TB/year; 7-year retention = about 26 TB. Online store holds 13 months; older data is archived to S3 with Object Lock.
- Balance queries: 5x write rate for reads, 5,800/s peak. Balances read from a materialised balance row, not by summing entries.
- Hot accounts: a platform fee account receives an entry on every payment: 1,160/s onto one row. A single-row serialised update caps around 100-300/s, so hot accounts need sharded sub-accounts (see deep dive).
- Idempotency store: 10M keys/day x 500 B = 5 GB/day, TTL 7 days = 35 GB. Small.

The numbers are modest: this is a correctness problem, not a scale problem. Choose the boring, transactional technology.

## API design

```text
POST /v1/payments
  Idempotency-Key: 5d0e-...          (required, client-generated UUID per user intent)
  { "amount": 4999, "currency": "USD", "sourceId": "pm_88", "merchantId": "m_12", "reference": "order-A991" }
  -> 201 { "paymentId": "pay_...", "status": "AUTHORIZED" }
  -> 202 { "paymentId": "pay_...", "status": "PENDING" }       (processor slow; poll or webhook)
  -> 409 if Idempotency-Key reused with a different payload
  -> 422 on validation or insufficient funds

POST /v1/payments/{id}/capture | /refund { "amount": 1000 } | /void
GET  /v1/payments/{id}
GET  /v1/accounts/{id}/balance
GET  /v1/accounts/{id}/entries?from=...&cursor=...
```

Rules: amounts are integers in minor units (4999 = 49.99), never floats; currency is explicit on every amount; state transitions are a closed state machine (CREATED, AUTHORIZED, CAPTURED, PARTIALLY_REFUNDED, REFUNDED, VOIDED, FAILED) and illegal transitions return 409.

## Data model and storage choice

| Entity | Notes |
|---|---|
| Account | id, type (asset, liability, revenue, expense), currency, status |
| Transaction (journal) | id, idempotencyKey, createdAt, description, externalRef; immutable |
| Entry | id, transactionId, accountId, direction (DEBIT/CREDIT), amount, currency; immutable; append only |
| Balance | accountId, current balance, version; derived, rebuildable from entries |
| Payment | state machine record and processor references |
| Idempotency record | key, request hash, response, status (IN_PROGRESS/DONE), expiry |

Invariants enforced in the database: a transaction's entries sum to zero (debits equal credits, per currency); entries cannot be updated or deleted (no UPDATE/DELETE grants; corrections are new compensating transactions).

Why a relational ACID store (Aurora PostgreSQL, Multi-AZ): the ledger needs multi-row atomic transactions across entries and balances, constraints, and serialisable or row-lock semantics; throughput is under 5,000 writes/s, well inside one primary with partitioning by month. DynamoDB transactions could work (25-100 items per transaction) but make constraints, ad hoc audit queries and finance reporting harder. Use DynamoDB for the idempotency store only if its latency is needed; otherwise keep idempotency in the same database so key and effect commit atomically. See [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md).

## High-level architecture

```diagram
stages: Client | API Gateway/ALB | Payment API service ~ 1. idempotency check + lock; 2. validate, state machine
band: Aurora PostgreSQL (Multi-AZ): payments | ledger transactions + entries | balances | idempotency | outbox (same DB transaction)
stages: Outbox relay | SQS/Kinesis payment-events
cols: Processor adapter: calls PSP, retries, idempotent to PSP | Webhook sender: to merchants | Reconciliation service: PSP/bank files vs ledger, daily | Data lake (S3): immutable export, Object Lock
```

The flow below follows one payment from the client to the processor, the ledger and reconciliation; the diagram above keeps the full component detail.

```flow
title: One payment, end to end
caption: The processor call happens outside the database transaction, driven from the outbox. Click a stage for details.
lanes: Client and API | Ledger database | Outbox and adapters
stage: Send the payment
  lane: Client and API
  icon: inbox
  purpose: The payment API checks the idempotency key and takes a lock, then validates and runs the state machine.
stage: Write in one transaction
  lane: Ledger database
  icon: doc
  purpose: Aurora records the payment, ledger transactions and entries, balances, idempotency state and an outbox row in the same database transaction.
stage: Relay the event
  lane: Outbox and adapters
  icon: flag
  purpose: The outbox relay publishes the payment event to SQS or Kinesis.
stage: Call the processor
  lane: Outbox and adapters
  icon: cloud
  purpose: The processor adapter calls the payment provider with retries and idempotent requests.
stage: Notify and reconcile
  lane: Outbox and adapters
  icon: check
  purpose: Send webhooks to merchants, reconcile provider and bank files against the ledger daily, and export immutably to S3 with Object Lock.
```

No database transaction is held open across a network call.

The processor call is made by an adapter driven from the outbox, not inside the database transaction, so we never hold a database transaction open across a network call.

## Deep dives

### 1. Idempotency keys and exactly-once effects

True exactly-once delivery does not exist across networks; we build at-least-once delivery plus idempotent effects, which gives exactly-once outcomes. Mechanism:

1. Client sends `Idempotency-Key` (one per user intent, reused on every retry of that intent).
2. In one transaction: `INSERT INTO idempotency(key, request_hash, status) VALUES (...) ON CONFLICT DO NOTHING`. If inserted, we own it and proceed. If it already exists: same hash and DONE returns the stored response; same hash and IN_PROGRESS returns 409 retry-later or waits briefly; different hash returns 409 (key misuse).
3. Perform the ledger write and store the response in the same transaction that marks the key DONE.
4. The processor call carries our paymentId as the processor's own idempotency key, so a retry after a timeout cannot double-charge at the processor.

Crash windows: crash before commit rolls everything back, so a retry redoes cleanly; crash after commit but before response means the retry gets the stored response. The dangerous gap is "processor charged, we crashed before recording"; it is closed by recording intent (PENDING payment with processor idempotency key) first and by reconciliation. Same discipline applies to webhooks inbound from processors: dedupe on event ID. See [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md) for sagas and outbox.

### 2. Double-entry ledger

Each transaction posts balanced entries. A 49.99 card payment with a 1.75 fee:

| Account | Debit | Credit |
|---|---|---|
| Processor clearing (asset) | 4999 | |
| Merchant payable (liability) | | 4824 |
| Platform fee revenue | | 175 |
| Total | 4999 | 4999 |

A refund is a new transaction reversing relevant entries; nothing is edited. Balances are maintained transactionally (`UPDATE balance SET amount = amount + :delta, version = version + 1`) in the same transaction as the entries, and a nightly job verifies balance equals sum of entries per account. Hot-account contention: shard the fee account into N sub-accounts (for example 32), choose by hash of paymentId, and sum on read; this raises capacity to about 32 x 150 = 4,800/s. Concurrency control: lock accounts in a fixed order (by account ID) to prevent deadlocks, or use optimistic version checks with bounded retry. Prevent overdrafts with a `CHECK (balance >= 0)` on customer wallets where applicable.

### 3. Reconciliation

Reality is held by processors and banks; our ledger is our claim. Reconciliation compares them every day:
- Ingest processor settlement files and bank statements (S3 drop), normalise to a common record.
- Three-way match: our payment, the processor's transaction, the bank's settlement, keyed by processor reference, amount and currency.
- Classify breaks: missing at processor, missing in ledger, amount mismatch, duplicate, timing difference (settles next day).
- Auto-resolve known patterns (timing); route others to a queue for humans, each with an owner and an SLA of one business day. Never fix a break by editing history; post an adjusting transaction with a reason and approver.
- Track the match rate and age of oldest unresolved break as headline metrics. Unreconciled money is an incident class.

## Scaling and bottlenecks

| Load | What breaks | Response |
|---|---|---|
| 10x (11,600 payments/s) | Single Aurora writer, hot accounts | Shard accounts; larger writer; read replicas for balance reads; partition entries by month |
| 10x | Processor throughput and latency | Multiple processors with routing, async capture, circuit breakers |
| 100x | Single database write ceiling | Shard ledger by account group (tenant/merchant) with cross-shard transfers via two-phase style sagas and a transfer account; consider purpose-built ledger databases only after weighing operational risk |
| 100x | Reconciliation job duration | Partition by day and processor; run incrementally |

## Failure modes and degradation

- Processor timeout: the payment stays PENDING; never assume failure. A status-check job queries the processor by our reference and resolves to CAPTURED or FAILED. Customers see "processing", not an error that invites a retry-as-new-payment.
- Database failover (typically 30-60 s on Aurora): API returns 503 with Retry-After; idempotency makes client retries safe. No writes are accepted without a durable commit.
- Duplicate webhook or message: deduplicated by event ID; effects idempotent.
- Partial failure between ledger and processor: outbox plus reconciliation guarantees detection; compensating transaction restores books.
- Degrade by disabling non-critical features (statements, exports) first, then new authorisations to specific processors, never by weakening ledger invariants.
- Ledger invariant violation detected: halt posting for the affected account group (circuit breaker) and page; wrong money should stop, not continue.

## Security and cost

- Data protection: do not store card numbers; use processor tokenisation so the platform stays out of the heaviest compliance scope (card-data compliance scope to be confirmed with Security: TBD). Encrypt at rest (KMS) and in transit; mask data in logs.
- Least privilege: the application role can INSERT entries but cannot UPDATE or DELETE them; separate roles for reconciliation and reporting; break-glass access is audited.
- Segregation of duties: manual adjustments need maker-checker approval.
- Fraud and abuse: velocity limits per card and account (see [Reference: Rate Limiter](rate-limiter.md)).
- Cost: database and engineering time dominate, not infrastructure. Spend on Multi-AZ, backups, PITR and cross-region replica; they are cheap relative to a lost entry. Control cost with partitioned archive to S3 after 13 months.

## Trade-offs and alternatives rejected

| Alternative | Why rejected |
|---|---|
| Mutable balance column as the source of truth | Cannot audit or reconstruct; any bug silently destroys information |
| Floating point amounts | Rounding errors; integers in minor units are mandatory |
| Distributed transaction (2PC) with the processor | Processors do not participate; use idempotency, outbox, reconciliation |
| Event sourcing everything | Valuable for the ledger, but full event sourcing of every service adds cost; scope it to entries |
| DynamoDB as ledger | Possible, but constraints, joins and audit reporting become application code |
| Exactly-once via a message broker feature | Only covers the broker hop, not the processor or database effect |
| Synchronous capture inside the user request for slow processors | Couples availability to processor; async with PENDING state is safer |

## AWS mapping

| Need | Service | Why |
|---|---|---|
| Ledger and payments DB | Aurora PostgreSQL Multi-AZ, PITR, cross-region replica | ACID, constraints, 6-way durable storage |
| Idempotency and outbox | Same Aurora transaction | Atomicity with the effect |
| Eventing | SQS/SNS or Kinesis with DLQ | Decouple adapters and webhooks |
| Secrets and keys | Secrets Manager, KMS with key policies | Processor credentials, encryption |
| Audit archive | S3 with Object Lock (compliance mode), Glue and Athena | Immutable, queryable |
| Reconciliation | AWS Batch or Step Functions with S3 | Orchestrated, retryable daily jobs |
| Audit of access | CloudTrail, database audit logs | Evidence |

## Operational metrics and alarms

| SLI | SLO | Alarm |
|---|---|---|
| Payment API success (excluding client errors) | 99.99% | Burn-rate page |
| Ledger write p99 | < 150 ms | Page above 400 ms |
| Ledger imbalance count | 0 | Page on any |
| Payments in PENDING older than 15 min | 0 | Page above 10 |
| Reconciliation match rate | > 99.9% | Ticket below 99.5%, page below 98% |
| Oldest unresolved break | < 1 business day | Escalate at 2 days |
| Idempotency conflict (409 misuse) rate | Baseline | Alert on spike (client bug) |

## Review questions a Bar Raiser will ask

1. Walk the crash after the processor charged the card but before we committed. What does the customer see and how does the books-to-bank state converge?
2. How do you prove the ledger balances, and what stops a bad deploy from violating it?
3. What happens to the fee account at 10x? Show the contention arithmetic.
4. How long may an Idempotency-Key live, and what if a client reuses a key with a different amount?
5. Who can post a manual adjustment, and how is it reviewed and audited?
6. What is your RPO and RTO for the ledger, and when did you last restore it?
7. Which parts are one-way doors (schema of entries, currency model) and how was that reviewed? See [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Related pages

- [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md)
- [Event-Driven Architecture and CQRS](../02-system-design/event-driven-and-cqrs.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
