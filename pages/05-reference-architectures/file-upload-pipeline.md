---
title: Reference: File Upload and Processing Pipeline
labels: reference-architecture, storage, async
status: draft
owner: TBD
---

A file upload pipeline accepts files of unpredictable size and trustworthiness from clients on unreliable networks, stores them durably, makes them safe, and produces derived artifacts such as thumbnails, transcodes or extracted text. The common mistakes are proxying bytes through application servers, trusting client-supplied metadata, treating an uploaded file as safe, and coupling slow processing to the upload request. The reference answer is to let clients upload straight to object storage with pre-signed credentials, and to treat everything after the upload as an asynchronous, retryable, idempotent workflow.

> **Tenet:** Application servers never carry file bytes, and no uploaded file is trusted or served until it has been scanned and validated.

## In 60 seconds

- **Design question it answers:** How do we accept large, untrusted files safely without slowing the application servers?
- **Why it matters:** Proxying file bytes through servers ties capacity to file size. Serving an unscanned file also puts every other user at risk.
- **What you do:**
    1. Let clients upload straight to object storage with short-lived pre-signed URLs.
    2. Use multipart upload above about 100 MB so an interrupted upload can resume.
    3. Keep unscanned files in a staging area; serve nothing before a clean scan verdict.
    4. Process files asynchronously with queues, retries and idempotent steps.
    5. Never use the client's filename or file type as trusted input.
- **Start with:** [Security Engineering](../01-engineering-practices/security-engineering.md), for the scanning and hardening rules behind the trust zones.
- **Where it fits:** Use it as a benchmark while writing the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Problem and customer

Press release: Today we launched Uploads, which lets customers send documents, photos and videos up to 5 GB from any device, even on a flaky mobile connection. An interrupted upload resumes where it stopped, a file is checked for malware before anyone can open it, and thumbnails or previews are ready within seconds for images and minutes for video. Teams integrating Uploads write about ten lines of code instead of building storage, scanning and processing themselves.

## Requirements

Functional:
- Request an upload, send the file (single or multipart/resumable), confirm completion.
- Validate type and size; scan for malware; extract metadata; generate derivatives (image thumbnails and resized variants, document previews, video transcodes).
- Download via time-limited URL; delete; retention and lifecycle rules.
- Notify the owning service when a file becomes AVAILABLE or REJECTED.

Non-functional:

| Attribute | Target |
|---|---|
| Max object size | 5 GB per upload. S3 allows a single PUT up to 5 GB and multipart objects far larger, but this system uses multipart above about 100 MB so uploads can resume (verify limits against current AWS documentation) |
| Upload success on retry | Resume without restarting from byte 0 |
| Durability | 11 nines of object durability; no accepted upload lost |
| Scan latency | p99 < 30 s for files under 100 MB |
| Image derivative latency | p99 < 10 s |
| Video processing | p95 < 2 x media duration |
| Availability of upload initiation | 99.95% |
| Safety | No file served to other users before scan verdict CLEAN |

## Capacity estimation

- Volume: 5M uploads/day = 5M / 86,400 = about 58/s average; peak 10x = 580/s.
- Size mix (assumption): 80% images averaging 3 MB, 15% documents 2 MB, 5% video 200 MB. Average bytes per upload = 0.8 x 3 + 0.15 x 2 + 0.05 x 200 = 2.4 + 0.3 + 10 = 12.7 MB. Daily ingest = 5M x 12.7 MB = 63.5 TB/day. The video 5% is 79% of bytes, which shapes everything: size the pipeline for video bytes and image counts separately.
- Ingress bandwidth: 63.5 TB/day = 63.5 x 10^12 / 86,400 = about 735 MB/s average, 7 GB/s peak. Clients write to S3 directly, so none of this touches our compute; if proxied through app servers it would need roughly 60-80 instances just to carry bytes.
- Storage: 63.5 TB/day x 365 = 23 PB/year raw before derivatives and lifecycle (+30% for derivatives). Lifecycle policy moves objects to Infrequent Access after 30 days and Glacier after 180 days, cutting storage cost by 40-70% for cold data.
- Processing: 5M scans/day = 58/s; if an average scan takes 2 s of CPU, concurrency needed = 58 x 2 = 116 workers average, 1,160 at peak without queueing; buffering through a queue lets us run about 300 workers and absorb bursts within a few minutes.
- Multipart: a 200 MB video in 16 MB parts = 13 parts; 5 GB (5,120 MiB) = 320 parts of 16 MiB (S3 limit 10,000 parts; part size 5 MiB to 5 GiB, the last part may be smaller).

