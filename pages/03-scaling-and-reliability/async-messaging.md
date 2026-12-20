---
title: Asynchronous Messaging and Streaming
labels: scaling, messaging, aws, sqs, kinesis
status: draft
owner: TBD
---

Asynchronous messaging decouples producers from consumers in time, rate and failure. A queue absorbs a burst that a synchronous call would turn into errors; a topic fans one fact out to many reactors; a stream lets many consumers replay an ordered log. It also introduces duplicates, reordering, poison messages and new ways to be wrong. This page covers the AWS services (SQS, SNS, EventBridge, Kinesis, MSK), ordering, idempotency, dead-letter queues, backpressure, the exactly-once myth and the outbox pattern. It comes up whenever work does not need to finish before the caller gets a response.

> **Tenet:** Assume at-least-once delivery and out-of-order arrival. Design every consumer to be idempotent, and every queue to have a dead-letter path and an age alarm.

## In 60 seconds

- **Why it matters:** A message that always fails, with no dead-letter queue (DLQ), can silently stop billing for days. A visibility timeout shorter than the work means customers get charged twice.
- **What you do:**
    1. Give every queue a DLQ and an alarm that fires on any message.
    2. Make every consumer safe to run twice, using an idempotency key.
    3. Set visibility timeout to at least 6 times p99 (slowest 1 percent) processing time.
    4. Publish events through the transactional outbox, never as a separate second write.
    5. Alarm on the age of the oldest message and on consumer errors.
- **Where it fits:** Apply it at EWP design, when you choose queue or stream, and prove it at validate with a duplicate-injection test.
- **Start with:** [Resilience Patterns](resilience-patterns.md): retries and timeouts decide how many duplicates your consumers see.

## Why this matters

Scenario: an order service publishes `OrderPlaced` to SNS, which feeds SQS queues for billing and shipping. A deploy bug makes the billing consumer throw on one malformed message. With no DLQ and `maxReceiveCount` unset, that message is redelivered forever, blocks a FIFO message group, and billing silently stops for that customer for two days. Separately, a visibility timeout shorter than processing time caused every slow message to be processed twice and customers were charged twice. Both are standard failure modes with standard mitigations.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every queue has a DLQ with `maxReceiveCount` between 3 and 10 and an alarm on DLQ depth greater than 0 | Config rule, IaC policy check |
| Must | Every consumer is idempotent, using an idempotency key persisted atomically with the side effect | Design review, duplicate-injection test |
| Must | Visibility timeout is at least 6 times the p99 processing time, or the consumer extends it by heartbeat | Review, load test |
| Must | Events that must match a database change are published through the transactional outbox (or CDC), never as a dual write | Design review |
| Must | Each queue has alarms on `ApproximateAgeOfOldestMessage` and consumer error rate tied to the SLO | Dashboard, alarm in IaC |
| Should | Message schemas are versioned, additive-only, and registered (EventBridge schema registry, Glue, or repo) | Contract tests in CI |
| Should | Producers and consumers use bounded concurrency and honor backpressure; no unbounded in-memory buffering | Load test |

## Core concepts

- **Queue (point-to-point).** Each message processed by one consumer in a competing-consumers group. Messages are removed after processing (SQS).
- **Topic (pub/sub).** One message delivered to all subscribers (SNS, EventBridge). Producers do not know consumers.
- **Stream (log).** Ordered, retained sequence per shard or partition; consumers track their own position and can replay (Kinesis, MSK). Retention is time-based, not consumption-based.
- **Delivery semantics.** At-most-once (may lose), at-least-once (may duplicate; the practical default), exactly-once (see below).
- **Visibility timeout.** SQS hides a received message for N seconds; if not deleted it reappears.
- **DLQ (dead-letter queue).** Where messages go after repeated failure, for inspection and redrive.
- **Backpressure.** Signals from slow consumers that make producers slow down or buffer safely.

## AWS service comparison

