---
title: Networking and Edge Design
labels: system-design, networking, dns, cdn, edge
status: draft
owner: TBD
---

Every request crosses a network before it reaches your code, and most latency, many outages and a large share of the security surface live there. This page covers how a request travels from a client to a service (DNS, CDN, edge, gateway, load balancer), how services reach each other and the internet privately, how to control outbound traffic, and how to set a latency budget that adds up. It comes up in the first design review of any internet-facing system, and again when someone proposes a new region, a new partner connection or a new cloud account.

> **Tenet:** Every network hop costs latency, money and a failure mode. Terminate, cache and decide as close to the user as is safe, and keep everything else off the public internet.

## In 60 seconds

- **Why it matters:** A 24-hour DNS record lifetime turned a regional incident into a full-day outage for some clients. Unrestricted outbound traffic also let a compromised build job call any host.
- **What you do:**
    1. Draw the request path from client to data, with a latency budget and timeout per hop.
    2. Keep services private; use private endpoints to reach managed services.
    3. Deny outbound traffic by default and allow only listed destinations.
    4. Put public endpoints behind a CDN or web firewall, with TLS 1.2 or higher.
    5. Keep failover DNS records at 60 seconds or less, and test failover twice a year.
- **Start with:** [Security Architecture and Zero Trust](security-architecture-and-zero-trust.md), to protect the paths you just drew.
- **Where it fits:** Use it when you draw the proposed design and "Cloud target" in the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a mobile API serves users on three continents from one region. Median latency is fine in the home region and 600 ms for users 12 000 km away, mostly TCP and TLS round trips. A DNS change with a 24 hour TTL is needed to fail over, so a regional incident lasts a full day for some clients. Service-to-service traffic leaves the cloud network through a NAT gateway to reach a managed service, adding a surprising data-processing bill. A compromised build job opens connections to an arbitrary external host, because outbound traffic is unrestricted. None of these is exotic; each is a missing line in the design.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Designs for internet-facing systems show the request path from client to data store (DNS, edge, gateway, load balancer, service) with the latency budget per hop and the timeout at each hop | Design review gate; diagram check |
| Must | Services that do not need public reachability have no public IP or public endpoint; access to managed services uses private connectivity (private endpoints or gateway endpoints) | Cloud configuration scan; detective guardrail |
| Must | Outbound traffic from workloads is deny-by-default with an allow-list of destinations or an egress proxy for production environments | Network policy review; firewall rule audit; flow-log analysis |
| Must | Public endpoints sit behind a managed edge (CDN or WAF and DDoS protection) and enforce TLS 1.2 or higher | Edge configuration scan; TLS scan in CI |
| Should | DNS records for failover use TTLs of 60 seconds or less where fast failover is a requirement, and failover is exercised at least twice a year | Game day record; DNS configuration check |

## Core concepts

- **Latency budget.** The end-to-end target (for example 300 ms p99) divided across hops so that the parts add up to the whole.
- **Edge.** Points of presence close to users that terminate connections, cache responses and filter traffic.
- **Layer 4 and layer 7.** L4 balancing routes connections by IP and port; L7 balancing inspects HTTP and routes by host, path, headers or cookies.
- **Private connectivity.** Reaching a service without crossing the public internet: private endpoints, VPN, dedicated circuits, or provider backbone peering.
- **Egress.** Outbound traffic from your network. It is a data-exfiltration channel and a cost line.
- **Anycast.** Many locations advertise the same IP; the network routes each client to the nearest. Used by CDNs, global load balancers and DNS providers.

## The request path

The flow below follows one request from the client to the data store, with a latency allowance, a timeout and a failure behavior at every hop; below the gateway there are no public addresses.

