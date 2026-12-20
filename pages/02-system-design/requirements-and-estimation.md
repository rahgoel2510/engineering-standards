---
title: Requirements and Capacity Estimation
labels: system-design, requirements, estimation
status: draft
owner: TBD
---

Every design starts with the same two steps: pin down what the system must do and how well, then estimate how big it is. Most failed designs skip one of these and discover the gap in production. This page gives a structure for functional and non-functional requirements, a method for back-of-envelope estimation, the numbers every engineer should know, and worked examples. It comes up at the start of every design document and in every review where someone asks "how big is this?".

> **Tenet:** Work backwards from the customer, then forwards from the numbers. If you cannot state the target latency, availability and load in one sentence each, you are not ready to choose a technology.

## In 60 seconds

- **Why it matters:** One team sized a notification service for 300 messages a second. A campaign then sent 5 500 a second. A ten-minute estimate would have caught it.
- **What you do:**
    1. State the requirements, the non-goals and measurable targets in the design document.
    2. Turn vague words like "fast" into numbers for latency, availability and load.
    3. Estimate request rate, data and bandwidth at launch, one year and three years.
    4. State peak load separately from average, using a justified peak factor.
    5. List every assumption so reviewers can challenge it.
- **Start with:** [Design Document Template](../09-templates/design-document-template.md), the place to record your numbers and assumptions.
- **Where it fits:** Use it when you turn an EWR, the work request that arrives from the Program team, into a design document and ROM estimate; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a team builds a notification service as a single Postgres table with a polling worker. Nobody estimated volume. The product launches with a marketing campaign sending 20 million messages in an hour, which is 5 500 per second sustained, against a design that handles about 300 per second. A ten-minute estimate (users x messages x peak factor) would have shown the mismatch before a line of code. The reverse also happens: a team builds a sharded, multi-region design for 50 requests per second because nobody did the arithmetic.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every design document states functional requirements, explicit non-goals, and measurable non-functional requirements (latency percentiles, availability, durability, throughput, consistency) | Design review gate, template check |
| Must | Every design includes a back-of-envelope estimate of request rate, data volume, bandwidth and storage at launch, 1 year and 3 years, with assumptions listed | Design review gate |
| Must | Peak load is stated separately from average, using a measured or justified peak-to-average factor | Design review |
| Should | Requirements name the customer and the user-visible outcome ("working backwards"), and the SLO is derived from them | Narrative review, [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) |

## Core concepts

- **Functional requirements (FR).** What the system does: capabilities, inputs and outputs, business rules.
- **Non-functional requirements (NFR).** How well: latency, throughput, availability, durability, consistency, security, cost, operability, compliance, data residency.
- **Non-goals.** What you explicitly will not do now. They bound the design and prevent scope creep.
- **Constraints.** Fixed facts: existing systems, team skills, regulatory rules, deadlines, budget.
- **SLI, SLO, SLA.** Indicator (measurement), objective (internal target), agreement (external promise with consequences). Set the SLO tighter than the SLA.
- **Percentile latency.** State p50, p99 and p99.9 targets; the tail is what customers remember.
- **Durability vs availability.** Durability is not losing data (S3 is designed for 11 nines); availability is being reachable. A system can be durable and unavailable.
- **Peak-to-average ratio.** Load is not flat. Consumer traffic is often 2x to 5x average at peak; event-driven spikes can be 10x or more.

## Requirements elicitation

Ask these in order and write the answers in the design:

1. **Who is the customer and what do they want to achieve?** Write the press release or FAQ first (see [Design Document Template](../09-templates/design-document-template.md)).
2. **What are the top use cases and their frequencies?** Read-heavy or write-heavy? Which is on the critical path?
3. **What are the data characteristics?** Size per record, growth, retention, access skew, sensitivity.
4. **What are the quality targets?** Latency (p50/p99/p99.9), availability (nines and measurement window), durability, consistency (strong, read-your-writes, eventual), freshness of derived data.
5. **What are the failure and abuse cases?** Dependency outage, region loss, malicious clients, runaway tenant.
6. **What are the constraints?** Compliance, residency, existing contracts, budget, launch date, team size.
7. **What is the reversibility?** One-way doors (public API, partition key, region) need more rigor; see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

Convert vague adjectives to numbers: "fast" becomes "p99 under 200 ms at 5 000 rps"; "highly available" becomes "99.95 percent measured monthly on successful requests"; "scalable" becomes "supports 10x growth over 2 years without redesign of the data model".

## Estimation method

The point is order of magnitude, not precision. Round aggressively (1 day is about 100 000 seconds; 1 month about 2.5 million seconds).

1. **Users and activity.** Monthly active users (MAU), daily active (DAU = 20 to 50 percent of MAU for engaged products), actions per user per day.
2. **Requests per second.** `avg_rps = daily_requests / 86 400`; `peak_rps = avg_rps x peak_factor` (2x to 5x typical).
3. **Read/write ratio.** Splits the load; drives caching and replica choices.
4. **Storage.** `records_per_day x size x retention x replication_factor`, plus indexes (often 1.5x to 2x) and growth.
5. **Bandwidth.** `peak_rps x payload size` in and out.
6. **Memory for caches.** Hot set (often 20 percent of data) x size.
7. **Compute.** `peak_rps / rps_per_instance` at target utilization (see [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)).
8. **Sanity check.** Compare to a known system and to single-node limits; if the numbers are inside one node's reach, do not shard.

Useful conversions: 1 million requests per day is about 12 rps average; 100 million per day is about 1 150 rps; 1 billion per day is about 11 600 rps.

