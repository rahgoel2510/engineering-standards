---
title: API Design
labels: api, system-design, rest, grpc
status: draft
owner: TBD
---

An API is a contract that outlives the code behind it. Once a customer or another team integrates, every field name, status code and default becomes a promise you maintain for years, which makes API shape one of the clearest one-way doors in a design. This page sets standards for REST, gRPC and GraphQL choices, resource modeling, idempotency, pagination, errors, versioning, backward compatibility, rate limiting and authentication. It comes up for every new service interface and every breaking change request.

> **Tenet:** Design the API for the caller you cannot talk to. Make the safe thing easy, the compatible change the default, and the breaking change a deliberate, announced decision.

## In 60 seconds

- **Why it matters:** A new enum value crashed three downstream teams. A retried payment request charged a customer twice. Both were avoidable with simple rules.
- **What you do:**
    1. Keep a machine-readable spec in the repo and review it before coding.
    2. Accept an `Idempotency-Key` on writes that create or charge; keep it 24 hours or more.
    3. Paginate every list with opaque cursors; default page 50, maximum 1 000.
    4. Check object-level access and enforce documented rate limits on every request.
    5. Keep changes backward compatible; give 6 months notice externally, 3 internally, before breaking.
- **Start with:** [Reference: Rate Limiter](../05-reference-architectures/rate-limiter.md), a worked example of the rate-limit rule.
- **Where it fits:** Use it when you describe interfaces in the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: an endpoint returns `status` as a string with values `pending` and `done`. A year later the team adds `failed`, then `cancelled`. Consumers written with a strict enum crash on the unknown value, and three downstream teams page out during the rollout. Separately, a `POST /payments` without idempotency means a client timeout followed by a retry creates two charges. Both are avoidable with defined rules: tolerate unknown enum values, and require idempotency keys on non-idempotent writes.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every API has a machine-readable spec (OpenAPI 3.x, protobuf, or GraphQL schema) in the repo, reviewed before implementation | CI lint (Spectral, buf), design review |
| Must | Non-idempotent writes (POST that creates or charges) accept an `Idempotency-Key` and return the original result on replay for at least 24 hours | Contract test, review |
| Must | All list endpoints are paginated with opaque cursors and a documented maximum page size (default 50, max 1 000) | Spectral rule, contract test |
| Must | Errors use a consistent structured format with a stable machine-readable code, a human message and a request ID | Contract test |
| Must | Changes are backward compatible within a major version; breaking changes require a new version, a deprecation notice of at least 6 months (external) or 3 months (internal), and consumer migration tracking | CI breaking-change detector (oasdiff, buf breaking), review |
| Must | Every API is authenticated and authorized per request; authorization checks are object-level, not only endpoint-level | Security review, tests |
| Must | Every API enforces rate limits and documents them with `429` and `Retry-After` | Load test, gateway config |
| Should | Responses carry a request ID, and servers propagate trace context (W3C `traceparent`) | Tracing coverage dashboard |
| Should | Request and response sizes are bounded (for example 1 MB default) and timeouts documented | Gateway config, spec |

## Core concepts

- **Contract.** The observable behavior: schema, semantics, error cases, limits, latency expectations.
- **Idempotent.** Repeating the call has the same effect as one call. GET, PUT, DELETE are idempotent by definition; POST is not unless you add a key.
- **Safe.** Does not change state (GET, HEAD).
- **Backward compatible.** Existing clients keep working. Adding optional fields and new endpoints is compatible; removing or renaming fields, tightening validation, changing semantics or adding required inputs is breaking.
- **Robustness principle.** Be strict in what you send, tolerant in what you accept: clients ignore unknown fields and unknown enum values.
- **Consumer-driven contract.** Consumers publish expectations that the provider verifies in CI (Pact).

## Choosing a style

| Style | Use when | Avoid when | Notes |
|-------|----------|-----------|-------|
| REST over HTTP/JSON | Public and partner APIs, resource-oriented CRUD, broad client reach | Very chatty low-latency internal RPC | Cacheable, tooling rich; define semantics carefully |
| gRPC (protobuf over HTTP/2) | Internal service to service, streaming, strong typing, polyglot | Browsers without a proxy (gRPC-Web), public APIs for unknown clients | Efficient, schema-first, deadlines built in; evolve with field numbers |
| GraphQL | Many client types needing flexible shapes, BFF aggregation | Simple CRUD, uncontrolled public exposure (cost attacks), heavy caching needs | Needs depth/cost limits, persisted queries, N+1 control (DataLoader); AppSync is the managed option |
| Async events | Notifying others of facts | Request/response needs | See [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md) |
| Webhooks | Notifying external parties | Guaranteed ordering | Sign payloads, retries with backoff, replay endpoint |