| Service | Model | Ordering | Throughput | Retention | Use when | Avoid when |
|---------|-------|----------|-----------|-----------|----------|-----------|
| SQS Standard | Queue | Best effort | Nearly unlimited | Up to 14 days | Work queues, buffering, decoupling | Strict ordering |
| SQS FIFO | Queue | Per message group | 300 msg/s per API action (3 000 with batching); high-throughput mode up to tens of thousands per second | Up to 14 days | Ordered per entity, deduplication | Need massive unordered throughput |
| SNS Standard | Topic push | None | Very high | None (delivery retries only) | Fan-out to SQS, Lambda, HTTP, email | Replay needed |
| SNS FIFO | Topic | Per group | 300 msg/s per topic (up to 3 000 with batching) | None | Ordered fan-out to FIFO queues | High-volume unordered |
| EventBridge | Event bus with rules | None | Soft limits, thousands per second default | Archive and replay optional | Routing by content, SaaS and AWS events, cross-account | Very high volume streaming; strict latency |
| Kinesis Data Streams | Stream | Per shard | 1 MB/s or 1 000 records/s write per shard; 2 MB/s read | 24 h to 365 days | Ordered, replayable, many consumers, real-time analytics | Simple queues; bursty tiny volumes (cost) |
| MSK (Kafka) | Stream | Per partition | Very high, tunable | Configurable, tiered storage | Kafka ecosystem, very high throughput, long retention, exactly-once within Kafka | Small teams without Kafka ops appetite (consider MSK Serverless) |

The cards below give the shape of each AWS messaging service; the table above keeps the numbers and limits.

```compare
title: Choose a messaging service
caption: Match the service to ordering, replay and fan-out needs rather than to habit.
option: SQS Standard or FIFO | A queue; FIFO orders per message group. | Work queues, buffering, decoupling, and per-entity ordering with deduplication on FIFO | Strict ordering on Standard; massive unordered throughput on FIFO
option: SNS | Topic push with no retention beyond delivery retries. | Fan-out to SQS, Lambda, HTTP and email | Anything that needs replay
option: EventBridge | An event bus with rules. | Routing by content, SaaS and AWS events, cross-account | Very high volume streaming and strict latency
option: Kinesis Data Streams | A stream, ordered per shard, kept 24 hours to 365 days. | Ordered, replayable, many consumers and real-time analytics | Simple queues and bursty tiny volumes, for cost
option: MSK (Kafka) | A stream, ordered per partition, with configurable retention. | Kafka ecosystem, very high throughput and long retention | Small teams without Kafka operations appetite
```

The decision rule below turns the cards into a short test.

Decision rule: a single consumer group that needs buffering and retries is SQS. One event for many independent reactions is SNS to SQS fan-out, or EventBridge when routing by content or crossing accounts. Ordered, replayable and multi-consumer history is Kinesis or MSK. See [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md).

## Patterns

### Queue-based load leveling

Problem: bursts overwhelm a backend. Solution: producer writes to SQS; consumers pull at a rate the backend can sustain. Scale consumers on backlog per worker (`ApproximateNumberOfMessages / workers` target), not CPU. Use when work can finish later; not when the caller needs the result (use request-reply with a correlation ID, or stay synchronous). Failure modes: unbounded backlog growth (alarm on age), poison messages, and a large queue masking an under-provisioned consumer fleet. A queue converts overload into latency; set a maximum acceptable age and shed or expire beyond it (message retention and TTL in the payload).

### Fan-out (SNS to SQS)

One SNS topic, one SQS queue per subscriber, with a subscription filter policy per queue. Each consumer gets independent retry, DLQ and scaling; one slow consumer does not affect others. Do not subscribe consumers' Lambda or HTTP endpoints directly if you need buffering.

### Ordering

Total order across a system does not scale. Order only per entity: SQS FIFO `MessageGroupId = orderId`, Kinesis partition key `orderId`, Kafka key `orderId`. One group is processed by one consumer at a time, so a hot group limits throughput and a poison message blocks its group (DLQ is mandatory). Also design for out-of-order tolerance: include a version or sequence number and discard stale updates (`if event.version <= stored.version: ignore`). Most "ordering needs" are really "last write wins with a version" needs.

