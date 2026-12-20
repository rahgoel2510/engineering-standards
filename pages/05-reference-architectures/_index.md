---
title: Reference Architectures
labels: reference-architecture, system-design
status: draft
owner: TBD
---

This section holds seven worked designs for problems that come up again and again: a URL shortener, a notification system, a rate limiter, a news feed, a payments ledger, a file upload pipeline and a search system. Each is written the way a good design document is written: customer first, numbers before boxes, and an honest list of what was rejected and why. They exist so a team does not start from a blank page, and so a Bar Raiser has a concrete benchmark for what "good" looks like in a review.

> **Tenet:** A reference architecture is a starting position with its reasoning exposed, not a template to copy. Deviate when your numbers differ, and write down why.

## In 60 seconds

- **Why it matters:** The hardest sub-problem in each design is usually the part teams get wrong, such as fan-out, idempotency or shared counters. A blank page makes that more likely.
- **What you do:**
    1. Find the page closest to your problem; read its Requirements and Capacity first.
    2. Compare its numbers with yours; within about 3x, the design likely transfers.
    3. Reuse the page structure in your own design document, even if you change the design.
    4. Lift the deep dives, then answer the Bar Raiser questions before your review does.
- **Start with:** [Reference: URL Shortener](url-shortener.md), the simplest case: a small write path and a huge read path.
- **Where it fits:** Use these examples while writing the design document for an EWP, the plan that answers an EWR, and as a benchmark for ROM estimates; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## How to use these pages

1. Find the page closest to your problem and read the Requirements and Capacity sections first. If your numbers are within about 3x of the stated ones, the design likely transfers. If they are 10x apart, expect the Scaling section to describe your starting point, not your future.
2. Reuse the structure even when you do not reuse the design. Every page follows the same shape, which is also the shape a design review expects (see [Design Review Process](../06-architecture-governance/design-review-process.md) and [Template: Design Document (Narrative)](../09-templates/design-document-template.md)).
3. Lift the deep dives. The hardest sub-problem on each page (ID generation, fan-out, token buckets, idempotency, pre-signed uploads, inverted indexes, channel fan-out) is usually the part teams get wrong.
4. Challenge the design with the closing "Review questions a Bar Raiser will ask" on each page before your own review does.

## Common page structure

| Section | Purpose |
|---|---|
| Problem and customer | Working-backwards statement of who is helped and how they would know |
| Requirements | Functional scope plus non-functional targets with numbers |
| Capacity estimation | Arithmetic shown, so reviewers can check and adjust it |
| API, data model, architecture | The concrete design and the storage choice rationale |
| Deep dives | The two or three problems that decide success or failure |
| Scaling, failure modes | What breaks at 10x and 100x, and how the system degrades |
| Security and cost, trade-offs | Alternatives rejected, with reasons |
| AWS mapping, metrics, review questions | Implementation and operating bar |

## The designs

| Page | Hardest problem it teaches |
|---|---|
| [Reference: URL Shortener](url-shortener.md) | ID generation, collisions, read-heavy caching |
| [Reference: Notification System](notification-system.md) | Channel fan-out, provider failover, dedupe, preferences |
| [Reference: Rate Limiter](rate-limiter.md) | Token bucket vs sliding window, atomic distributed counters |
| [Reference: News Feed and Timeline](feed-timeline.md) | Fan-out on write vs read vs hybrid |
| [Reference: Payments and Ledger](payments-ledger.md) | Idempotency, double-entry ledger, reconciliation |
| [Reference: File Upload and Processing Pipeline](file-upload-pipeline.md) | Pre-signed and multipart upload, scanning, async processing |
| [Reference: Search System](search-system.md) | Inverted index, sharding, relevance, indexing pipeline |

## Background concepts

- [Requirements and Capacity Estimation](../02-system-design/requirements-and-estimation.md)
- [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)

## Related pages

- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