Default: REST/JSON for external and cross-team, gRPC or REST for internal, GraphQL at a BFF where client diversity warrants it.

## Resource modeling (REST)

- Nouns for resources, plural: `/orders`, `/orders/{id}`, `/orders/{id}/items`. Verbs only for non-CRUD actions as sub-resources: `POST /orders/{id}:cancel` or `POST /orders/{id}/cancellation`.
- Methods: `GET` read, `POST` create or action, `PUT` full replace (idempotent), `PATCH` partial update (JSON Merge Patch or JSON Patch), `DELETE` remove (idempotent).
- Status codes: `200` OK, `201` Created (with `Location`), `202` Accepted (async), `204` No Content, `400` bad request, `401` unauthenticated, `403` forbidden, `404` not found, `409` conflict, `412` precondition failed (ETag), `422` semantic validation, `429` too many requests, `500`, `502`, `503` (retriable), `504`.
- IDs are opaque strings (UUID or ULID), never sequential integers that leak volume or allow enumeration.
- Timestamps in ISO 8601 UTC; money as integer minor units plus currency code, never floats.
- Long-running operations return `202` with an operation resource to poll (or a webhook), not a held connection past 30 seconds.
- Use `ETag` and `If-Match` for optimistic concurrency on updates.

## Idempotency

Client generates a unique key (UUID) per logical operation and sends `Idempotency-Key: <key>`. Server stores key, request hash and response atomically with the side effect, for at least 24 hours (7 days recommended, as on the payments ledger reference). Same key and same payload returns the stored response; same key and different payload returns `422` or `409`; a request in progress returns `409` or waits. This lets clients retry safely after timeouts, the exact failure that retries are meant to cover (see [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)).

```text
POST /v1/payments
Idempotency-Key: 6b1f1c0e-5a6a-4c61-8d2b-0f4f7d2a9e11
{ "amount": 4999, "currency": "USD", "source": "pm_123" }

-> 201 Created { "id": "pay_01HZ...", "status": "captured" }
Replay with same key -> 201 with the same body (header: Idempotent-Replay: true)
```

## Pagination, filtering and bulk

| Approach | Use when | Weakness |
|----------|----------|----------|
| Cursor (opaque token) | Default; large or changing data sets | No random page jump |
| Offset/limit | Small stable sets, UIs needing page numbers | Deep offsets are slow (O(offset)); drift when data changes |
| Keyset (seek) | Large ordered sets | Requires stable sort key |

Return `{ "items": [...], "nextCursor": "..." }`. Cursor encodes the sort key and filter, is signed or opaque, and expires. Cap page size. For bulk operations, provide batch endpoints with per-item results (`207`-style response bodies) and a maximum batch size (for example 100), instead of letting clients loop 10 000 calls.

## Errors

```json
{
  "error": {
    "code": "INSUFFICIENT_FUNDS",
    "message": "The source has insufficient funds for this charge.",
    "requestId": "req_8f2a41",
    "details": [{ "field": "amount", "issue": "exceeds_balance" }],
    "retryable": false
  }
}
```

Rules: stable `code` (clients branch on it, not on message text), 4xx means do not retry unchanged, 5xx and 429 may be retried with backoff, never leak stack traces or internal hostnames, localize messages without changing codes, and use RFC 9457 `application/problem+json` if you prefer a standard format.

## Versioning and compatibility

| Option | Use when | Notes |
|--------|----------|-------|
| URL major version (`/v1/`) | Public and partner REST APIs | Simple, visible, cacheable; version only for breaking changes |
| Header or media type version | Fine-grained negotiation | Harder to test and cache |
| Date-based version (Stripe-style) | High-frequency change with pinned clients | Needs a compatibility layer per date |
| Protobuf evolution | gRPC | Never reuse field numbers; mark removed fields `reserved`; add only optional fields |

Compatible (do freely): add optional request fields, add response fields, add new endpoints, add enum values if clients are documented to tolerate unknowns. Breaking (needs a new version): remove or rename a field, change a type, change a default or semantic meaning, make an optional field required, add stricter validation, change error codes or pagination behavior. Tooling: `oasdiff` or `buf breaking` in CI blocks accidental breaks. Deprecation process: announce with `Deprecation` and `Sunset` headers, publish a migration guide, track per-consumer usage, and contact remaining consumers before removal. Public contracts are one-way doors: see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Rate limiting, authentication and authorization

