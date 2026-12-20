---
title: Security Engineering
labels: security, appsec, supply-chain, engineering-practices
order: 4
status: draft
owner: TBD
---

Security is a property of how software is designed, built and operated, not a review at the end. This page sets the engineering-level practices that every team owns: threat modeling at design time, least-privilege identity, secrets handling, dependency and supply chain hygiene, and a fixed remediation clock for vulnerabilities. Cloud-account-level controls such as SCPs and detective rules live in the AWS enforcement section and are referenced here as the verification mechanism.

> **Tenet:** Security is a shared responsibility with a single accountable owner per service; we prevent by default, detect everything else, and fix on a clock.

## In 60 seconds

- **Why it matters:** One committed access key with broad permissions can expose a customer data bucket. Layered controls mean one mistake is not enough.
- **What you do:**
    1. Threat model every new service before you build it.
    2. Use IAM roles and single sign-on (SSO); keep no long-lived keys in code.
    3. Store secrets in a managed store and rotate them every 90 days or less.
    4. Grant least privilege: no wildcard action on a wildcard resource.
    5. Fix critical vulnerabilities within 7 days and high ones within 30.
- **Start with:** [Preventive Guardrails (SCPs and IAM)](../04-aws-cloud-enforcement/preventive-guardrails.md), which enforces these rules in the cloud account.

## Why this matters

A developer commits an access key to a private repository "just for testing". A bot finds it within minutes of the repo being mirrored to a less-protected system; the key has broad S3 permissions and is used to read a customer export bucket. The root causes are layered: a long-lived credential existed at all, it had far more permission than its use required, and no scanner blocked the commit. Each layer is a control we require so that one human mistake is not enough.

## The standard

| Level | Statement | Verified by |
|---|---|---|
| Must | Every new service or material change to trust boundaries has a threat model (STRIDE or equivalent) reviewed before build. | Design review gate; threat model linked in design doc |
| Must | No long-lived credentials in code, config or CI. Workloads use IAM roles; CI uses OIDC federation; humans use SSO with MFA. | Secret scanning in CI and pre-receive; IAM Access Analyzer; AWS Config rule for IAM user access keys |
| Must | Secrets are stored in a managed secret store (AWS Secrets Manager or SSM Parameter Store SecureString), rotated at 90 days or less, and never logged. | Config rule on rotation; log redaction tests; secret scan |
| Must | IAM policies follow least privilege: no wildcard action on wildcard resource, no `iam:PassRole` on `*`. Policies are reviewed by a qualified reviewer. | IAM Access Analyzer policy validation in CI; SCP deny rules |
| Must | Data is encrypted in transit (TLS 1.2 or higher) and at rest with KMS keys. Data stores holding customer data or personal data (PII) must use customer-managed keys; AWS-managed keys are acceptable for other data. Data classification determines the key policy. | Config rules for S3, EBS, RDS encryption; TLS policy checks on load balancers |
| Must | Dependencies are scanned on every build; critical and high vulnerabilities are remediated within the SLA below. | SCA tool gate in CI; vulnerability dashboard |
| Should | Builds produce a software bill of materials (SBOM) and signed artifacts; production accepts only signed images from the trusted registry. | Pipeline output; admission policy or ECS/EKS image policy |
| Must | All inputs crossing a trust boundary are validated at the boundary; authorization is checked on every request server-side. | Code review checklist for API paths; DAST and authorization tests |
| Must | Security-relevant events (authentication, authorization failure, privilege change, data export) are logged to a tamper-resistant central store retained for TBD days per policy. | Org CloudTrail and log archive account; Config rule for log integrity |
| Should | Teams practice a security incident drill (for example a leaked-credential scenario) at least annually. | Drill record in the team's operational review |

## How it works

Security controls are layered so that one human mistake is not enough; the gates below show where each control sits from design to production, including identity and access management (IAM) checks, software composition analysis (SCA) and the software bill of materials (SBOM).

```gates
title: Security gates from design to production
caption: Every layer is shown pending because this is the standard path, not a run. A critical or high finding stops the change until it is fixed within the SLA.
gate: Threat model | pending | Reviewed before build for every new service or change to trust boundaries.
gate: Secret scan | pending | Scans block commits that contain long-lived credentials.
gate: IAM policy check | pending | Access Analyzer validates least privilege in CI; no wildcard action on a wildcard resource.
gate: Dependency scan | pending | SCA runs on every build; critical and high findings are fixed within the SLA below.
gate: Signed artifact | pending | The build produces an SBOM and a signed artifact; production accepts only signed images.
gate: Runtime checks | pending | Encryption policy, authorization tests and central security logging verify the deployed service.
outcome: One missed control is caught by the next layer.
```

The rest of this section covers each layer in turn.

### Threat modeling

Run the model at design time with the people who understand the data flows. Four questions: what are we building, what can go wrong, what are we going to do about it, did we do a good job. Draw a data-flow diagram, mark trust boundaries, and apply STRIDE to each flow.

```diagram
caption: Untrusted | Trust boundary: spoofing? tampering? | authN/authZ
stages: Browser ~ TLS | ALB + WAF | API service | Orders DB
cols: API service to S3 export bucket | API service to Payments API (3rd party) | Secret in Secrets Manager
```