## API design

```text
POST /v1/uploads
  { "filename": "report.pdf", "contentType": "application/pdf", "size": 2411234, "sha256": "ab12..." }
  -> 201 { "uploadId": "up_7f...", "mode": "SINGLE",
           "url": "https://bucket.s3.amazonaws.com/staging/...?X-Amz-Signature=...", "expiresIn": 900 }
  -> 201 { "uploadId": "up_7f...", "mode": "MULTIPART", "partSize": 16777216, "partCount": 13 }

POST /v1/uploads/{id}/parts?numbers=1,2,3   -> pre-signed URLs per part (clients can request more as needed)
POST /v1/uploads/{id}/complete              { "parts": [ {"n":1,"etag":"..."} ] }  -> 202 { "status": "PROCESSING" }
GET  /v1/files/{fileId}                     -> { status: PROCESSING | AVAILABLE | REJECTED, variants: [...] }
GET  /v1/files/{fileId}/download             -> 302 to short-lived pre-signed GET (60-300 s)
DELETE /v1/files/{fileId}
```

The create call validates policy (type allow-list, size limit, quota, tenant) and embeds constraints in the signature (content-length-range, content-type, key prefix), so S3 itself rejects violations. Completion is confirmed from S3 events, not trusted from the client's `complete` call alone.

## Data model and storage choice

| Data | Store | Why |
|---|---|---|
| File bytes | S3, two prefixes or buckets: `staging/` (untrusted) and `clean/` | Separate trust zones; staging has no public or CDN access |
| File metadata | DynamoDB: PK fileId; owner, status, size, hash, scanVerdict, variants, createdAt | Key lookup, status updates, TTL for abandoned uploads |
| Upload sessions | DynamoDB with TTL 24 h | Track multipart state and cleanup |
| Work queue | SQS with DLQ | Buffering and retry |
| Workflow state | Step Functions (for multi-step pipelines) | Visible, retryable state machine |

Object keys: random prefix or UUID (`tenant/yyyy/mm/uuid`), never the client filename (path traversal, collisions, PII in keys); the original filename lives in metadata and in the download Content-Disposition.

## High-level architecture

```diagram
title: Upload and processing flow
caption: 1. POST /uploads | 2. PUT/multipart parts directly | S3 event | S3 event | Per file
stages: Client | Upload API ~ DynamoDB session, returns pre-signed URL(s) | S3 staging bucket ~ SSE-KMS, no public access | EventBridge ~ then SQS uploaded | Step Functions workflow
title: Step Functions workflow steps
stages: 1. Validate ~ size, magic bytes vs claimed type | 2. Malware scan ~ isolated worker, no network egress | 3. CLEAN? ~ yes: copy to clean bucket; no: quarantine + status REJECTED | 4. Fan-out processing ~ thumbnails, previews, video transcode (MediaConvert) | 5. Write variants ~ update DynamoDB status AVAILABLE | 6. Emit file.available ~ EventBridge (owning service, webhooks)
band: 3. Client GET status / download via CloudFront signed URL or cookie (clean bucket only)
```

The flow below follows one file from upload to availability; the diagram above keeps the full component detail.

```flow
title: One file, from upload to available
caption: The client writes straight to S3, and nothing is served until the scan says clean. Click a stage for details.
lanes: Client | Upload API and S3 | Processing workflow
stage: Start the upload
  lane: Client
  icon: inbox
  purpose: The client posts to the upload API, which returns pre-signed URLs and keeps a session in DynamoDB.
stage: Upload parts directly
  lane: Upload API and S3
  icon: cloud
  purpose: The client puts the file or its parts straight into the encrypted staging bucket, which has no public access.
stage: Validate
  lane: Processing workflow
  icon: check
  purpose: Check the size and the magic bytes against the claimed type.
stage: Scan for malware
  lane: Processing workflow
  icon: shield
  purpose: An isolated worker with no network egress scans the file.
  gate: Clean files are copied to the clean bucket; others are quarantined and marked rejected
stage: Process variants
  lane: Processing workflow
  icon: build
  purpose: Create thumbnails, previews and video transcodes, then write the variants and set the status to available.
stage: Announce and serve
  lane: Upload API and S3
  icon: launch
  purpose: Emit a file-available event, and serve downloads from the clean bucket through CloudFront.
```