- **AuthN.** OAuth 2.0 / OIDC for users and delegated access (Cognito or enterprise IdP), SigV4 (IAM) for AWS-internal callers, mTLS or signed JWT for service to service. Short-lived tokens (5 to 60 minutes) with refresh; no long-lived keys in URLs or logs.
- **AuthZ.** Check object-level permissions on every request (broken object-level authorization is the top OWASP API risk): `GET /orders/{id}` must verify the caller may see that order. Default deny; scopes for coarse permissions, policy (Cedar, OPA, Verified Permissions) for fine-grained.
- **Rate limits.** Per client and per operation, with burst; return `429` plus `Retry-After` and `RateLimit-*` headers. API Gateway usage plans or a service-side limiter; see [Reference: Rate Limiter](../05-reference-architectures/rate-limiter.md).
- **Input validation.** Schema validation at the edge, size limits, and allow-lists. See [Security Engineering](../01-engineering-practices/security-engineering.md).

## Trade-off table

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Protocol | REST | gRPC | Public, broad compatibility | Internal, low latency, streaming |
| Update | PUT | PATCH | Client owns the whole resource | Partial updates, large resources |
| Pagination | Cursor | Offset | Large, changing data | Small static data, page numbers |
| Sync vs async | Synchronous | 202 plus polling/webhook | Work under 1 s, p99 under 30 s | Long-running, variable work |
| Versioning | URL | Header | External, simplicity | Internal, fine-grained |
| Schema | Strict required fields | Tolerant optional | Safety of invariants | Evolvability |

## Numbers to know

| Item | Value |
|------|-------|
| Default / max page size | 50 / 1 000 |
| Idempotency key retention | At least 24 hours; 7 days recommended |
| Deprecation window | 6 months external, 3 months internal |
| Sync request budget | Respond under 1 s p99 typically; over 30 s use async |
| API Gateway integration timeout | 29 s default hard maximum (REST) |
| Request body limit | 10 MB API Gateway; ALB up to 1 MB for Lambda targets |
| gRPC default max message | 4 MB (raise carefully) |
| Token lifetime | 5 to 60 minutes for access tokens |

## Worked example

Design `POST /v1/refunds` for a payments platform.

1. Contract in OpenAPI: request `{ paymentId, amount, reason }`, response `Refund { id, status, amount, currency, createdAt }`, status enum documented as open (clients must tolerate new values).
2. Idempotency: `Idempotency-Key` required; server writes `(key, requestHash, responseBody)` in the same DynamoDB transaction as the refund item with a TTL of 7 days. Replay returns `201` with the same body.
3. Semantics: amount in minor units; refund over the remaining balance returns `422 REFUND_EXCEEDS_BALANCE`; processing at the bank takes up to 30 s so the response is `202` with `status: "pending"` plus a `Location` to `GET /v1/refunds/{id}` and a `refund.succeeded` webhook.
4. Authorization: caller must own the payment's merchant account (object-level check), scope `refunds:write`.
5. Limits: 50 requests per second per merchant, burst 100; `429` with `Retry-After`.
6. Compatibility plan: new optional fields (`metadata`) are additive; any change to `status` meaning requires `/v2`. CI runs `oasdiff breaking` against the last released spec.
7. Observability: `requestId` echoed, traced via `traceparent`, SLO 99.9 percent of `POST` under 500 ms excluding bank processing.

## Anti-patterns

> **Anti-pattern:** Leaking the database schema as the API. Every internal refactor becomes a breaking change for consumers.

- `POST` for everything, or `200` with an error body.
- Sequential integer IDs and missing object-level authorization checks.
- Offset pagination on large mutable tables.
- Strict enum parsing in clients, or removing enum values.
- Floating point money or local-time timestamps without zone.
- Silent behavior changes behind the same version.
- Returning unbounded lists and unbounded payloads.
- Breaking changes announced in a chat message instead of through a deprecation process.
- Chatty APIs forcing N+1 calls, instead of resource expansion or batch endpoints.

## Review questions a Bar Raiser will ask

- Who are the consumers, and how will they discover and adopt changes?
- Which operations are idempotent, and what do you do on a client retry after a timeout?
- What breaking changes do you foresee in two years, and how does the design leave room?
- How do clients paginate, and what is the maximum response size and latency?
- Show object-level authorization: can tenant A read tenant B's resource by guessing an ID?
- What are the rate limits per caller, and what does the caller see when exceeded?
- How are errors classified for retry, and what is the contract test that locks them?

## Related pages

- [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md)
- [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Documentation Standards](../01-engineering-practices/documentation-standards.md)
- [Reference: Rate Limiter](../05-reference-architectures/rate-limiter.md)
