---
title: Multi-Tenancy and Isolation
labels: system-design, multi-tenancy, isolation, saas
status: draft
owner: TBD
---

A multi-tenant system serves many customers (tenants) from shared infrastructure. The design question is how much to share: sharing everything is cheap and fragile, sharing nothing is safe and expensive. This page covers the three standard models (pool, bridge, silo), how to partition data by tenant, how to stop one tenant harming another (noisy neighbour), how to set per-tenant limits, and when compliance forces stronger isolation. It comes up when you design any SaaS product, any internal platform used by several business units, and whenever a large customer asks for dedicated infrastructure.

> **Tenet:** Tenant identity is a first-class input to every request, every query, every log line and every limit. If a code path can run without knowing the tenant, it will eventually run for the wrong one.

## In 60 seconds

- **Why it matters:** One engineer forgot a tenant filter on a report query. For six hours, customers could see each other's numbers. One large customer's export also slowed everyone else.
- **What you do:**
    1. Name your isolation model (pool, bridge or silo) and the trigger to move a tenant.
    2. Take the tenant from the signed-in identity, never from the request body.
    3. Enforce tenant filtering in one shared data layer or database policy.
    4. Set per-tenant limits for request rate, concurrency, storage and batch size.
    5. Run an automated test in CI that tries to cross tenant lines.
- **Start with:** [Security Architecture and Zero Trust](security-architecture-and-zero-trust.md), for the identity and key rules this model relies on.
- **Where it fits:** Use it when you draw the proposed design in the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a B2B analytics product runs all customers on one database with a tenant column. A new engineer ships a report endpoint and forgets the tenant filter on one query. For six hours, customers can see each other's aggregate numbers. Separately, one large customer launches a campaign and runs an export that saturates the shared database; every other tenant sees 8 second page loads. Finally, a bank prospect asks for a dedicated environment and a customer-held encryption key, and the team discovers the architecture cannot offer either without a rewrite. All three are the same missing decision: how tenants are isolated, throttled and separated.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Designs for multi-tenant systems name the isolation model (pool, bridge, silo or a tiered mix), the tenant identifier, and the trigger that moves a tenant to a stronger tier | Design review gate |
| Must | Tenant context is derived from the authenticated identity, never from a client-supplied parameter, and is enforced in a shared data-access layer or database policy rather than in each query | Code review, integration tests with cross-tenant access attempts, row-level security or equivalent policy |
| Must | Every tenant-scoped resource has per-tenant limits (request rate, concurrency, storage, batch size) with documented defaults and an override process | Load test report; gateway or quota configuration review |
| Must | An automated cross-tenant access test suite runs in CI and before release; it attempts to read and write another tenant's data through every public interface | CI gate; security test results |
| Should | Logs, metrics and traces carry a tenant identifier so that per-tenant cost, latency and error rate can be reported | Observability dashboard review |
| Should | Tenants with regulatory, residency or contractual isolation requirements are served by a silo or cell and recorded in a tenant register with the requirement and owner | Tenant register; compliance review |

## Core concepts

- **Tenant.** The unit of customer isolation and billing: an organization, workspace or account. Not the same as a user.
- **Isolation.** The guarantee that tenant A cannot read, change or degrade tenant B. It has three kinds: data isolation (access), performance isolation (resource fairness) and fault isolation (blast radius).
- **Noisy neighbour.** A tenant whose usage degrades others sharing the same resource.
- **Tenant context.** The tenant identity propagated through a request: carried in the token, validated at the edge, attached to logs and passed to every dependency.
- **Control plane versus data plane.** The control plane onboards, configures and bills tenants; the data plane serves their traffic. Keep them separate so that onboarding load or bugs cannot break serving.
- **Cell.** A full, independent copy of the stack serving a subset of tenants; the unit of blast-radius control. See [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md).

## The three models

| Model | What is shared | What is separate | Typical AWS and Azure shape |
|-------|----------------|------------------|-----------------------------|
| Pool | Everything: compute, database, queues; tenant is a column or key | Nothing, except logical access rules | One database with tenant ID keys and row-level policies, one compute fleet |
| Bridge | Some layers (often compute and edge) | Some layers (often a schema or database per tenant) | Shared service tier, separate database or schema per tenant, or per-tenant queues |
| Silo | Only the control plane and tooling | Entire stack per tenant: compute, data, network, keys | Account or subscription per tenant, or stack per tenant |