The client can use the file only once its status reads available.

## Deep dives

### 1. Pre-signed URLs and multipart upload

Pre-signed URLs let the client write to S3 under our authority without holding AWS credentials. Rules:
- Expiry short (15 min for initiation; part URLs issued on demand), bound to exact key, method, content type and `content-length-range`.
- Single PUT up to about 100 MB by our choice (below that, one request is simpler and fast enough; S3 itself allows a single PUT up to 5 GB, verify against current AWS documentation); multipart above, which is how the 5 GB requirement is met. Part size 8-16 MB balances request count and retry cost; use at least 5 MB, and increase part size so a 5 GB file stays well under 10,000 parts.
- Resume: the client lists uploaded parts (our API wraps `ListParts`) and sends only missing ones. Parallelism 4-8 parts for throughput; each part retried independently with exponential backoff.
- Integrity: client sends SHA-256 (S3 checksum headers); server verifies on completion.
- Cleanup: an S3 lifecycle rule aborts incomplete multipart uploads after 1 day (`AbortIncompleteMultipartUpload`). Without it, orphaned parts accrue silent cost forever.
- Browser clients need CORS on the bucket limited to our origins and exposing the ETag header.

### 2. Virus scanning and trust zones

Treat every upload as hostile. The staging bucket is write-only for clients and unreadable to anything except the scanner role. Pipeline:
1. Check magic bytes against the claimed content type; reject mismatches (a .jpg that is an executable).
2. Scan with an engine (for example ClamAV in containers, or a managed/third-party scanning service) in an isolated worker with no internet egress and a read-only root filesystem; large files stream, not load to memory.
3. Archives: limit depth, expansion ratio (zip-bomb guard: reject above 100:1 or above 10 GB uncompressed) and file count.
4. Verdicts: CLEAN copies to the clean bucket; INFECTED moves to a quarantine bucket with restricted access and alerts the owner; ERROR retries 3 times then holds as PENDING_REVIEW. A file is never served on timeout.
5. Re-scan: signature databases age, so re-scan the clean bucket's recent objects periodically (for example objects under 30 days, daily).
Also strip dangerous metadata (EXIF GPS where policy requires), re-encode images to neutralise polyglot payloads, and serve user content from a separate domain with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff` to prevent stored XSS.

### 3. Asynchronous processing and idempotency

Uploads are bursty and processing is slow, so processing is decoupled with a queue and a workflow engine (see [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md)). Design constraints:
- S3 events are at-least-once; the workflow keys on (bucket, key, versionId) and every step is idempotent (deterministic output keys; overwriting the same derivative is safe).
- Per-step retries with backoff (3 attempts), then DLQ; a Step Functions catch marks the file FAILED with a reason and notifies the owner. Poison files (a crash on parse) must not loop forever.
- Priority queues: small images get a fast lane so a batch of 4K videos does not delay thumbnails.
- Backpressure: queue depth and message age drive worker autoscaling; cap concurrency to protect downstream (database, transcoders).
- Status model: UPLOADING, UPLOADED, SCANNING, PROCESSING, AVAILABLE, REJECTED, FAILED, DELETED; transitions are conditional writes so concurrent workers cannot move a file backwards.

## Scaling and bottlenecks

| Load | What breaks | Response |
|---|---|---|
| 10x (635 TB/day ingest) | Scan worker fleet, per-prefix request rate | S3 handles 3,500 PUT and 5,500 GET per second per prefix: spread keys across prefixes; autoscale scanners by queue age |
| 10x | Video transcode backlog | MediaConvert queues with reserved capacity; prioritise by tier; accept longer latency for free-tier |
| 100x | Cost of storage and egress dominates | Lifecycle tiering, dedupe by content hash, CloudFront caching, S3 Intelligent-Tiering |
| 100x | Metadata store hot partitions | Keys by fileId (random), per-tenant quota counters sharded |

## Failure modes and degradation

- Scanner outage: new files wait in SCANNING; users see "processing" and uploads still succeed. Do not bypass scanning to meet latency; page when queue age passes 5 minutes.
- Client abandons upload: session TTL and lifecycle abort rules clean up; no billing for orphaned parts after day 1.
- S3 event lost or delayed: a reconciliation sweep lists staging objects older than 10 minutes with no metadata progress and re-drives them.
- Transcode failure: original stays available (if policy allows) with derivative marked FAILED and retried; the UI degrades to the original or a placeholder.
- Regional impairment: uploads fail over to a second region's bucket via a regional endpoint in the API response; cross-region replication to the clean bucket for DR (see [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)).
- Shedding under overload: delay derivatives before scanning, scanning before acceptance; never skip scanning.

## Security and cost

- Block Public Access on all buckets; SSE-KMS with per-tenant or per-data-class keys; bucket policies deny non-TLS and unsigned requests; VPC endpoints for workers.
- Pre-signed URLs are bearer tokens: short expiry, log issuance, never log full URLs, scope to one key.
- Authorise downloads per file, per request, not just at upload; signed CloudFront URLs or cookies with 60-300 s expiry.
- Quotas and rate limits per tenant (see [Reference: Rate Limiter](rate-limiter.md)) to prevent storage-fill abuse.
- Cost levers: lifecycle policies, abort-incomplete-multipart, content-hash dedupe, right-sized derivative sets (do not generate 12 thumbnail sizes nobody requests; generate on demand and cache), S3 request costs when parts are tiny. Egress is usually the largest line; use CloudFront and compress.

## Trade-offs and alternatives rejected

| Alternative | Why rejected |
|---|---|
| Upload through application servers | Server bandwidth and memory scale with file bytes; slow clients hold connections |
| Trust client MIME type or extension | Trivial to forge; stored XSS and malware vector |
| Synchronous scan and processing in the upload request | Timeouts on large files; couples user latency to worker health |
| Single bucket for staging and clean | One misconfigured policy or CDN origin exposes unscanned files |
| Store file bytes in a database | Cost, backup size and throughput; use S3 with metadata in DynamoDB |
| Lambda for all processing | 15-minute and memory limits unsuitable for large video; use Lambda for small tasks, containers or MediaConvert for heavy ones |
| Custom resumable-upload protocol | S3 multipart already provides resume; tus-style protocols only if non-S3 backends are needed |

## AWS mapping

| Need | Service | Why |
|---|---|---|
| Object storage | S3 (staging, clean, quarantine), Intelligent-Tiering, lifecycle | Durable, scalable, event source |
| Direct client upload | Pre-signed URLs, multipart API, S3 Transfer Acceleration where clients are distant | Offload bytes |
| Events | S3 to EventBridge to SQS | Decoupling, filtering, retry |
| Orchestration | Step Functions | Visible state, retries, error handling |
| Scan and image workers | ECS Fargate or Lambda (small files) | Isolation, scale on queue |
| Video | AWS Elemental MediaConvert | Managed transcoding |
| Delivery | CloudFront with signed URLs or cookies | Caching, authorisation, lower egress cost |
| Metadata | DynamoDB | Key lookup, TTL |
| Keys and audit | KMS, CloudTrail data events on sensitive buckets | Encryption and evidence |

## Operational metrics and alarms

| SLI | SLO | Alarm |
|---|---|---|
| Upload initiation success | 99.95% | Burn-rate page |
| Upload completion rate (initiated to completed) | > 95% for non-abandoned | Ticket on drop; investigate client or CORS issue |
| Time from upload to AVAILABLE, images p99 | < 30 s | Page above 2 min |
| Scan queue oldest message age | < 60 s | Page at 5 min |
| Infected rate | Baseline | Alert on 5x baseline (campaign) |
| DLQ depth | 0 | Page above 50 |
| Orphaned multipart bytes | ~0 | Ticket if rising 7 days |
| Files AVAILABLE without CLEAN verdict | 0 | Page on any |

## Review questions a Bar Raiser will ask

1. Which component can read the staging bucket, and what proves an unscanned file cannot be served?
2. What happens when the client loses connectivity at part 9 of 13? Show the resume path.
3. How are duplicate S3 events and worker retries made harmless?
4. What does the monthly bill look like at 10x, and which three levers cut it?
5. How do you defend against zip bombs, polyglot files and stored XSS?
6. What is your behaviour if the scanner is down for an hour?

## Related pages

- [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
- [Reference: News Feed and Timeline](feed-timeline.md)
