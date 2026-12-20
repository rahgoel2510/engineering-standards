---
title: Account Strategy and Landing Zone
labels: aws, accounts, landing-zone, identity
status: draft
owner: TBD
---

An AWS account is the strongest isolation boundary AWS offers for blast radius, IAM, quotas, billing and compliance scope. The landing zone is the pre-built, governed set of accounts, networking, logging and identity that every team inherits on day one. This page defines the organization structure, how accounts are vended, and how humans and machines authenticate. Read it before requesting an account or designing multi-environment infrastructure.

> **Tenet:** Accounts are cheap and blast radius is expensive. Default to one account per workload per environment, and let the platform vend them in minutes.

## In 60 seconds

- **Why it matters:** With production and staging in one account, a load test used up shared limits and a test script deleted production data. Separate accounts turn "be careful" into "cannot".
- **What you do:**
    1. Create accounts only through the account vending pipeline, never by hand.
    2. Give each workload its own account per environment; production never shares.
    3. Use single sign-on with multi-factor login; create no identity and access management (IAM) users.
    4. Record owner team, cost center and data classification before the first deploy.
    5. Let pipelines use short-lived federated roles, never stored keys.
- **Where it fits:** Request the account first, at EWP design and build; it applies now to new AWS work, and a migrated workload needs a vended account before its first deploy (see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)).
- **Start with:** [Preventive Guardrails (SCPs and IAM)](preventive-guardrails.md): the rules attached to the accounts you just created.

## Why this matters

A team runs production and staging in one account to save effort. A staging load test exhausts the regional Lambda concurrency quota and a Glue job role with `s3:*` is reused by a test script that deletes a production bucket prefix. Neither is malicious; both are inevitable when isolation is by convention. With separate accounts, the quota is separate, the role cannot see the bucket, and an SCP on the production OU would have blocked the delete of versioned data anyway. Account boundaries convert "be careful" into "cannot".

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | All AWS accounts belong to the single Cubic AWS Organization and sit in an OU defined on this page. No standalone accounts. | AWS Config organization aggregator plus weekly Organizations inventory job comparing accounts to the account registry |
| Must | Production and non-production workloads run in separate accounts. A workload never shares an account with another workload in production. | Account vending pipeline enforces one workload per account; quarterly registry audit |
| Must | Accounts are created only through the account vending pipeline (Control Tower Account Factory for Terraform or equivalent) with baseline stacks applied. | SCP denying `organizations:CreateAccount` to all principals except the vending role |
| Must | A dedicated Log Archive account holds immutable CloudTrail, Config and VPC Flow Log copies; no workload principal has write access beyond service delivery. | S3 bucket policy plus Object Lock in compliance mode; Config rule `s3-bucket-versioning-enabled` and Object Lock check in the Audit account |
| Must | A dedicated Audit (Security Tooling) account is the delegated administrator for Security Hub, GuardDuty, Config aggregator, IAM Access Analyzer and Inspector. | Organizations delegated-administrator list checked in CI of the landing-zone repo |
| Must | Humans sign in through IAM Identity Center with the corporate IdP and MFA. No IAM users with console passwords. | Config rule `iam-user-no-policies-check`, Security Hub control IAM.2 and a daily check that `iam:ListUsers` returns only approved break-glass users |
| Must | Every account has a named owner team, a cost center and a data classification recorded in the account registry before first workload deploy. | Vending pipeline requires these inputs and writes them as account tags |
| Must | Break-glass access exists for the management account and each OU, is stored offline, MFA-protected, tested quarterly, and every use pages Security. | EventBridge rule on break-glass role assumption plus quarterly test record |
| Should | Each workload uses at most one account per environment plus a dedicated shared-services or data account when data is shared across workloads. | Architecture review gate (see [Well-Architected Reviews](well-architected-reviews.md)) |
| Must | Closing an account moves it to the Suspended OU first, with a deny-all SCP, for 90 days before closure. | SCP on Suspended OU; vending pipeline decommission workflow |

