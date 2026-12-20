---
title: Preventive Guardrails (SCPs and IAM)
labels: aws, scp, iam, guardrails
status: draft
owner: TBD
---

Preventive guardrails make a class of mistake impossible rather than merely discouraged. In AWS they come in two forms: Service Control Policies (SCPs), which set the maximum permissions for every principal in an account or OU, and IAM constructs (permission boundaries, role design, session limits) which constrain what teams can grant themselves. This page gives the SCP baseline, the IAM standards, and the operating rules for changing them safely.

> **Tenet:** An SCP is a one-way door for every team beneath it. Write it narrowly, test it in a canary OU, and never let an engineer discover it in production at 2 a.m.

## In 60 seconds

- **Why it matters:** A stolen admin role can switch off logging and launch servers in far-off Regions within minutes. A service control policy (SCP) makes those moves impossible.
- **What you do:**
    1. Attach the baseline SCPs to every non-management organizational unit (OU).
    2. Limit use to approved Regions, with exemptions for global services.
    3. Deny turning off logging, security services or S3 Block Public Access.
    4. Give team-made roles the team permission boundary; allow no user access keys.
    5. Change SCPs by pull request: canary OU, 7-day soak, two reviewers.
- **Where it fits:** These rules are already in place when you design and build, so they apply now to new AWS work and must be active in the target OUs before a migrated workload arrives (see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)).
- **Start with:** [Detective Guardrails and Findings SLAs](detective-guardrails.md): covers what a block rule cannot catch.

## Why this matters

SCPs and detective controls answer different questions. A Config rule tells you a CloudTrail trail was stopped; an SCP means nobody, including an account administrator, could stop it. A compromised admin role in a workload account is the realistic worst case: the attacker's first moves are to disable logging and leave the Region. Preventive controls cut those moves off before detection even matters. They are also the cheapest control to operate: zero findings, zero tickets.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | The baseline SCP set below is attached to the Root or to every non-management OU, and managed as code through a pipeline. | CI check comparing live SCP attachments (`organizations:ListPoliciesForTarget`) to the Git repo; drift alarm |
| Must | No principal may leave the organization, close member accounts outside vending, or act as the root user in member accounts. | SCPs `DenyLeaveOrg`, `DenyRootUser` |
| Must | Use is limited to approved Regions (TBD list; default us-east-1 plus TBD DR Region), with explicit global-service exemptions. | SCP `DenyUnapprovedRegions`; weekly Config aggregator query for resources in non-approved Regions (expected zero) |
| Must | Security services (CloudTrail, Config, GuardDuty, Security Hub, Access Analyzer, Macie) cannot be disabled, deleted or reconfigured by workload principals. | SCP `DenySecurityServiceTampering`; EventBridge alarm on denied attempts |
| Must | S3 Block Public Access cannot be disabled at account or bucket level; objects require server-side encryption. | SCP `DenyS3PublicAndUnencrypted`; Security Hub S3.1, S3.2, S3.8 |
| Must | New EC2 instances require IMDSv2 and existing instances cannot downgrade. | SCP `RequireIMDSv2`; Security Hub EC2.8 |
| Should | Prod and NonProd OUs restrict EC2 instance types to an approved list; unusual GPU or large instances require an exception. | SCP `DenyUnapprovedInstanceTypes`; Cost Explorer anomaly check |
| Must | No IAM users with access keys for people or pipelines. Federated roles only; break-glass excepted. | Security Hub IAM.3 (keys rotated) and IAM.22; SCP `DenyIAMUserKeys` in workload OUs |
| Must | Any role that teams create must carry the team permission boundary; roles cannot grant themselves more than the boundary. | IAM policy conditioned on `iam:PermissionsBoundary`; IaC check; Access Analyzer |
| Must | Human role session duration is at most 4 hours (1 hour for admin permission sets); machine sessions at most 1 hour. | Identity Center permission set definitions in Git; Config rule `iam-role-managed-policy-check` plus custom Config rule on `MaxSessionDuration` |
| Must | Workload policies avoid `Action: *` and `Resource: *` combinations; least privilege is validated before merge. | IAM Access Analyzer policy validation and `iam-policy-no-statements-with-admin-access` Config rule; CI check |
| Must | IAM Access Analyzer (external access and unused access) is enabled organization-wide and findings follow the SLAs in [Detective Guardrails](detective-guardrails.md). | Delegated-admin analyzer in Audit account; Security Hub finding age dashboard |
| Must | SCP changes follow the change procedure below: canary OU, 7-day soak, two reviewers from Platform Security. | Pull request template and required reviewers on the SCP repo |