## Numbers to know

| Item | Value |
|------|-------|
| Seconds per day / month / year | 86 400 / 2.6 million / 31.5 million |
| L1 cache / main memory / SSD random read | 1 ns / 100 ns / 100 microseconds |
| Same-AZ / cross-AZ / cross-region RTT | 0.5 ms / 1 to 2 ms / 60 to 150 ms |
| Disk sequential read (SSD) | 1 to 3 GB/s (NVMe), gp3 baseline 125 MB/s up to 1 000 MB/s |
| Network per instance | 10 to 100+ Gbps depending on family (about 1.25 to 12 GB/s) |
| DynamoDB item / partition | 400 KB max item; 3 000 RCU, 1 000 WCU per partition |
| SQS message / Kinesis shard | 256 KB; 1 MB/s in per shard |
| Single Postgres/MySQL primary | Order of 10 000 simple writes per second, 50 000+ reads on a large instance |
| Single Redis node | 100 000+ ops per second |
| Typical web instance | 200 to 2 000 rps for simple requests, workload-dependent |
| Storage costs (indicative) | S3 Standard about 0.023 USD per GB-month; EBS gp3 about 0.08 USD per GB-month |
| Average sizes | Tweet-like record 1 KB, image 200 KB to 2 MB, minute of HD video 30 to 100 MB |

Indicative figures; verify against current AWS documentation and pricing before using them in a commitment.

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Target precision | Rough (order of magnitude) | Detailed model | Early design, two-way doors | Capital commitments, one-way doors |
| Peak factor | Measured from similar traffic | Assumed 3x | Existing service data | New product, no data (and document the assumption) |
| Durability class | S3-like 11 nines | Single-AZ volume | Data of record | Rebuildable derived data |
| Consistency | Strong | Eventual | Money, inventory, uniqueness | Feeds, counters, search |

## Worked example

Design: a URL shortener for 100 million new URLs per month and 10 billion redirects per month (see [Reference: URL Shortener](../05-reference-architectures/url-shortener.md)).

1. **Writes.** 100 million / 2.6 million seconds = about 40 writes per second average; peak 10x gives about 400 per second. The 10x peak factor is a justified assumption for link traffic, which is spiky (a viral campaign), unlike the 2x to 5x typical of steady consumer traffic; the same factor is used on the reference page.
2. **Reads.** 10 billion / 2.6 million = about 3 850 per second, rounded to 4 000 average (40 writes x 100); peak 10x gives about 40 000 per second. Read/write = 100:1, so cache-first and replica-friendly.
3. **Storage.** 100 million per month x 12 months x 5 years = 6 billion records x 500 bytes = 3 TB; with replication factor 3 and indexes about 10 TB. Fits comfortably in DynamoDB; no sharding gymnastics needed.
4. **Cache.** Traffic is skewed (Zipfian): cache the hottest 1 percent of links = 60 million x 500 B = 30 GB; fits in a small Redis cluster. Expect a hit rate above 95 percent, so origin read peak is about 5 percent of 40 000 = 2 000 per second, within a single DynamoDB table with on-demand capacity.
5. **Bandwidth.** Redirect response about 500 B x 40 000 rps = 20 MB/s. Trivial.
6. **Key space.** 6 billion keys need log base 62 of 6e9 = about 6 characters (62^6 = 56.8 billion). Use 7 characters (3.5 trillion) for headroom.
7. **Availability.** Redirect is the customer path: target 99.99 percent (about 4.3 minutes per month), p99 under 50 ms. The create path can be 99.9 percent. This asymmetry drives separate failure domains.

Result: a modest design in one region with Multi-AZ, a CDN or cache in front of the read path, and no sharding needed for five years. The estimate prevented over-engineering.

```text
Estimate summary template
-------------------------
Drivers:     MAU 50M, DAU 20%, 8 actions/day
Avg rps:     50M x 0.2 x 8 / 86400 = ~925
Peak rps:    x3 = ~2,800
Read:write:  20:1
Storage/yr:  X TB (records x size x replication)
Bandwidth:   peak rps x payload = Y MB/s
Bottleneck:  first resource to saturate = Z
```

> **Note:** Record every estimate and its assumptions in the design document, and revisit them after launch against measured traffic. Estimates that are never compared with reality never improve.

## Anti-patterns

> **Anti-pattern:** Requirements stated as technologies ("we need Kafka and microservices"). Requirements are outcomes; technologies are options evaluated against them.

- Skipping non-goals, so scope grows silently.
- Quoting averages without a peak factor.
- False precision: "we need 37.4 instances".
- Designing for Google scale without numbers, or ignoring growth entirely.
- Treating NFRs as a late-stage checklist rather than design inputs.
- Estimating on the wrong unit (users instead of requests, requests instead of bytes).
- No stated assumptions, so nobody can challenge or update the estimate.

## Review questions a Bar Raiser will ask

- What are the p50, p99 and p99.9 latency targets and the availability target, and who agreed to them?
- What is the peak request rate, and how was the peak-to-average factor derived?
- What is the read/write ratio, and how does it drive the design?
- How much data at year 1 and year 3, and what happens at 10x?
- Which assumption in your estimate, if wrong by 10x, changes the design?
- What are the non-goals?
- Which requirement is a one-way door?

## Related pages

- [Architecture Styles](architecture-styles.md)
- [Data Storage and Modeling](data-storage-and-modeling.md)
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
- [Performance and Load Testing](../03-scaling-and-reliability/performance-and-load-testing.md)
- [Design Document Template](../09-templates/design-document-template.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