The cards below summarise the three tenancy models; the table after the diagram compares them factor by factor.

```compare
title: Choose a tenancy model
caption: Most products mix them, with pool for small tenants and silo or a dedicated cell for large or regulated ones.
option: Pool | Everything is shared and the tenant is a key or a column. | Lowest cost per tenant; supports thousands to millions of tenants; instant onboarding | High noisy-neighbour risk; all tenants share the blast radius; weak compliance fit
option: Bridge | Some layers are shared, often compute, with separate data per tenant. | Medium cost; hundreds to thousands of tenants; moderate isolation and compliance fit | Depends on which layers are shared; medium operations complexity
option: Silo | Each tenant gets an entire stack, with only the control plane shared. | Lowest noisy-neighbour risk; one-tenant blast radius; strong compliance and easy per-tenant restore | Highest cost; tens to hundreds of tenants; N stacks need automation and risk drift
```

The diagram below shows the same three models from shared to dedicated.

```diagram
title: Isolation models, from shared to dedicated
caption: Move right as isolation requirements, price and compliance demand
stages: Pool ~ shared everything, tenant key | Bridge ~ shared compute, separate data | Silo ~ dedicated stack per tenant
band: Shared control plane onboards tenants, routes them, bills them
```

### Choosing a model

| Factor | Pool | Bridge | Silo |
|--------|------|--------|------|
| Cost per tenant | Lowest | Medium | Highest |
| Tenants supported | Thousands to millions | Hundreds to thousands | Tens to hundreds |
| Noisy-neighbour risk | High, must be engineered out | Medium | Low |
| Blast radius of a bug or outage | All tenants | Depends on shared layers | One tenant |
| Compliance and residency fit | Weak | Moderate | Strong |
| Per-tenant customization | Hard | Moderate | Easy, and dangerous (drift) |
| Onboarding speed | Instant | Seconds to minutes | Minutes to hours unless fully automated |
| Operations complexity | Low (one stack) | Medium | High (N stacks, needs automation) |
| Per-tenant backup and restore | Hard | Moderate | Easy |

Most real products use a tiered mix: pool for the long tail of small tenants, silo or a dedicated cell for the few large or regulated ones. Design the tenant router and the data layer so a tenant can be moved between tiers without changing application code. That ability is the cheap option that pays for itself the first time a large customer asks for dedicated infrastructure.

## Tenant-aware data partitioning

| Approach | Description | Strengths | Weaknesses |
|----------|-------------|-----------|-----------|
| Tenant key in shared tables | Every table has a tenant ID; indexes lead with it | Cheapest, simplest schema migration | Easy to forget a filter; noisy neighbour on hot tables |
| Row-level security | Database enforces tenant filter from session context (for example PostgreSQL row-level security) | Filter cannot be forgotten in a query | Connection pooling must set tenant context safely; some engines lack it |
| Schema per tenant | One schema per tenant in a shared database | Easy per-tenant export and delete | Migration time grows with tenants; catalog limits |
| Database per tenant | Separate database or cluster per tenant | Strong isolation, per-tenant restore | Cost and fleet management; connection count |
| Key-value partition by tenant | Partition key begins with tenant ID (DynamoDB, Cosmos DB) | Scales horizontally, per-tenant IAM conditions possible | Hot-partition risk for big tenants; cross-tenant queries are hard |
| Object storage prefix or bucket per tenant | Prefix or container per tenant, policy scoped to it | Simple access policy, easy lifecycle | Bucket count limits if per-tenant buckets; verify quotas |

Guidance:

- **Put the tenant ID first** in primary keys and index prefixes. It gives locality per tenant and makes per-tenant moves and deletes cheap.
- **Enforce in depth.** Application filter plus database policy plus a test that tries to cross the boundary. Any one layer alone will fail eventually.
- **Plan for big tenants.** The largest tenant in a pool is often 100 times the median. Detect "whale" tenants early and move them to their own partition, database or cell.
- **Encryption keys.** Per-tenant keys (AWS KMS keys, Azure Key Vault keys) allow cryptographic deletion and customer-managed keys for regulated customers. The cost is more keys to manage and quota awareness; verify current key limits and pricing in provider documentation.
- **Delete and export.** Design tenant offboarding and data export from day one. In a pooled model it is the hardest operation; in silo it is trivial. Test it.
- Storage selection itself is covered in [Data Storage and Modeling](data-storage-and-modeling.md).

## Noisy neighbour and fairness

A shared resource without per-tenant limits is allocated to whoever asks loudest. Defences, from the edge inward:

| Layer | Control | Notes |
|-------|---------|-------|
| Edge and API gateway | Per-tenant rate limits and burst allowances (API Gateway usage plans, Azure API Management rate-limit-by-key) | First line; return 429 with a retry hint |
| Compute | Per-tenant concurrency caps, separate worker pools for large tenants | Use weighted fair queuing for background jobs |
| Queues | Per-tenant queues or tenant-aware partitioning, so one backlog does not starve others | Avoid one global FIFO |
| Database | Per-tenant connection limits, query timeouts, statement cost limits, read replicas for exports | Heavy reports should not run on the primary |
| Storage and egress | Per-tenant quotas | Alert at 80 percent of quota |
| Batch and export jobs | Scheduled off-peak, throttled, resumable | The classic cause of tenant-visible slowdowns |

See also [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md) for bulkheads and load shedding, and [Load Balancing](../03-scaling-and-reliability/load-balancing.md) for distribution behavior.

### Per-tenant limits

Set limits by tier (plan), not by guess. A workable shape:

| Limit | Why | Example approach |
|-------|-----|------------------|
| Requests per second and burst | Protects shared capacity | Token bucket per tenant per API; default per plan, override per contract |
| Concurrent requests or jobs | Protects workers and database | Hard cap with queueing above it |
| Payload and batch size | Protects memory and latency | Reject early with clear error |
| Storage and object count | Protects cost and listing performance | Soft warn, hard stop |
| Export and report frequency | Protects the primary database | Queue, one active per tenant |

Return clear errors (429 or 503 with a retry-after header) and show tenants their usage. Silent throttling generates support tickets; visible quotas generate upgrade conversations. Link limits to the rate-limiting design in [Rate Limiter](../05-reference-architectures/rate-limiter.md).

## Compliance and regulatory isolation

Some requirements push a tenant out of the pool regardless of cost:

| Driver | Typical need | Design response |
|--------|--------------|-----------------|
| Data residency | Data must stay in a country or region | Regional cell or regional silo; tenant router pins tenant to region; verify that backups, logs and support tooling also stay in region |
| Contractual isolation | Dedicated infrastructure or no co-tenancy | Silo in its own account or subscription |
| Customer-managed keys | Customer can revoke access by revoking the key | Per-tenant keys with customer-controlled key policy |
| Audit and evidence | Per-tenant access logs and retention | Tenant-tagged immutable logs, exportable per tenant |
| Sector rules (financial, health, public sector) | Specific controls and attestations | Treat as silo candidates; engage Security and Compliance early; do not assume pool is accepted |

Do not promise a regulator or customer more than you can demonstrate. "Logically separated" and "physically dedicated" are different claims; write down which one you make. Control details live in [Security Engineering](../01-engineering-practices/security-engineering.md) and [Security Architecture and Zero Trust](security-architecture-and-zero-trust.md).

## Account and subscription boundaries

For silo tenants on AWS or Azure, the account (AWS) or subscription (Azure) is the strongest practical boundary for permissions, quotas and billing. It also brings overhead: landing-zone automation, per-account baselines, cross-account networking. Automate the whole lifecycle (create, baseline, deploy, monitor, decommission) before selling silo; manual silo does not scale past a handful of tenants. See [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md).

## Worked example

A project-management SaaS with 4 000 small tenants, 40 mid-size tenants, and 3 enterprise tenants (one needs EU residency and customer-managed keys). Peak 1 200 requests per second.

