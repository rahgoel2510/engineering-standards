---
title: Security Architecture and Zero Trust
labels: system-design, security, zero-trust, identity, encryption
status: draft
owner: TBD
---

Security architecture is the set of design decisions that make a system hard to attack and cheap to defend, made before the first line of code rather than after the first finding. This page covers identity-first design, zero trust, the split between authentication and authorization, secrets management, encryption, and how a design hands off to threat modelling. It is about architecture; day-to-day secure coding, scanning and vulnerability handling live in [Security Engineering](../01-engineering-practices/security-engineering.md), which this page links to rather than repeats.

> **Tenet:** Never trust a request because of where it came from. Trust it because of who is asking, what they are allowed to do, and the health of the thing asking, and verify each time.

## In 60 seconds

- **Why it matters:** An attacker phished one engineer and got inside the network. Every internal service trusted that network, and one shared database password opened customer data.
- **What you do:**
    1. Give every caller an authenticated identity; never trust network location alone.
    2. Check access in the service that owns the data, not only at the gateway.
    3. Use short-lived workload credentials; keep secrets in a managed secret store.
    4. Encrypt data in transit with TLS 1.2 or higher, and at rest.
    5. Threat-model any new trust boundary before you build.
- **Start with:** [Security Engineering](../01-engineering-practices/security-engineering.md), for day-to-day secure coding and scanning rules.
- **Where it fits:** Use it when you cover "Security and privacy" in the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a company protects its internal services with a strong perimeter. An attacker phishes one engineer, gets a foothold on a laptop inside the network, and finds that every internal service accepts any request from the internal range. A shared database password in a configuration file opens the customer database, and the same password works in staging and production. Nothing was bypassed; each control simply assumed the network was friendly. Zero trust is the design response: no implicit trust from network position, short-lived credentials, least privilege and continuous verification.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every service call, human or machine, carries an authenticated identity; network location alone never grants access | Design review; integration tests with unauthenticated calls; mesh or gateway policy audit |
| Must | Authorization is enforced by the owning service at the point of data access, with least privilege roles; the gateway authentication check is not the only check | Design review; authorization tests; IAM Access Analyzer or equivalent findings |
| Must | Credentials are short-lived and issued by workload identity (IAM roles, managed identities, federated tokens); long-lived static keys and shared passwords are not used for workloads | IAM credential report; secret scanning in CI; cloud configuration scan |
| Must | Secrets live in a managed secret store with rotation and access logging, never in source, images or environment files in the repository | Secret scanning in CI; secret store audit logs |
| Must | Data is encrypted in transit (TLS 1.2 or higher, mutual TLS between services handling sensitive data) and at rest with managed keys; data classification determines key ownership | Configuration scan; TLS scan; data classification register |
| Must | Every new system or significant change with a new trust boundary has a threat model reviewed before build, with mitigations traced to controls | Design review gate; threat model in the repository |
| Should | Administrative and break-glass access is time-bound, approved, recorded and alerted, with no standing production access for engineers | Access-review report; audit log alerts |

## Core concepts

- **Identity.** A verifiable subject: a person, a service, a device. Everything else (policy, audit, limits) hangs off it.
- **Authentication (authN).** Proving who or what you are. Output: a verified identity.
- **Authorization (authZ).** Deciding what that identity may do on this resource now. Output: allow or deny.
- **Trust boundary.** A line where data or control crosses between components with different privileges. Threats concentrate there.
- **Least privilege.** Grant only the permissions needed, only for as long as needed.
- **Blast radius.** What an attacker gets after compromising one component. Design to make it small.
- **Defence in depth.** Multiple independent controls so a single failure is not fatal.
- **Zero trust.** An architecture that assumes breach, verifies explicitly on every request, and grants least privilege access, regardless of network.

## Zero trust in practice

Zero trust is not a product. It is a set of design properties:

| Principle | Design consequence |
|-----------|-------------------|
| Verify explicitly | Authenticate and authorize every request with current context: identity, device or workload health, location, risk |
| Least privilege | Narrow roles per workload, just-in-time elevation for people, scoped tokens |
| Assume breach | Segment, encrypt internal traffic, log everything, limit lateral movement, rehearse containment |
| No implicit network trust | Same controls for internal and external callers; a VPN or private subnet is a layer, not an identity |

The flow below follows one request through an identity-first design, where each hop checks identity and policy and none trusts the network.

```flow
title: Identity-first request flow
caption: Each hop verifies identity and policy; none trusts the network. Click a stage for details.
lanes: Caller | Edge | Services and data
stage: User or device
  lane: Caller
  icon: people
  purpose: The caller authenticates strongly.
stage: Edge and gateway
  lane: Edge
  icon: shield
  purpose: Check the token and apply coarse policy.
stage: Service A
  lane: Services and data
  icon: code
  purpose: Use a workload identity and apply fine-grained authorization.
stage: Service B
  lane: Services and data
  icon: check
  purpose: Connect with mutual TLS and apply its own authorization.
stage: Data store
  lane: Services and data
  icon: doc
  purpose: Use a role scoped to the calling service.
```