```flow
title: Request path from client to data
caption: Each hop has a latency allowance, a timeout and a failure behavior. Click a stage for details.
lanes: Internet | Edge | Private network
stage: Client
  lane: Internet
  icon: inbox
  purpose: The client resolves the name and sets up TLS.
stage: DNS
  lane: Internet
  icon: cloud
  purpose: Health-aware answers send the client to a healthy endpoint.
stage: CDN and WAF
  lane: Edge
  icon: shield
  purpose: Cache, filter malicious requests and terminate TLS at the edge.
stage: API gateway
  lane: Edge
  icon: flag
  purpose: Authenticate, throttle and route the request.
stage: Load balancer
  lane: Private network
  icon: tasks
  purpose: Spread layer 7 traffic across healthy services.
stage: Service and data
  lane: Private network
  icon: code
  purpose: Services and data stores sit in private subnets, with no public IPs below the gateway.
```

The table below names the AWS and Azure product for each hop.

| Hop | What it does | AWS | Azure |
|-----|--------------|-----|-------|
| DNS | Names to addresses, with routing policies | Route 53 | Azure DNS, Traffic Manager |
| CDN | Cache, terminate TLS, absorb load | CloudFront | Azure Front Door, Azure CDN |
| WAF and DDoS | Filter malicious requests, absorb floods | AWS WAF, Shield | Azure WAF, DDoS Protection |
| API gateway | AuthN, throttling, routing, versioning | API Gateway | API Management |
| Load balancer | Spread across healthy instances | ALB, NLB | Application Gateway, Load Balancer |
| Private link | Private access to services | VPC endpoints, PrivateLink | Private Endpoint, Private Link |

Load balancer algorithms, health checks and connection draining are covered in [Load Balancing](../03-scaling-and-reliability/load-balancing.md); this page does not repeat them.

## DNS design

DNS is a distributed, cached database, and it is the usual first step of failover.

- **TTL is a trade-off.** Short TTLs (30 to 60 seconds) speed failover and raise query volume; long TTLs (hours) reduce load and slow recovery. Choose per record: short for failover targets, long for static names. Remember that some resolvers and clients ignore low TTLs, so budget for slower convergence than the number suggests.
- **Health-aware routing.** Use health checks with weighted, latency-based or failover policies, so that an unhealthy endpoint is removed without a human.
- **Do not depend on DNS alone for fast failover.** Anycast edges, global load balancers or client-side retry across endpoints react faster than caches expire.
- **Own your zones.** Keep zone definitions in infrastructure as code with review; protect the registrar and DNS accounts with strong authentication, since DNS takeover is a full compromise of the brand.
- **Dangling records.** Delete DNS records pointing at released cloud resources; they enable subdomain takeover. Scan for them.
- **Split-horizon.** Use private zones for internal names; do not leak internal hostnames into public zones.

## CDN and edge

A CDN is the cheapest performance and resilience feature you can add. It shortens the TCP and TLS handshakes by terminating near the user, caches cacheable responses, and hides your origin.

| Use | Detail |
|-----|--------|
| Static content | Long cache lifetime with content-hashed file names; invalidation is rarely needed |
| Dynamic content | Short caching (seconds) for hot read endpoints can cut origin load by large factors; cache key must include everything that changes the response, including tenant and locale |
| Origin protection | Only the CDN can reach the origin (restrict by header secret, private connectivity or provider-managed origin access); direct origin access defeats WAF and DDoS controls |
| Compression and protocol | Brotli or gzip, HTTP/2 or HTTP/3 at the edge; origin can stay on HTTP/1.1 behind it |
| Edge compute | CloudFront Functions, Lambda@Edge, Azure Front Door rules or edge workers for redirects, header manipulation and lightweight auth; keep logic small and stateless |
| Error behavior | Serve stale content on origin error (stale-if-error) so the edge masks short outages |

Cache design and invalidation patterns are in [Caching](../03-scaling-and-reliability/caching.md). Never cache personalized or authenticated responses under a shared key.

## API gateway at the edge

A gateway centralizes cross-cutting concerns so every service does not implement them differently.

| Concern | Gateway role | Keep out of the gateway |
|---------|--------------|-------------------------|
| Authentication | Validate tokens, reject early | Business authorization decisions |
| Throttling | Per-client and per-tenant limits; see [Rate Limiter](../05-reference-architectures/rate-limiter.md) | Complex fairness logic |
| Routing and versioning | Path or header routing, canary splits | Orchestration of many services |
| Request validation | Schema checks, size limits | Domain validation |
| Observability | Request IDs, access logs, metrics | Business metrics |
| Transformation | Minimal header or format changes | Data aggregation (use a BFF) |