## How it works

### SCP mechanics you must know

- SCPs never grant; they only cap. An action needs an IAM allow and no SCP deny.
- SCPs do not affect the management account, and do not affect service-linked roles. Keep the management account empty.
- Deny statements can use `aws:PrincipalArn` with `ArnNotLike` to exempt specific automation roles (for example the vending role or a break-glass role). Keep the exemption list short and in code.
- Limits: 5 SCPs attached per target and 5,120 characters per policy. Group related denies into one policy and use tag-based and region conditions to avoid sprawl.
- Inheritance: a deny at Root applies to everything beneath it. OU-level SCPs further restrict.

### Baseline SCP 1: deny leaving the organization and root user actions

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyLeaveOrg",
      "Effect": "Deny",
      "Action": ["organizations:LeaveOrganization"],
      "Resource": "*"
    },
    {
      "Sid": "DenyRootUser",
      "Effect": "Deny",
      "Action": "*",
      "Resource": "*",
      "Condition": {
        "StringLike": {"aws:PrincipalArn": "arn:aws:iam::*:root"}
      }
    }
  ]
}
```

Root user credentials are removed from member accounts using centralized root access management; this SCP is the backstop.

### Baseline SCP 2: region restriction with global-service exceptions

Global services do not live in a Region and are called against us-east-1. A naive region deny breaks IAM, CloudFront, Route 53 and billing. Use `NotAction` so those are never evaluated against the Region condition.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "DenyUnapprovedRegions",
    "Effect": "Deny",
    "NotAction": [
      "a4b:*", "account:*", "acm:*", "aws-portal:*", "budgets:*", "ce:*", "cloudfront:*",
      "config:*", "cur:*", "directconnect:*", "globalaccelerator:*", "health:*",
      "iam:*", "kms:*", "organizations:*", "route53:*", "route53domains:*",
      "shield:*", "sts:*", "support:*", "trustedadvisor:*", "waf:*", "wafv2:*",
      "sso:*", "sso-directory:*", "identitystore:*", "s3:GetBucketLocation", "s3:ListAllMyBuckets"
    ],
    "Resource": "*",
    "Condition": {
      "StringNotEquals": {"aws:RequestedRegion": ["us-east-1", "TBD-DR-REGION"]},
      "ArnNotLike": {"aws:PrincipalArn": ["arn:aws:iam::*:role/aws-controltower-*", "arn:aws:iam::*:role/AWSControlTower*", "arn:aws:iam::*:role/PlatformBreakGlass"]}
    }
  }]
}
```

Review the exemption list against current AWS guidance when adding services; some services (for example `kms:*` with multi-Region keys) behave differently. If Control Tower governs additional Regions, align this list with its Region deny setting rather than duplicating it.

### Baseline SCP 3: deny tampering with security services

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "DenySecurityServiceTampering",
    "Effect": "Deny",
    "Action": [
      "cloudtrail:StopLogging", "cloudtrail:DeleteTrail", "cloudtrail:UpdateTrail",
      "cloudtrail:PutEventSelectors", "cloudtrail:RemoveTags",
      "config:StopConfigurationRecorder", "config:DeleteConfigurationRecorder",
      "config:DeleteDeliveryChannel", "config:DeleteConfigRule", "config:DeleteConformancePack",
      "guardduty:DeleteDetector", "guardduty:DisassociateFromMasterAccount",
      "guardduty:DisassociateFromAdministratorAccount", "guardduty:UpdateDetector",
      "guardduty:StopMonitoringMembers", "guardduty:DeleteMembers",
      "securityhub:DisableSecurityHub", "securityhub:DisassociateFromAdministratorAccount",
      "securityhub:BatchDisableStandards", "securityhub:DeleteMembers",
      "access-analyzer:DeleteAnalyzer", "macie2:DisableMacie",
      "backup:DeleteBackupVault", "backup:DeleteBackupPlan", "backup:PutBackupVaultAccessPolicy"
    ],
    "Resource": "*",
    "Condition": {
      "ArnNotLike": {"aws:PrincipalArn": ["arn:aws:iam::*:role/aws-controltower-*", "arn:aws:iam::*:role/PlatformSecurityAdmin"]}
    }
  }]
}
```

### Baseline SCP 4: S3 public access and encryption

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyDisablingBlockPublicAccess",
      "Effect": "Deny",
      "Action": ["s3:PutAccountPublicAccessBlock", "s3:PutBucketPublicAccessBlock"],
      "Resource": "*",
      "Condition": {"ArnNotLike": {"aws:PrincipalArn": "arn:aws:iam::*:role/PlatformSecurityAdmin"}}
    },
    {
      "Sid": "DenyPublicAcls",
      "Effect": "Deny",
      "Action": ["s3:PutObjectAcl", "s3:PutBucketAcl"],
      "Resource": "*",
      "Condition": {"StringEquals": {"s3:x-amz-acl": ["public-read", "public-read-write", "authenticated-read"]}}
    },
    {
      "Sid": "DenyUnencryptedUploads",
      "Effect": "Deny",
      "Action": "s3:PutObject",
      "Resource": "*",
      "Condition": {"StringNotEqualsIfExists": {"s3:x-amz-server-side-encryption": ["aws:kms", "AES256"]}}
    },
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Action": "s3:*",
      "Resource": "*",
      "Condition": {"Bool": {"aws:SecureTransport": "false"}}
    }
  ]
}
```

