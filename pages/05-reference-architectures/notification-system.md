---
title: Reference: Notification System
labels: reference-architecture, messaging, async
status: draft
owner: TBD
---

A notification system takes an event ("your order shipped", "your train is delayed") and delivers the right message to the right person on the right channel, once, on time, and only if they want it. Channels include push, SMS, email and in-app. The engineering difficulty is not sending a message; it is fan-out at bursty volume, third-party providers that fail and throttle, duplicate suppression, and respecting user preferences and legal opt-outs.

> **Tenet:** Every notification is an at-least-once delivery attempt with an idempotent, deduplicated effect. Users forgive a late message; they do not forgive ten copies or a message after opting out.

## In 60 seconds

- **Design question it answers:** How do we deliver the right message on the right channel, once, even when providers fail and volume spikes?
- **Why it matters:** Users forgive a late message. They do not forgive ten copies, or a message after they opted out.
- **What you do:**
    1. Return 202 only after the request is safely queued, never after delivery.
    2. Use separate queues and workers for urgent and bulk traffic.
    3. Block duplicates at three points: the API, the orchestrator and the worker.
    4. Check user preferences again at send time for messages delayed over 5 minutes.
    5. Fail over between providers with backoff, circuit breakers and a warm standby.
- **Start with:** [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md), for queue sizing, retries and dead-letter rules.
- **Where it fits:** Use it as a benchmark while writing the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Problem and customer

Press release: Today we launched the Notification Service, a single way for any product team to tell a customer something important. Teams send one event with a template and recipient; customers receive it on the channel they chose within seconds, never twice, and never after they opted out. Product teams no longer integrate with email, SMS and push vendors one at a time.

## Requirements

Functional:
- Send transactional (high priority) and marketing/bulk (low priority) notifications over push, SMS, email, in-app.
- Templates with localisation and variables; scheduled and delayed sends.
- User preferences per channel and per category, quiet hours, global opt-out; legal suppression lists.
- Delivery status tracking (accepted, sent, delivered, failed, bounced) and a read API.

Non-functional:

| Attribute | Target |
|---|---|
| Transactional latency | p99 < 5 s from API accept to provider hand-off |
| Bulk throughput | 10M messages delivered within 30 min for a campaign |
| Availability of send API | 99.95% |
| Delivery semantics | At-least-once delivery attempts to the provider; duplicates are suppressed per (recipient, event, channel) within 24 h, so the user sees one message with a measured duplicate rate below 0.01% |
| Durability | An accepted request is never lost |
| Priority isolation | A bulk campaign never delays transactional traffic by more than 1 s |

## Capacity estimation

- Volume: 50M users, average 3 notifications per user per day = 150M/day = 150M / 86,400 = about 1,740/s average. Peak (campaign, 10x) = 17,400/s.
- A bulk campaign of 10M in 30 min = 10M / 1,800 s = 5,556/s sustained on top of base load.
- Channel mix assumption: 60% push, 30% email, 5% SMS, 5% in-app. SMS at 5% x 150M = 7.5M/day; at $0.0075 each that is about $56K/day, which is why SMS is the channel where dedupe and preference checks pay for themselves.
- Storage: status record 300 B x 150M/day = 45 GB/day; 90-day hot retention = 4 TB, then archive to S3. TTL deletes in the hot store.
- Queue sizing: at 17,400/s with 1 KB messages = 17 MB/s ingress, fan-out to 3 channels is about 50 MB/s. A standard queue service handles this; use separate queues per channel and priority, not one.
- Provider limits: a typical SMS provider accepts 100-1,000 msg/s per number or account; capacity planning must include provider rate limits, not just ours.

## API design

```text
POST /v1/notifications
  Idempotency-Key: 3f2c...
  { "recipientId": "u_123",
    "category": "order-updates",
    "template": "order_shipped_v3",
    "data": { "orderId": "A991", "eta": "2027-01-04" },
    "priority": "TRANSACTIONAL",           // or BULK
    "channels": ["PUSH","EMAIL"],           // optional; default from preferences
    "dedupeKey": "order:A991:shipped",
    "sendAt": "2027-01-03T09:00:00Z" }      // optional
  -> 202 { "notificationId": "n_8d1..." }

GET  /v1/notifications/{id}                  -> status per channel
PUT  /v1/users/{id}/preferences              -> channels, categories, quiet hours
POST /v1/campaigns                           -> segment + template, scheduled, throttled
```

The API returns 202 after durably enqueueing, never after delivery. The dedupeKey is the caller's statement of "this is the same event"; if absent, Idempotency-Key is used.

## Data model and storage choice