### Idempotency

Duplicates occur from producer retries, visibility timeout expiry, consumer crash before delete, and redrive. Make handling idempotent:

1. Natural idempotency: set operations (`status = SHIPPED`) rather than increments.
2. Idempotency key: producer-supplied unique ID (`eventId`) stored in a dedup table with a conditional write in the same transaction as the side effect (`PutItem` with `attribute_not_exists`, TTL 7 days or more than the longest redelivery window).
3. Conditional updates with version.
4. External effects (emails, charges): pass the idempotency key to the provider (Stripe-style `Idempotency-Key`), or record intent first, then act.

```python
def handle(event):
    try:
        with db.transaction():
            db.put_if_absent("processed", event.id, ttl_days=14)  # conditional write
            apply_business_change(event)
    except AlreadyProcessed:
        return  # duplicate, safe to ack
```

### Dead-letter queues and redrive

`maxReceiveCount` 3 to 5 for transient-prone workloads (up to 10 when dependencies are flaky). Retention on the DLQ longer than the source (14 days). Alarm on any DLQ message. Runbook: inspect, fix the bug or data, then redrive (SQS DLQ redrive to source) with a rate limit. Keep poison messages from blocking: for Lambda event source mappings use `ReportBatchItemFailures` so one bad record fails alone, and for Kinesis use `BisectBatchOnFunctionError`, `MaximumRetryAttempts`, and an on-failure destination, since a poison record otherwise blocks the shard until retention expires.

### Backpressure

- Pull-based consumers (SQS, Kinesis, Kafka) apply backpressure naturally: they take only what they can process. Bound consumer concurrency to the downstream's capacity (Lambda reserved concurrency or SQS `MaximumConcurrency`).
- Push-based paths (SNS to HTTP, EventBridge to API destinations) need rate limits and retry policies; buffer through SQS.
- Producer side: when the queue age exceeds a threshold, slow or reject new work at the edge (429) rather than growing without bound.
- Streams: consumer lag (`IteratorAgeMilliseconds`, Kafka consumer group lag) is the key metric; alarm when lag exceeds the freshness SLO.

### The exactly-once myth

Over an unreliable network, exactly-once delivery is not achievable end to end; what exists is at-least-once delivery plus idempotent processing, which gives exactly-once effects. SQS FIFO dedup works inside a 5-minute window only for messages with the same dedup ID. Kafka's exactly-once semantics holds inside Kafka (idempotent producer plus transactions across topics and offsets), not across your database or an email provider. Always ask: what is the effect, where is the dedup record, and is it atomic with the effect?

### Transactional outbox

Problem: a service must update its database and publish an event; doing both separately (dual write) can leave them inconsistent if either fails. Solution: in the same local transaction, write the business row and an `outbox` row. A relay publishes outbox rows to the broker and marks them sent (polling publisher, or CDC from the log: DynamoDB Streams, Debezium, Aurora). Delivery is at-least-once, so consumers deduplicate on `eventId`. Ordering per aggregate is preserved if the relay processes by aggregate key. Failure modes: relay lag (alarm on oldest unsent row), outbox table growth (delete after publish or TTL), and publishing order across aggregates not being guaranteed.

```diagram
caption: Service (one local transaction) | Relay / CDC | Broker | Consumers
stages: BEGIN tx ~ UPDATE orders, INSERT outbox, COMMIT | Read outbox, publish, mark sent | SNS or EventBridge or Kinesis | billing, shipping, search (dedupe)
```

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Transport | SQS | Kinesis/MSK | Buffering, simple retries, any scale | Replay, multi-consumer ordered history |
| Fan-out | SNS to SQS | EventBridge | Simple pub/sub, high volume | Content routing, cross-account, SaaS sources |
| Ordering | FIFO / keyed | Standard plus versions | Per-entity order is truly required | Tolerate reorder with versioning |
| Publishing | Outbox / CDC | Dual write | Always for state-plus-event | Never |
| Kafka | MSK | Kinesis | Existing Kafka ecosystem, tiered retention | AWS-native simplicity, serverless-friendly |