The gateway is on every request path, so it needs its own availability target, capacity plan and runbook. Contracts and versioning belong to [API Design](api-design.md).

## Layer 4 versus layer 7

| Aspect | L4 (network) | L7 (application) |
|--------|--------------|------------------|
| Routes by | IP, port, protocol | Host, path, header, cookie, method |
| TLS | Pass-through or terminate | Terminates and re-encrypts |
| Latency added | Lowest | Low, with more features |
| Use for | TCP and UDP services, extreme throughput, static IPs, non-HTTP protocols, PrivateLink backends | HTTP APIs, path routing, WAF integration, canary releases |
| Typical products | NLB, Azure Load Balancer | ALB, Application Gateway |

Default to L7 for HTTP and use L4 where you need static addresses, non-HTTP protocols or the lowest overhead. A common arrangement is L7 at the edge and L4 in front of private service endpoints.

## Private connectivity

| Need | Option | Notes |
|------|--------|-------|
| Reach a cloud-managed service without the internet | Gateway or interface endpoints (AWS), Private Endpoints (Azure) | Also removes NAT traffic charges for that service; verify current pricing |
| Expose your service to another account or tenant privately | PrivateLink (AWS), Private Link service (Azure) | One-directional; avoids address-range overlap issues |
| Connect networks in the cloud | VPC or VNet peering, transit gateway or virtual WAN | Plan non-overlapping address ranges up front; address space is hard to change later |
| Connect to a data centre or office | Site-to-site VPN, dedicated circuits (Direct Connect, ExpressRoute) | Circuits take weeks to provision and are a single point unless you build in redundancy |
| Reach partners | Private link where offered, otherwise mutual TLS plus IP allow-lists over the internet | Document the dependency and its failure behavior |

Address planning is a one-way door: choose non-overlapping ranges for every network you may ever connect, including other clouds and acquisitions, and reserve space. See [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md) and [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md).

## Egress control

Outbound traffic is how data leaves and how malware phones home. It is also how a surprise bill appears.

- **Deny by default, allow by destination.** Use a firewall or egress proxy (AWS Network Firewall, Azure Firewall, or a proxy fleet) with allow-lists by domain.
- **Prefer private paths to provider services.** Traffic to your own cloud's managed services should use private endpoints, not NAT and the internet.
- **Watch the NAT line.** NAT gateways and cross-zone or cross-region transfer are common hidden costs; check data-transfer pricing in current provider documentation and review the top talkers monthly.
- **Log flows.** Keep network flow logs for production; alert on new destinations and large outbound volumes.
- **Controlled build and package access.** Build systems pull dependencies from internal mirrors, not arbitrary internet hosts.
- **Plan for the allow-list.** Third-party callbacks and webhooks need egress rules too; maintain them as code.

## Latency budgets

Start from the customer-facing target and work backwards. Latency in a chain adds; tail latency adds worse than average.

| Component | Rough floor | Notes |
|-----------|-------------|-------|
| Same zone round trip | Sub-millisecond to about 1 ms | In-datacentre |
| Cross-zone, same region | About 1 to 2 ms | Repeated calls multiply |
| Cross-region, same continent | About 10 to 60 ms | Depends on distance |
| Cross-continent | About 100 to 200 ms | Limited by the speed of light in fibre |
| TLS 1.3 handshake | 1 round trip (plus TCP: 1) | Session resumption and HTTP/3 reduce it |
| DNS lookup (cold) | Tens of milliseconds | Cached after first use |

These are physics-level estimates, stable enough for planning; measure your real paths.

Method:

1. Set the user target, for example 400 ms p99 for a page API.
2. Allocate: edge and TLS 30 ms, gateway 10 ms, service 150 ms, data 100 ms, other 110 ms (headroom).
3. Set timeouts per hop smaller than the caller's budget, so a slow dependency fails before the caller's own deadline.
4. Verify with distributed traces and synthetic probes from the regions your users are in.