Note that `StringNotEqualsIfExists` does not block requests that omit the header, because S3 default encryption (SSE-S3) applies. Where KMS is mandated (confidential and restricted data), enforce `aws:kms` in the bucket policy per bucket, since an SCP cannot know the data classification.

### Baseline SCP 5: IMDSv2 and instance types

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "RequireIMDSv2OnLaunch",
      "Effect": "Deny",
      "Action": "ec2:RunInstances",
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": {"StringNotEquals": {"ec2:MetadataHttpTokens": "required"}}
    },
    {
      "Sid": "DenyIMDSv1Downgrade",
      "Effect": "Deny",
      "Action": "ec2:ModifyInstanceMetadataOptions",
      "Resource": "*",
      "Condition": {"StringNotEquals": {"ec2:Attribute/HttpTokens": "required"}}
    },
    {
      "Sid": "DenyUnapprovedInstanceTypes",
      "Effect": "Deny",
      "Action": "ec2:RunInstances",
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": {
        "StringNotLike": {"ec2:InstanceType": ["t3.*", "t4g.*", "m6i.*", "m7g.*", "m7i.*", "c6i.*", "c7g.*", "r6i.*", "r7g.*"]}
      }
    }
  ]
}
```

The approved list is TBD per workload class; keep it in a variable in the SCP repo so the platform team can widen it through review rather than ad hoc exceptions. Also set the account-level default `ec2:ModifyInstanceMetadataDefaults` to `required` through the baseline.

### IAM standards

| Topic | Standard | Mechanism |
|-------|----------|-----------|
| Human access | Identity Center groups mapped to permission sets; no IAM users | SCP `DenyIAMUserKeys`, Security Hub IAM.2 |
| Machine access | Roles only; OIDC for CI, task/pod/function roles for runtime | Config `iam-user-unused-credentials-check` (90 day max) |
| Least privilege | Start from generated policy (Access Analyzer policy generation from CloudTrail), review quarterly using unused access findings | Access Analyzer unused-access analyzer; findings tracked per SLA |
| Permission boundary | Team-created roles must attach `CubicTeamBoundary` | `iam:CreateRole` allowed only with `iam:PermissionsBoundary` condition |
| Session length | Human 4 h, admin 1 h, machine 1 h | Permission set config in Git; custom Config rule |
| Cross-account trust | Trust specific role ARNs; external ID for third parties | Access Analyzer external-access findings |
| Resource policies | No `Principal: "*"` without `aws:PrincipalOrgID` or other tight condition | Config rules `s3-bucket-policy-grantee-check`, Access Analyzer |

Permission boundary example that lets teams build their own roles but never touch IAM, Organizations, security services or leave approved Regions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Sid": "AllowWorkloadServices", "Effect": "Allow",
     "Action": ["s3:*", "dynamodb:*", "sqs:*", "sns:*", "lambda:*", "logs:*", "cloudwatch:*", "kms:Decrypt", "kms:GenerateDataKey*", "secretsmanager:GetSecretValue", "events:*", "states:*", "xray:*", "ecr:*", "ecs:*", "ssm:GetParameter*"],
     "Resource": "*"},
    {"Sid": "DenyPrivilegeEscalation", "Effect": "Deny",
     "Action": ["iam:CreateUser", "iam:CreateAccessKey", "iam:PutRolePolicy", "iam:AttachRolePolicy", "iam:DeleteRolePermissionsBoundary", "organizations:*", "account:*"],
     "Resource": "*"}
  ]
}
```