A central identity provider, policy engine, audit log and secret store support every hop.

Practical building blocks:

| Need | AWS | Azure |
|------|-----|-------|
| Workforce identity and SSO | IAM Identity Center | Microsoft Entra ID |
| Customer identity | Amazon Cognito | Entra External ID (verify current product naming) |
| Workload identity | IAM roles, IRSA or EKS Pod Identity | Managed identities, workload identity federation |
| Policy on resources | IAM policies, resource policies, SCPs | Azure RBAC, Azure Policy, management groups |
| Service-to-service mTLS | Service mesh or VPC Lattice (AWS has announced end of support for App Mesh, so do not start new designs on it; verify against current AWS documentation) | Service mesh, Container Apps with mTLS options (verify) |
| Secrets | Secrets Manager, Parameter Store | Key Vault |
| Key management | KMS, CloudHSM | Key Vault, Managed HSM |
| Audit | CloudTrail | Azure Activity Log, Entra audit logs |

Product names and capabilities change; verify against current provider documentation before committing a design to one.

## Authentication versus authorization patterns

Mixing them up is the most common source of broken access control. Authentication answers "who are you"; authorization answers "may you do this to that".

### Authentication patterns

| Pattern | Use for | Notes |
|---------|---------|-------|
| OpenID Connect with an identity provider | Humans (workforce and customers) | Use authorization code flow with PKCE for browsers and mobile; never implicit flow |
| OAuth 2.0 client credentials | Machine-to-machine across trust domains | Short-lived tokens, scoped, rotating client secrets or private key JWT |
| Workload identity federation | Services in cloud, CI jobs | No static key: the platform vouches for the workload |
| Mutual TLS | Service-to-service, partners | Certificates from an internal CA with automated rotation |
| Signed requests | Webhooks, partner callbacks | Verify signature and timestamp; reject replays |
| Multi-factor and phishing-resistant factors | Administrators and privileged roles | Prefer hardware-backed or passkey factors |

Validate tokens fully: signature, issuer, audience, expiry and, where relevant, the token's intended scope. A token valid for one service must not be accepted by another (audience check).

### Authorization patterns

| Pattern | Strengths | Weaknesses | Use when |
|---------|-----------|-----------|----------|
| Role-based (RBAC) | Simple, auditable | Role explosion, coarse | Stable job functions, admin planes |
| Attribute-based (ABAC) | Contextual, fine-grained (department, tenant, sensitivity) | Harder to reason about and test | Rules depend on resource and request attributes |
| Relationship-based (ReBAC) | Natural for sharing and hierarchy (owner, member, viewer) | Needs a graph store and consistency thinking | Documents, workspaces, folders |
| Policy as code with a decision point | One language, testable, versioned | Another component to run and secure | Many services share rules; see Cedar, OPA (verify fit) |
| Scoped tokens | Limits what the caller can do even if stolen | Token size, revocation | API access delegated to third parties |

Rules of thumb:

- **Authorize in the owning service.** The gateway can reject obviously bad tokens, but the service that owns the data decides whether this caller may read this record. Otherwise a single bypass of the gateway exposes everything.
- **Deny by default.** Missing policy means no access.
- **Check object-level access.** The commonest vulnerability class is a valid user requesting another user's object by ID. Every read and write checks ownership or relationship.
- **Separate roles for separate duties.** Deployers cannot read production data; operators cannot approve their own access.
- **Make decisions explainable.** Log the identity, action, resource and reason for every deny and sensitive allow.
- In multi-tenant systems tenant identity comes from the token; see [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md).

## Secrets

A secret is any credential whose disclosure changes who can do what: passwords, API keys, tokens, private keys, connection strings.

| Practice | Why |
|----------|-----|
| Prefer no secret at all: use workload identity | The best secret is the one that does not exist |
| Central managed store with access policy and audit | Know who read what, when |
| Rotation on a schedule and on suspicion | Limits exposure window; design applications to reload without redeploy |
| Per-environment, per-service secrets | A leak in staging must not open production |
| Inject at runtime, not at build | Images and repositories are widely copied |
| Scan commits and images | Catch the leaks that still happen; revoke first, clean history second |
| Break-glass procedure | Documented, tested, alarmed |

Dynamic secrets (short-lived database credentials minted per session) beat rotating static ones where the platform supports them.

## Encryption

| Layer | Standard approach | Notes |
|-------|-------------------|-------|
| In transit, external | TLS 1.2 minimum, 1.3 preferred, HSTS, strong cipher suites | Managed certificates with automatic renewal |
| In transit, internal | TLS everywhere; mTLS for sensitive paths | Do not exempt "internal" traffic |
| At rest | Provider-managed encryption on all stores and backups by default | Cheap and easy; turn it on everywhere |
| Application-level / field-level | Encrypt specific sensitive fields before storage | For data that even database administrators should not read |
| Key management | Customer-managed keys in KMS or Key Vault with rotation and separation of duties | Per-tenant keys where contracts require; see [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md) |
| Hashing | Slow, salted password hashing (Argon2id, bcrypt, scrypt) | Never reversible encryption for passwords |