Timeout, retry and circuit-breaker behavior is in [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md).

## Worked example

A consumer app with users in North America, Europe and India; the API runs in one primary region plus a warm secondary; target 350 ms p99 for read APIs.

1. **DNS.** Latency-based routing with health checks; TTL 60 seconds on API names; failover exercised twice a year.
2. **Edge.** A CDN terminates TLS near users, caches product and catalog reads for 30 seconds with a key that includes locale, and shields the origin. Only the CDN can reach the origin.
3. **Gateway.** The API gateway validates tokens, applies per-client limits and rejects oversize payloads.
4. **Private paths.** Services run in private subnets; the database, object storage and secrets are reached through private endpoints. No service has a public IP.
5. **Egress.** Production egress goes through a firewall with a domain allow-list for the payment provider, email service and two partner APIs. Flow logs alert on any new destination.
6. **Budget.** Edge and TLS 40 ms, gateway 10 ms, service 120 ms, database 80 ms, headroom 100 ms. Timeouts: gateway to service 250 ms, service to database 120 ms.
7. **Result and check.** Cache hit ratio at the edge is 70 percent for catalog reads; probes from India show a p99 of 310 ms after the change versus 640 ms before, with the improvement mostly from edge TLS termination and caching (illustrative numbers; measure your own).

## Trade-off table

| Decision | Benefit | Cost |
|----------|---------|------|
| CDN in front of everything | Latency, origin protection, absorbs attacks | Cache correctness risk, extra config and cost |
| Short DNS TTLs | Faster failover | More queries, some clients ignore them |
| Private endpoints everywhere | Smaller attack surface, no NAT charges for those services | Endpoint cost per zone, more IaC to manage |
| Deny-by-default egress | Limits exfiltration | Friction for developers; allow-list upkeep |
| API gateway for all traffic | Uniform controls | Added hop, availability dependency |
| Multi-region active-active | Latency and resilience | Data consistency and cost; see [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md) |

## Numbers to know

| Item | Value |
|------|-------|
| Cross-zone round trip | About 1 to 2 ms |
| Cross-continent round trip | About 100 to 200 ms |
| TLS 1.3 handshake | 1 round trip |
| DNS TTL for failover records | 60 seconds or less; clients may exceed it |
| Minimum TLS version | 1.2, prefer 1.3 |
| Timeout hierarchy | Each downstream timeout shorter than its caller's |
| Egress, NAT and cross-region transfer prices | Verify against current provider documentation |

## Anti-patterns

> **Anti-pattern:** Public IPs on application servers "temporarily" for debugging. They become permanent and are found by scanners within hours.

- **Origin exposed.** CDN in front, but the origin still accepts traffic from anyone, so the WAF is bypassed.
- **24 hour TTL on a failover record.** Recovery limited by cache expiry.
- **Chatty hops.** Gateway to service to service to service on the critical path, each adding milliseconds and failure probability.
- **Everything through NAT.** Managed-service traffic leaving the private network and being billed per gigabyte.
- **Overlapping address ranges.** Discovered when connecting an acquisition or a second cloud.
- **Cache key missing a dimension.** One user's or tenant's response served to another.
- **Gateway as an integration engine.** Business orchestration and heavy transformation in gateway configuration that nobody can test.

## Review questions a Bar Raiser will ask

- Draw the request path with the latency budget and timeout at each hop. Do they add up?
- Which components have a public endpoint, and why does each need one?
- How does the origin reject traffic that did not come through the edge?
- What is the DNS TTL on the failover records, and when did you last exercise failover?
- What outbound destinations does production need, and what stops everything else?
- How do services reach managed services, and what is the data-transfer cost of that path?
- What IP address ranges are used, and do they overlap with any network we might connect?
- What happens to users when the gateway or CDN has an incident?

## Related pages

- [Load Balancing](../03-scaling-and-reliability/load-balancing.md)
- [Caching](../03-scaling-and-reliability/caching.md)
- [API Design](api-design.md)
- [Security Architecture and Zero Trust](security-architecture-and-zero-trust.md)
- [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