| STRIDE | Example threat | Typical mitigation |
|---|---|---|
| Spoofing | Forged token | Validate signature, issuer, audience, expiry |
| Tampering | Modified request body | TLS, input validation, signed payloads |
| Repudiation | No proof who deleted data | Audit logging with identity |
| Information disclosure | Verbose errors, public bucket | Generic errors, S3 Block Public Access |
| Denial of service | Unbounded request cost | Rate limits, quotas, WAF |
| Elevation of privilege | Broken object-level authorization | Authorization on every object access, tests |

Outcomes are tracked as actions with owners. A threat accepted rather than mitigated needs a named accountable owner and goes through the exceptions process.

### Identity and least privilege

Start with no access and add. Prefer many narrow roles over one broad role. Use permission boundaries and SCPs as a ceiling, then workload roles as the floor.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["s3:GetObject", "s3:PutObject"],
    "Resource": "arn:aws:s3:::orders-exports-prod/${aws:PrincipalTag/tenant}/*",
    "Condition": { "Bool": { "aws:SecureTransport": "true" } }
  }]
}
```

Run IAM Access Analyzer in CI to flag public or cross-account access and unused permissions; review unused-access findings quarterly and remove permissions unused for 90 days.

### Secrets

```python
# Good: fetch at startup, cache with TTL, never log the value
import boto3, time
_client = boto3.client("secretsmanager")
_cache = {}
def get_secret(name, ttl=300):
    hit = _cache.get(name)
    if hit and time.time() - hit[1] < ttl:
        return hit[0]
    value = _client.get_secret_value(SecretId=name)["SecretString"]
    _cache[name] = (value, time.time())
    return value
```

Rotate automatically. If rotation is hard (a third-party key), document the manual procedure, schedule it, and treat a missed rotation as an alarm.

### Dependency and supply chain

Pin versions with lockfiles, pull from a controlled internal registry or proxy, and scan on every build and nightly (new CVEs appear against old code). Remediation clock, from the time a finding is detected:

| Severity | Remediate within | If not possible |
|---|---|---|
| Critical, exploitable or in a reachable path | 7 days | Mitigate (WAF rule, disable feature) within 48 hours, then exception |
| High | 30 days | Exception with compensating control |
| Medium | 90 days | Track in debt register |
| Low | Best effort | None |

Typosquatting and dependency confusion are real: use scoped or namespaced packages, block public registry resolution for internal names, and require review for new direct dependencies (license, maintenance, transitive count). Build in an isolated, ephemeral environment with minimal network access; sign the artifact and verify the signature at deploy.

### Application security basics

Validate input by allow-list at the boundary and encode output by context. Use parameterized queries. Enforce object-level authorization: the most common serious API flaw is allowing user A to fetch user B's object by changing an ID. Apply rate limits and size limits. Do not roll your own cryptography or session handling.

## Trade-offs and decisions

| Decision | Option A | Option B | Guidance |
|---|---|---|---|
| Secret store | Secrets Manager (rotation built in, higher cost) | SSM SecureString (cheaper, rotation DIY) | Secrets Manager for credentials needing rotation; SSM for configuration-grade secrets |
| Encryption keys | AWS-managed keys | Customer-managed KMS keys | CMK is required for customer data and personal data, and also when you need key policy control, cross-account use, or auditability; AWS-managed keys are fine for other data |
| SAST/SCA gate | Block on high | Warn only | Block on critical and high from day one for new code; warn for existing findings while a baseline is burned down |
| Pen test | Annual external | Continuous bug bounty | Internet-facing or regulated systems: annual external at minimum; scope TBD |

## Anti-patterns

> **Anti-pattern:** Security by review gate only. A central team approves designs but teams can bypass the pipeline, so approvals do not reflect what runs. Enforce with SCPs and Config rules, not memos.

- **Shared admin roles** used by humans and automation.
- **`Action: *`** policies "to unblock the launch" that are never tightened.
- **Secrets in environment variables baked into images** or committed `.env` files.
- **Scanner fatigue**: thousands of unprioritized findings. Prioritize by exploitability and exposure.
- **Disabling a failing security check** instead of fixing or excepting it.
- **Logging request bodies** that include tokens or personal data.

## Worked example

A team exposes a file-export endpoint. In threat modeling they find: (1) object-level authorization risk on the export ID, (2) a pre-signed URL that remains valid for 24 hours and is shareable, (3) a worker role with `s3:*` on all buckets. Decisions: authorize export IDs against the requesting tenant in code and add a test that attempts cross-tenant access; reduce pre-signed URL expiry to 5 minutes and bind to the requesting identity where possible; scope the worker role to the one prefix. Verification: an integration test for cross-tenant denial, IAM Access Analyzer clean in CI, and a Config rule for S3 Block Public Access. The cost was about two engineer-days before build, instead of an incident after launch.

## Review questions a Bar Raiser will ask

- Show me the threat model. Which threat did you decide not to mitigate, and who owns that risk?
- Where do credentials live, how are they rotated, and what is the blast radius if one leaks?
- Which of your IAM policies contain wildcards, and why?
- What is your oldest open critical or high vulnerability, and what is the plan?
- How do you know the artifact running in production is the one your pipeline built?
- How would you detect and respond to a leaked credential in the next 15 minutes?

## Related pages

- [Code Quality and Review](code-quality-and-review.md)
- [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md)
- [Observability and SLOs](observability-and-slos.md)
- [Preventive Guardrails (SCPs and IAM)](../04-aws-cloud-enforcement/preventive-guardrails.md)
- [Detective Guardrails and Findings SLAs](../04-aws-cloud-enforcement/detective-guardrails.md)
- [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md)
- [Cloud Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md)