Be precise in claims: provider-managed encryption at rest protects against stolen media, not against an over-privileged identity or an application bug. Authorization is still the main control. Classify data (public, internal, confidential, restricted) and let the class decide key ownership, retention and where it may flow.

## Threat modelling hand-off

Architecture produces the diagram; threat modelling interrogates it. The hand-off is a defined step, not a hope.

1. **Inputs from the design.** A data flow diagram showing actors, components, data stores, trust boundaries and data classification. The [Design Review Process](../06-architecture-governance/design-review-process.md) requires the diagram.
2. **Method.** STRIDE per element or per trust-boundary crossing: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege. Add abuse cases for money, data export and admin functions.
3. **Output.** A table of threats with likelihood, impact, mitigation, owner and the control or test that proves the mitigation.
4. **Trace to controls.** Each mitigation names a standard, a pattern from this page, or a backlog item.
5. **Gate.** Unmitigated high-risk threats block build or need a recorded risk acceptance by the right authority (see [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)).
6. **Re-run.** When a trust boundary, data class or external integration changes.

Process detail, tooling and the vulnerability response cycle sit in [Security Engineering](../01-engineering-practices/security-engineering.md).

## Worked example

A customer-facing document-sharing API with an internal admin console and a partner integration.

1. **Identity.** Customers sign in through OIDC with MFA available; employees through workforce SSO with phishing-resistant MFA and no standing production access; services use workload identity.
2. **Edge.** The gateway validates tokens (signature, issuer, audience, expiry) and applies limits; it does not decide document access.
3. **Authorization.** The document service checks relationship-based access (owner, editor, viewer) on every request and denies by default. Policy is code, unit tested, with a test that tries 30 cross-user object IDs.
4. **Service to service.** The document service calls the conversion service with a short-lived token scoped to one action, over mTLS. The conversion role can read only the staging bucket.
5. **Partner.** The partner uses client credentials with a private-key JWT, scope limited to read-only metadata, and callbacks are signed and replay-protected.
6. **Secrets and keys.** No static cloud keys; database credentials issued dynamically with a 1 hour lifetime; customer content encrypted with per-customer keys on request for enterprise plans.
7. **Threat model.** STRIDE run on the data flow diagram; the top threats (object-ID guessing, partner token theft, admin abuse) each map to a test or control. Admin actions require time-boxed elevation with a ticket and are alerted.
8. **Containment drill.** A game day revokes a compromised service role and verifies that the blast radius is one bucket and logs show the access.

## Trade-off table

| Decision | Benefit | Cost |
|----------|---------|------|
| mTLS everywhere | Strong service identity, encrypted internal traffic | Certificate lifecycle, debugging complexity |
| Fine-grained authZ in each service | Small blast radius | Duplicate logic unless a shared library or policy engine is used |
| Central policy decision point | One consistent, testable policy | Latency, availability dependency; cache decisions carefully |
| Short-lived credentials | Smaller theft window | Refresh logic, clock and outage handling |
| Customer-managed keys | Customer control, cryptographic deletion | Key quota and availability dependency, cost |
| Just-in-time admin access | No standing privilege | Slower emergency response unless break-glass is practiced |

## Numbers to know

| Item | Value |
|------|-------|
| Minimum TLS version | 1.2; prefer 1.3 |
| Token lifetime for access tokens | Minutes (commonly 5 to 60); refresh tokens longer; set per risk |
| Workload credential lifetime | Hours or less from the platform; verify provider defaults |
| Secret rotation | Per policy (TBD, owner Security); automate so it is routine |
| Admin elevation window | Hours, not days |
| Cross-user object test | At least one per endpoint that takes an object ID |
| Encryption claims | Verify against current provider documentation; features and defaults change |

## Anti-patterns

> **Anti-pattern:** Treating the VPN or private subnet as authentication. Anything inside is trusted, so one foothold becomes full access.

- **Gateway-only authorization.** Services behind it accept any call that arrives.
- **Shared service accounts.** One credential for many workloads, so audit and revocation are meaningless.
- **Long-lived access keys** in CI variables, laptops and wikis.
- **Same secret everywhere.** One password across environments and services.
- **Roll your own cryptography** or token formats.
- **Encryption as the answer.** Turning on encryption at rest and ignoring access control.
- **Threat model after launch.** A diagram updated once for the audit and never again.
- **Admin by default.** Broad roles granted "to unblock" and never removed.

## Review questions a Bar Raiser will ask

- What identity does each caller present, and how is it verified at each hop?
- Where is authorization decided for a record, and what happens if the gateway is bypassed?
- Show the test that fetches another user's object by ID.
- Which credentials are long-lived, why, and what is the rotation and revocation plan?
- Where do secrets live, who can read them, and how would you know if one leaked?
- What is encrypted in transit and at rest, with whose keys, and what does that not protect against?
- Where are the trust boundaries, and where is the threat model stored?
- If this service is compromised, what can the attacker reach, and how do you contain it?

## Related pages

- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Networking and Edge Design](networking-and-edge-design.md)
- [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md)
- [API Design](api-design.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md)