The role-creation guard attached to the team's pipeline role:

```json
{
  "Sid": "CreateRolesOnlyWithBoundary",
  "Effect": "Allow",
  "Action": ["iam:CreateRole", "iam:PutRolePermissionsBoundary"],
  "Resource": "arn:aws:iam::*:role/app-*",
  "Condition": {"StringEquals": {"iam:PermissionsBoundary": "arn:aws:iam::TBD-ACCOUNT-ID:policy/CubicTeamBoundary"}}
}
```

### Changing an SCP safely

The gates below show the path a service control policy (SCP) change takes from pull request to production, shown here as one successful run.

```gates
title: A change to an SCP, gate by gate
caption: Each gate must pass before the SCP reaches a wider set of accounts; a failure stops the rollout.
gate: Pull request | pass | The SCP repo change carries the policy diff, the reason, and a policy simulator or CloudTrail query showing callers affected in the last 90 days.
gate: Canary OU soak | pass | The policy is attached to the canary OU of a few non-critical accounts for 7 days while AccessDenied events from an explicit SCP deny are watched.
gate: Two reviewers | pass | Two Platform Security reviewers approve.
gate: NonProd OU | pass | The policy rolls out to the NonProd OU first.
gate: Prod OU | pass | The policy rolls out to the Prod OU 48 hours after NonProd.
gate: Rollback ready | pass | A one-command rollback (detach the policy) exists and has been tested.
outcome: Rolled out. If a gate fails, detach the policy and fix the change before trying again.
```

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| SCP deny | Action is never legitimate in this OU | Action is legitimate for some teams (use boundary or exception) | Zero runtime; debugging friction on denies |
| Permission boundary | Delegating role creation to teams | Simple fixed roles from a pipeline | Extra policy to maintain |
| Resource policy condition (`aws:PrincipalOrgID`) | Cross-account sharing within the org | Public data intentionally exposed through CloudFront | Very low |
| Config rule plus auto-remediation | Legitimate but must be corrected | Harm occurs at the instant of the call | Findings and SLAs |
| Exception OU with relaxed SCP | Time-boxed exceptions (see [Cloud Exceptions Process](exceptions-process.md)) | Permanent special cases | Weakens the baseline for that account |

## Anti-patterns

> **Anti-pattern:** Allow-list SCPs (FullAWSAccess removed) on the first rollout. Every new AWS service becomes an outage. Start with deny-lists, graduate to allow-lists per OU only with a maintained service catalog.

- Hand-edited SCPs in the console. They drift, cannot be reviewed and cannot be rolled back.
- Region deny without global-service `NotAction`, breaking IAM and CloudFront in production.
- Exempting `*Admin*` role names by wildcard. Exempt exact ARNs only.
- Denying an action with no canary, then asking teams to "just retry".
- Using SCPs to express business policy that depends on tags the workload sets itself; the tag can be changed by the same principal unless protected.

## Worked example

During an incident drill, a red team assumes an admin role in `payments-ledger-prod` and tries three things: stop the CloudTrail trail, create an access key for a new IAM user, and launch a `p4d.24xlarge` for crypto mining in `ap-southeast-1`. The trail stop and the key creation are denied by `DenySecurityServiceTampering` and the permission boundary; the instance launch is denied by `DenyUnapprovedRegions` before instance-type evaluation. EventBridge matches the three `AccessDenied` events and pages Security within 5 minutes. No findings, no cleanup. Compare this to the detective-only world: three findings, a GuardDuty alert after the miner is running, and a cost anomaly the next morning.

## Review questions a Bar Raiser will ask

- Which of these controls can a compromised admin in this account bypass, and how do you know?
- What is the rollback for this SCP, and has it been rehearsed?
- Who is on the exemption list, and when was it last pruned?
- How do we find out a legitimate workflow is being denied before customers do?
- Is this restriction in the right layer, an SCP, a boundary or a detective rule?

## Related pages

- [Account Strategy and Landing Zone](account-strategy-and-landing-zone.md)
- [Detective Guardrails and Findings SLAs](detective-guardrails.md)
- [Infrastructure as Code Standards](infrastructure-as-code.md)
- [Cloud Exceptions Process](exceptions-process.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