## How it works

### Organization and OU structure

The management account runs Organizations, Control Tower and billing only. No workloads, no engineers, no long-lived users. OUs exist to attach SCPs and to group accounts by trust level, not to mirror the org chart.

```diagram
title: Root (Cubic AWS Organization)
band: Management account (billing, Organizations, Control Tower; TBD account ID)
band: OU: Security
cols: Log Archive account (immutable logs; TBD account ID) | Audit account (Security Hub, GuardDuty, Config admin; TBD account ID) | Security Tooling account, optional (scanners, forensics; TBD account ID)
band: OU: Infrastructure
cols: Network account (Transit Gateway, central egress, Route 53 resolver, TBD) | Shared Services account (artifact repos, CI runners, AMI builds, TBD) | Identity account, optional (delegated Identity Center admin, TBD)
band: OU: Workloads
cols: OU: Prod - team-workload-prod (one per workload) | OU: NonProd - team-workload-dev and team-workload-stage
band: OU: Sandbox
cols: engineer-or-team-sandbox (budget-capped, auto-nuked, no connectivity to Prod)
band: OU: Suspended
cols: Closed or compromised accounts (deny-all SCP)
band: OU: Exceptions (TBD; used only per the Cloud Exceptions Process)
```

Sandbox accounts have a hard monthly budget (TBD default, suggested USD 200) with an automated action that applies a deny SCP when 100 percent is reached, and an account-nuke job (for example aws-nuke) runs weekly. Sandbox has no network path to any other OU and no production data, ever.

### What Control Tower gives you and what it does not

| Capability | Control Tower provides | Cubic adds |
|------------|------------------------|-----------|
| Landing zone | Management, Log Archive, Audit accounts; baseline OUs | Network and Shared Services accounts, custom OUs |
| Guardrails | Mandatory, strongly recommended and elective controls (SCP, Config, proactive) | Custom SCPs from [Preventive Guardrails](preventive-guardrails.md), custom conformance packs |
| Account vending | Account Factory, Customizations (CfCT/AFT) | Registry write, tagging, budget, baseline VPC, SSO assignments |
| Drift | Landing zone and OU drift detection | Weekly drift report to the platform team, auto-ticket |
| Identity | Identity Center integration | Permission sets and group-to-account mapping as code |

Control Tower is a floor, not a ceiling. Treat its guardrails as the minimum, version custom SCPs in Git, and apply them through the same pipeline.

### Account vending

1. Team opens a request in the account registry repo (pull request) with owner, cost center, data classification, environment and workload name.
2. Pipeline validates naming (`<team>-<workload>-<env>`), uniqueness and required fields.
3. Account Factory for Terraform creates the account in the correct OU.
4. Customizations apply: account alias, IAM password policy, S3 Block Public Access (account level), EBS default encryption, IMDSv2 default, Security Hub and GuardDuty enrollment, Config recorder, baseline VPC from the shared module, budget and anomaly monitor, tag defaults.
5. Identity Center assignments are created for the owner group with the `Developer` permission set (non-prod) or `ReadOnly` plus pipeline role only (prod).
6. Target elapsed time: under 30 minutes, no human in the loop after PR approval.

### Identity: humans and machines

| Principal | Mechanism | Session limit | Notes |
|-----------|-----------|---------------|-------|
| Engineer (console, CLI) | Identity Center permission set, IdP group | 4 h default, 1 h for Admin sets | `aws sso login`; no static keys |
| CI/CD pipeline | OIDC federation to an IAM role (GitHub Actions, GitLab, or CodeBuild native) | 1 h | Trust policy pins repo and branch or environment |
| Workload runtime | IAM role for ECS task, EKS IRSA or Pod Identity, Lambda execution role, EC2 instance profile | Automatic | One role per service |
| Cross-account | `sts:AssumeRole` with external ID where a third party is involved | 1 h | Trust names the exact role ARN, never account root |
| Break-glass | IAM user or role in management account, hardware MFA | 1 h | Alarmed on use |