| Store | Data | Why |
|---|---|---|
| DynamoDB: Preferences | PK userId; channel/category flags, quiet hours, tokens, locale | Key lookup at 17K/s, single-digit ms |
| DynamoDB: Notifications | PK recipientId, SK notificationId; per-channel status, TTL 90 days | High write rate, time-ordered per user |
| DynamoDB: Dedupe | PK dedupeKey#channel, TTL 24 h, conditional put | Atomic check-and-set without a lock |
| S3 | Templates, rendered archives, delivery logs | Cheap, versioned |
| SQS (per channel and priority) | In-flight work | Buffering, retry, DLQ |

A relational store suits the campaign and template admin metadata (low volume, relational, edited by humans); the hot path stays on key-value stores.

## High-level architecture

```diagram
stages: Producers | API ~ validate, authN, idempotency | SNS topic ~ notification-requests
cols: SQS orchestrator-high | SQS orchestrator-bulk
title: Orchestrator steps
stages: 1. Load preferences + suppression | 2. Dedupe ~ conditional put | 3. Choose channels, quiet hours ~ to delay queue | 4. Render template | 5. Enqueue per channel
cols: SQS push-q (with DLQ) | SQS email-q (with DLQ) | SQS sms-q (with DLQ)
cols: Push workers | Email workers | SMS workers
band: Workers use per-provider rate limiter + circuit breaker, primary then fallback provider
cols: SNS/FCM/APNs | SES | SMS vendor A / vendor B
band: Provider callbacks (webhooks)
stages: Status service | DynamoDB Notifications | EventBridge ~ bounce, complaint
```

The flow below follows one notification from the producer to the provider and back; the diagram above keeps the full component detail.

```flow
title: One notification, end to end
caption: Priority queues and per-channel queues keep one slow provider from blocking the rest. Click a stage for details.
lanes: Producer | Orchestrator | Channel workers | Status
stage: Submit the request
  lane: Producer
  icon: inbox
  purpose: The API validates, authenticates and checks idempotency, then publishes to the notification-requests topic.
stage: Prepare the message
  lane: Orchestrator
  icon: plan
  purpose: Load preferences and suppression, dedupe with a conditional put, choose channels and quiet hours, and render the template.
stage: Queue per channel
  lane: Orchestrator
  icon: tasks
  purpose: Enqueue to separate push, email and SMS queues, each with a dead-letter queue.
stage: Send through a provider
  lane: Channel workers
  icon: launch
  purpose: Workers apply a per-provider rate limiter and circuit breaker, trying the primary provider and then the fallback.
stage: Track the outcome
  lane: Status
  icon: chart
  purpose: Provider callbacks reach the status service, which updates DynamoDB and emits bounce and complaint events.
```

Bulk traffic uses its own orchestrator queue, apart from the high-priority one.

## Deep dives

### 1. Channel fan-out and priority isolation

One request becomes N channel jobs. Fan-out happens in the orchestrator, after preference filtering, so we never enqueue a message the user does not want. Isolation: separate queues and separate worker pools for TRANSACTIONAL and BULK; bulk workers are autoscaled but capped by a throttle so campaigns cannot starve provider quota. Campaign expansion (10M recipients) runs as a batch job that streams recipients into the bulk queue at a controlled rate (for example 6K/s), not as 10M synchronous calls. See [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md) for queue sizing, visibility timeouts and DLQ policy.

### 2. Provider failover, retries and rate limits

Providers fail in three ways: hard errors (4xx, invalid number), soft errors (5xx, timeout) and silent slowness. Policy:

| Condition | Action |
|---|---|
| 4xx invalid recipient/token | No retry; mark failed; remove dead push token |
| 429 or 5xx | Exponential backoff with full jitter: 1 s, 2 s, 4 s, up to 5 attempts; then DLQ |
| Provider error rate > 20% over 1 min | Circuit opens; route to secondary provider for 60 s then half-open probes |
| Provider p99 > 5 s | Treat as failure for transactional; shed bulk |

Each provider has a client-side limiter (see [Reference: Rate Limiter](rate-limiter.md)) set at 80% of contracted throughput. Secondary providers must be warmed (small steady traffic, for example 2%) so failover does not hit cold reputation or cold throttles. SMS numbers and email sending domains have reputation; abrupt traffic moves can get a sender blocked, so failover for email is a controlled, tested runbook, not an automatic flip of 100% of volume. Patterns in [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md).

### 3. Deduplication, preferences and exactly-once feel

Duplicates arise from producer retries, queue redelivery and worker crash after provider accept but before status write. Layers of defence:
1. API: Idempotency-Key stored 24 h; same key returns the original notificationId.
2. Orchestrator: conditional put on `dedupeKey#channel`; if present, skip.
3. Worker: pass the notificationId as the provider's idempotency/message reference where supported (SES message tags, SMS client reference), and record "sent" before ack, accepting a rare duplicate over a lost message for transactional traffic.

True exactly-once delivery to a human is impossible; the design target is at-least-once with duplicate probability below 0.01% (measured). Preferences: evaluated at orchestration time and again at send time for messages delayed more than 5 minutes, because a user who opts out between enqueue and send must win. Legal suppression (unsubscribe, SMS STOP, bounces and complaints) is a hard filter that overrides every other rule. Quiet hours defer non-urgent messages to the next window using a delay queue or EventBridge Scheduler, in the user's time zone.