## Numbers to know

| Item | Value |
|------|-------|
| SQS max message size | 256 KB (use S3 pointer for larger; extended client) |
| SQS visibility timeout | Default 30 s, max 12 h |
| SQS retention | 1 minute to 14 days, default 4 days |
| SQS long polling | 20 s wait to cut empty receives |
| SQS FIFO dedup window | 5 minutes |
| SNS delivery retries | Policy dependent; use SQS for durability |
| Kinesis shard | 1 MB/s or 1 000 rec/s in, 2 MB/s out |
| Kinesis retention | 24 h default, up to 365 days |
| EventBridge event size | 256 KB |
| Typical consumer batch size | 10 messages (SQS), up to 10 000 per Lambda batch with window |
| Inter-service queue latency | Typically 10s of ms to a few hundred ms |

## Worked example

Order placed flow: 500 orders/s peak, each fans out to billing, shipping, search index and analytics.

1. Order service writes `orders` row and `outbox` row in one DynamoDB transaction (`TransactWriteItems`); DynamoDB Streams drive a relay Lambda that publishes to an SNS topic with `eventId`, `orderId`, `version`.
2. SNS fans out to four SQS queues with filter policies. Each queue has a DLQ (`maxReceiveCount` 5), retention 14 days, long polling 20 s.
3. Billing consumer: p99 processing 2 s, visibility timeout 30 s (above 6x), reserved concurrency 200 (average charge call 100 ms, so 200 workers could offer up to 2 000 calls/s; the payment provider limit of 1 000 rps, TBD per contract, is the real cap), idempotency table keyed by `eventId`, charge call passes `Idempotency-Key = eventId`.
4. Shipping needs per-order order: use a FIFO queue with `MessageGroupId = orderId`; 500 msg/s needs high-throughput FIFO or batching.
5. Alarms: oldest message age above 60 s for billing (SLO 99 percent processed under 30 s), DLQ depth above 0 pages the owning team.
6. Failure drill: kill billing for 10 minutes; backlog 300 000, age grows to 10 min; on recovery the consumers drain at the provider limit of 1 000 msg/s while 500 msg/s of new orders keep arriving, so the backlog shrinks by about 500 msg/s: 300 000 / 500 = about 10 minutes to clear, with no duplicate charges. If the provider limit were only 600 rps, the backlog would shrink by just 100 msg/s and take 50 minutes, which is why the limit belongs in the capacity model.

## Anti-patterns

> **Anti-pattern:** Publish after commit in application code. A crash between the two statements loses the event forever, and nobody notices until reconciliation.

- No DLQ, or a DLQ nobody watches.
- Visibility timeout shorter than processing time (guaranteed duplicates).
- Using a queue as a database or for request-reply at high volume without a correlation design.
- Relying on global ordering or on "exactly-once" settings instead of idempotent consumers.
- One giant topic with every event and consumers that filter in code.
- Unbounded Lambda concurrency draining a queue into a rate-limited dependency.
- Breaking schema changes (renaming fields) without versioning.
- Long-lived poison message blocking a Kinesis shard or FIFO group with infinite retries.

## Review questions a Bar Raiser will ask

- What happens when the consumer is down for an hour? A day? What is the maximum acceptable message age?
- Show the idempotency mechanism and where the dedup record is written relative to the side effect.
- How do you publish an event atomically with a state change?
- What is the ordering requirement, per what key, and what happens to a hot key?
- What is in the DLQ today, who owns it, and what is the redrive runbook?
- What does the consumer do under backpressure, and does retry amplification have a bound?

## Related pages

- [Event-Driven Architecture and CQRS](../02-system-design/event-driven-and-cqrs.md)
- [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md)
- [Resilience Patterns](resilience-patterns.md)
- [Scaling Patterns](scaling-patterns.md)
- [Reference: Notification System](../05-reference-architectures/notification-system.md)
- [Reference: File Upload and Processing Pipeline](../05-reference-architectures/file-upload-pipeline.md)
