---
title: Scaling and Reliability
labels: scaling, reliability, aws
status: draft
owner: TBD
---

This section is how we make systems that stay up under load and under failure. It pairs the mechanics of scaling (load balancing, autoscaling, caching, messaging) with the discipline of reliability (timeouts, retries, availability math, disaster recovery, capacity and load testing). Most production incidents are a failure of one of these, usually the interaction between two of them: a retry storm hitting a cold cache behind an under-provisioned fleet.

> **Tenet:** Build for the failure you expect, not the load you hope for. Every scaling mechanism must have a tested overload behavior, and every reliability mechanism must have a number attached.

## In 60 seconds

- **Why it matters:** Most outages come from two of these failing together. A retry storm hitting a cold cache behind a small fleet can take a whole service down.
- **What you do:**
    1. Read Load Balancing, then Scaling Patterns, to see how traffic and capacity work.
    2. Read Caching and Asynchronous Messaging to learn how load gets absorbed.
    3. Read Resilience Patterns for timeouts, retries and overload behavior.
    4. Finish with availability, capacity and load testing to prove it all works.
- **Where it fits:** This section is for every engineer who designs or runs a service, and it applies at EWP (the plan for a piece of work) design, then again at validate and operate.
- **Start with:** [Load Balancing](load-balancing.md): first page in the reading order, where traffic enters.

## Pages in this section

| Page | Focus | Sets standards |
|------|-------|----------------|
| [Load Balancing](load-balancing.md) | L4/L7, ALB/NLB/GWLB, algorithms, health checks, draining, global routing, load shedding | 8 rules |
| [Scaling Patterns](scaling-patterns.md) | Stateless design, autoscaling, sharding, replicas, cells | 7 rules |
| [Caching](caching.md) | CDN, application, distributed caches, invalidation, stampedes, hit-ratio math | 6 rules |
| [Asynchronous Messaging and Streaming](async-messaging.md) | SQS, SNS, EventBridge, Kinesis, MSK, idempotency, DLQs, outbox | 7 rules |
| [Resilience Patterns](resilience-patterns.md) | Timeouts, retries, breakers, bulkheads, rate limits, degradation | 10 rules |
| [Availability and Disaster Recovery](availability-and-disaster-recovery.md) | Availability math, multi-AZ, multi-region, RPO and RTO | 8 rules |
| [Capacity Planning and Cost](capacity-planning-and-cost.md) | Forecasting, headroom, purchase models, unit cost | 6 rules |
| [Performance and Load Testing](performance-and-load-testing.md) | Test types, workload models, percentiles, game days | 5 rules |

## Suggested reading order

1. [Load Balancing](load-balancing.md) and [Scaling Patterns](scaling-patterns.md): how traffic is spread and how capacity follows demand.
2. [Caching](caching.md) and [Asynchronous Messaging and Streaming](async-messaging.md): how we absorb load instead of serving it synchronously.
3. [Resilience Patterns](resilience-patterns.md): how components protect themselves and each other.
4. [Availability and Disaster Recovery](availability-and-disaster-recovery.md): how we reason about nines and recover from big failures.
5. [Capacity Planning and Cost](capacity-planning-and-cost.md) and [Performance and Load Testing](performance-and-load-testing.md): how we prove it before customers find out.

## How this section ties to the rest of the handbook

- SLOs, alarms and dashboards that verify these standards are defined in [Observability and SLOs](../01-engineering-practices/observability-and-slos.md).
- The launch gate that checks them is the [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md).
- Safe rollout of capacity and config changes is in [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md).
- Design fundamentals that precede this section are in [System Design Fundamentals](../02-system-design/_index.md).
- A complete worked example of these patterns is [Reference: Rate Limiter](../05-reference-architectures/rate-limiter.md).

## Defaults at a glance

| Concern | Default | Page |
|---------|---------|------|
| Client timeout | Set from the downstream p99.9, never infinite | [Resilience Patterns](resilience-patterns.md) |
| Retries | 3 attempts total, exponential backoff with full jitter, retry budget 10 percent | [Resilience Patterns](resilience-patterns.md) |
| Availability posture | Multi-AZ everywhere, three AZs when quorum is needed | [Availability and Disaster Recovery](availability-and-disaster-recovery.md) |
| Autoscaling | Target tracking, scale out fast, scale in slowly | [Scaling Patterns](scaling-patterns.md) |
| Peak headroom | Survive loss of one AZ at peak without scaling | [Capacity Planning and Cost](capacity-planning-and-cost.md) |