Example OIDC trust policy for a deploy role that only the `main` branch of one repository can assume:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Federated": "arn:aws:iam::TBD-ACCOUNT-ID:oidc-provider/token.actions.githubusercontent.com"},
    "Action": "sts:AssumeRoleWithWebIdentity",
    "Condition": {
      "StringEquals": {
        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
        "token.actions.githubusercontent.com:sub": "repo:TBD-ORG/TBD-REPO:ref:refs/heads/main"
      }
    }
  }]
}
```

## Trade-offs and decisions

The cards below compare the five ways to divide accounts, with the first as the default.

```compare
title: How to divide AWS accounts
caption: One account per workload per environment is the default; the others fit narrower cases. The strengths line says when to use an option and the limits line says when to avoid it and what it costs.
option: One account per workload per environment (default) | Strong isolation and clean cost attribution. | Use when: almost always | Avoid when: tiny tools with no data and no prod impact; cost is low per account and vending automation amortizes the overhead
option: One account per team, environments by VPC | Cheap, with the blast radius spanning environments. | Use when: never for prod; tolerable for sandbox | Avoid when: anything with production data
option: Shared data account across workloads | One home for shared datasets. | Use when: data lake, central analytics, cross-workload datasets | Avoid when: operational datastores owned by one service; cost is cross-account access policy complexity
option: Separate account per tenant | Hard isolation per tenant. | Use when: regulated tenants needing hard isolation | Avoid when: thousands of small tenants; cost is account quota and vending load
option: Multiple AWS Organizations | A fully separate organization. | Use when: acquired company with regulatory separation, with an exit plan | Avoid when: for convenience; cost is a duplicated landing zone and no shared SCPs
```

Splitting accounts is a two-way door while data is small; merging resources across accounts later is closer to a one-way door. See [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Anti-patterns

> **Anti-pattern:** Running workloads in the management account. SCPs do not apply to it, so every guardrail is bypassed.

- A "shared dev/prod" account because quotas or approvals were slow. Fix the vending pipeline, not the boundary.
- Long-lived IAM user keys in CI "temporarily". Temporary keys become permanent; use OIDC.
- OUs per team. Team reorganizations then require SCP and account moves; group by trust level instead.
- Hand-created accounts via console invitation. They miss the baseline and the registry.
- Sandbox accounts with VPN or peering into Prod "for testing".

## Worked example

A payments team (workload `payments-ledger`) needs three environments. They open a registry PR listing `payments-ledger-dev`, `-stage` and `-prod`, data classification `confidential` for prod. The pipeline creates dev and stage in OU Workloads/NonProd and prod in Workloads/Prod. Prod inherits the stricter SCP set (no instance types outside the approved list, deny disabling backups, deny deleting KMS keys). The team's group receives `Developer` in dev and stage, and only `ReadOnly` in prod. Deployments reach prod through the OIDC deploy role from the `main` branch pipeline. Total engineer effort: one pull request and about 25 minutes of waiting.

## Review questions a Bar Raiser will ask

- Which OU does this account live in, and which SCPs apply there?
- What happens to this design if one account is fully compromised?
- How does an engineer get production access at 3 a.m., and who is told?
- Where is the account's owner, cost center and data classification recorded, and who audits it?
- Why does this workload need to share an account with anything else?
- How do we decommission this account when the workload ends?

## Related pages

- [Preventive Guardrails (SCPs and IAM)](preventive-guardrails.md)
- [Detective Guardrails and Findings SLAs](detective-guardrails.md)
- [Security and Network Baselines](security-and-network-baselines.md)
- [Tagging and Cost Governance](tagging-and-cost-governance.md)
- [Cloud Exceptions Process](exceptions-process.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