1. **Model.** Tiered. Small and mid-size tenants in a pooled cell, enterprise tenants in separate silo cells; a tenant router maps tenant ID to cell.
2. **Data.** In the pool, PostgreSQL with tenant ID as the leading key and row-level security driven by a session setting that the data-access layer sets from the token. Attachments in object storage with a per-tenant prefix and policies scoped to it.
3. **Limits.** Gateway usage plans: free 10 requests per second, standard 50, enterprise 200 with negotiated overrides. Export jobs limited to one active per tenant, running on a replica.
4. **Noisy neighbour.** A mid-size tenant doing bulk imports is detected at 30 percent of pool write capacity; the playbook moves it to a dedicated database in the same cell within a day, because the router and data layer already support per-tenant connection strings.
5. **Compliance.** The EU enterprise tenant is deployed to an EU cell in its own account or subscription, with per-tenant keys that the customer controls. The tenant register records the requirement, owner and review date.
6. **Test.** A CI suite creates two tenants, then tries 40 cross-tenant read and write attempts through the API, queue consumers and export endpoints. Any success fails the build.

```diagram
title: Tiered multi-tenant layout
caption: Tenant router sends each tenant to the cell that matches its tier
stages: Edge and gateway ~ identity, per-tenant limits | Tenant router ~ tenant to cell map | Pooled cell ~ small and mid tenants | Silo cell EU ~ enterprise, own keys
band: Control plane onboards, bills and monitors every cell
```

## Trade-off table

| Dimension | Pool | Bridge | Silo |
|-----------|------|--------|------|
| Unit cost | Best | Medium | Worst |
| Isolation strength | Logical only | Mixed | Strongest |
| Failure blast radius | Widest | Medium | Narrowest |
| Release velocity | One deploy for all | Mostly one deploy | N deploys, version drift risk |
| Operational load | Lowest | Medium | Highest without automation |
| Compliance answer | Needs strong evidence | Moderate | Straightforward |

## Numbers to know

| Item | Value |
|------|-------|
| Skew in tenant size | Largest tenant is often 10 to 100 times the median; plan for it |
| Pool tenant count before cells help | Decide with load tests; many teams cap a cell at a few hundred to a few thousand tenants (TBD per product) |
| Cross-tenant test cases | At least one read and one write attempt per public interface |
| Quota alert threshold | 80 percent of tenant quota |
| Account or subscription limits | Verify current provider quotas before choosing account-per-tenant |
| Key per tenant | Verify per-region key quota and pricing before choosing |

## Anti-patterns

> **Anti-pattern:** Trusting a tenant ID passed in the request body or URL. Derive it from the authenticated token and compare any supplied value against it.

- **Filter by convention.** Tenant filter is a coding habit in every query, with no policy or test behind it.
- **One global queue.** A single backlog from one tenant delays everyone.
- **Silo without automation.** Hand-built customer environments that drift and cannot be patched at once.
- **No exit path.** Pool-only design with no way to move a tenant to its own database or cell.
- **Shared admin tools.** Support consoles with cross-tenant read access and no audit trail.
- **Cache poisoning across tenants.** Cache keys without a tenant component, so one tenant's response is served to another. See [Caching](../03-scaling-and-reliability/caching.md).
- **Limits invented in an incident.** Quotas first set during the outage they should have prevented.

## Review questions a Bar Raiser will ask

- Which isolation model is this, and what is the trigger that moves a tenant to a stronger one?
- Where does the tenant ID come from, and how do you know a client cannot forge it?
- Show me the test that proves tenant A cannot read tenant B through each interface, including background jobs and caches.
- What stops the largest tenant from degrading the median tenant? What are their limits today?
- Can a single tenant be exported, restored and deleted without touching others?
- What does the blast radius of a bad deploy look like in numbers of tenants?
- Which tenants have residency or key requirements, and do logs, backups and support tools respect them?
- How do you report cost and latency per tenant?

## Related pages

- [Compute Models, Containers and Serverless](compute-models-containers-and-serverless.md)
- [Architecture Styles](architecture-styles.md)
- [Data Storage and Modeling](data-storage-and-modeling.md)
- [Security Architecture and Zero Trust](security-architecture-and-zero-trust.md)
- [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md)
- [Rate Limiter](../05-reference-architectures/rate-limiter.md)