## Scaling and bottlenecks

| Load | What breaks | Response |
|---|---|---|
| 10x (170K/s peak) | Preference reads hit DynamoDB limits for hot partitions | DAX or Redis cache with 60 s TTL (opt-outs apply within a minute, with a hard-suppression bypass) |
| 10x | Provider rate limits | Multiple provider accounts, sharded by region or category; negotiate quotas ahead of campaigns |
| 100x | Orchestrator single queue becomes hot | Shard queues by recipient hash; Kinesis for ordered high-volume feeds |
| 100x | Status writes and webhooks | Batch writes, coalesce callbacks via Firehose to S3, write latest-state only |

## Failure modes and degradation

- Preference store unavailable: transactional falls back to a cached snapshot and sends security-critical categories; marketing is held (fail closed) because sending against an opt-out is the costlier error.
- Provider outage: failover as above; if all providers for a channel fail, queue depth grows; message age alarms drive a decision to spill transactional to an alternate channel (SMS to email) only where the template allows.
- Poison messages: bad template or data goes to the DLQ after 5 receives; a redrive tool exists and DLQ depth pages.
- Webhook lag: delivery status becomes stale; sending is unaffected.
- Shedding order under overload: drop bulk, delay low-priority transactional, never drop security codes.

## Security and cost

- PII (phone, email, device tokens) is encrypted at rest with KMS, tokens redacted from logs, templates cannot contain secrets; one-time codes are short-lived and never stored in status records.
- Authenticate producers per service; authorise by category (billing team cannot send marketing).
- Compliance: honour consent and regional rules (for example quiet hours and opt-in for SMS); keep an audit record of consent changes. Specific legal obligations: TBD with Legal.
- Cost: SMS dominates; prefer push and email, dedupe aggressively, set per-user daily caps for bulk, and review cost per notification by channel monthly.

## Trade-offs and alternatives rejected

| Alternative | Why rejected |
|---|---|
| Each product team integrates providers directly | Duplicated work, no global dedupe or preference, vendor lock-in per team |
| Synchronous send in the caller's request | Couples caller availability to provider latency |
| One queue for all channels and priorities | Bulk starves transactional; one slow provider blocks the rest |
| Kafka/MSK as the main bus | Capable, but operational cost not justified at 17K/s; SQS plus SNS suffices (revisit at 100x) |
| Exactly-once via distributed transactions | Not achievable with external providers; dedupe plus idempotency is the honest approach |
| Active-active providers at 50/50 | Reputation and cost complexity; active plus warm standby is simpler |

## AWS mapping

| Need | Service | Why |
|---|---|---|
| Fan-out and buffering | SNS and SQS (FIFO only where ordering required) | Managed, DLQ, per-queue scaling |
| Orchestrator and workers | ECS Fargate or Lambda with SQS triggers | Scale on queue depth |
| Email | Amazon SES | Reputation controls, bounce and complaint events |
| Push | SNS mobile push, or AWS End User Messaging push, with FCM/APNs; Amazon Pinpoint is not for new designs: AWS ended support on 30 October 2026 and recommends AWS End User Messaging or Amazon Connect for engagement features (verify against current AWS documentation) | Token handling |
| SMS | Amazon SNS SMS or an external vendor plus secondary | Cost and coverage, with failover |
| Scheduling | EventBridge Scheduler | Delayed and quiet-hours sends |
| State | DynamoDB, S3 | Key lookup, TTL, archive |

## Operational metrics and alarms

| SLI | SLO | Alarm |
|---|---|---|
| API accept success | 99.95% | Burn-rate page |
| Transactional end-to-end p99 (accept to provider ack) | < 5 s | Page at > 15 s for 5 min |
| Oldest message age, transactional queue | < 30 s | Page at 2 min |
| Provider success rate | > 99% per provider | Page below 95%, auto-failover |
| Duplicate rate (sampled) | < 0.01% | Ticket if above 0.1% |
| DLQ depth | 0 | Page above 100 or any security category |
| Opt-out violations | 0 | Page on any |

## Review questions a Bar Raiser will ask

1. How do you guarantee a user who opted out 2 minutes ago does not get the queued message?
2. What happens to a one-time passcode when the primary SMS provider is down? Show the time budget.
3. Where exactly can a duplicate be produced, and what is the measured rate?
4. How does a 10M-recipient campaign avoid delaying password resets?
5. Which provider quotas and sender reputations constrain your failover plan?
6. What is your plan for data deletion requests across the status and archive stores?

## Related pages

- [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
- [Event-Driven Architecture and CQRS](../02-system-design/event-driven-and-cqrs.md)
- [Reference: Rate Limiter](rate-limiter.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
