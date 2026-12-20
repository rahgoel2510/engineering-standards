---
title: Detective Guardrails and Findings SLAs
labels: aws, config, security-hub, guardduty, cloudtrail
status: draft
owner: TBD
---

Preventive controls cannot cover everything: some misconfigurations are legitimate in one context and dangerous in another, and some risks (a leaked credential, an unusual API pattern) are only visible in behavior. Detective guardrails continuously evaluate resources and activity, raise findings with a severity, and bind each severity to a fix-by deadline and an owner. This page defines the detection stack (CloudTrail, Config, Security Hub, GuardDuty, Access Analyzer), the automatic remediations, and the findings SLAs that turn alerts into outcomes.

> **Tenet:** A finding without an owner and a deadline is noise. Every finding routes to a team, carries a severity SLA, and is measured as a number leadership reviews weekly.

## In 60 seconds

- **Why it matters:** A dashboard with 14,000 open findings is a liability, not a control. Nobody knows which five matter, and an auditor reads the backlog age as negligence.
- **What you do:**
    1. Turn on CloudTrail, Config, Security Hub and GuardDuty in every account.
    2. Route each finding to the owning team using the account owner tag.
    3. Fix by severity: Critical 24 hours, High 7 days, Medium 30, Low 90.
    4. Auto-fix safe, repeatable problems, such as a public bucket.
    5. Get an exception ID before suppressing any finding.
- **Where it fits:** Detection runs while you operate, but you set it up at build; it applies now to new AWS work, and migrated workloads must report into the Audit account before their first deploy (see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)).
- **Start with:** [Cloud Exceptions Process](exceptions-process.md): the only valid route to suppress a finding.

## Why this matters

A Security Hub dashboard with 14,000 open findings is not a control, it is a liability: nobody knows which five matter, and an auditor can read the backlog age as evidence of negligence. Teams that treat findings as the security team's problem see backlogs grow without bound. The fix is mechanical: normalize findings into one place, route them by account owner tag, set SLAs per severity, auto-remediate the boring high-volume classes, and escalate on breach.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | An organization trail logs management and data events (S3 object-level for classified buckets, Lambda invoke, DynamoDB) in all Regions to the Log Archive account, with log file validation and KMS encryption. | Config rules `cloud-trail-enabled`, `cloud-trail-log-file-validation-enabled`, `cloud-trail-encryption-enabled`; Security Hub CloudTrail.1, CloudTrail.2, CloudTrail.4 |
| Must | AWS Config records all supported resource types in all accounts and approved Regions, with the delegated aggregator in the Audit account. | Security Hub Config.1; aggregator coverage report (accounts reporting / accounts in Organizations = 100 percent) |
| Must | Security Hub is enabled org-wide with AWS Foundational Security Best Practices (FSBP) and CIS AWS Foundations Benchmark (current version) standards, cross-Region aggregation to one home Region. | Security Hub auto-enable for new accounts; central configuration policy in Git |
| Must | GuardDuty is enabled org-wide with S3 Protection, EKS Protection, Malware Protection, RDS Protection and Runtime Monitoring where applicable. | GuardDuty auto-enable for members; Security Hub GuardDuty.1 |
| Must | Findings are remediated within the SLA: Critical 24 hours, High 7 days, Medium 30 days, Low 90 days, measured from first observed. | Weekly findings-age report from Security Hub; SLA breach pages the account owner and the director |
| Must | Findings route to the owning team using the account's `owner` tag, as a Jira ticket plus a chat channel notification. | EventBridge rule to routing Lambda; report of findings with no resolved owner (target zero) |
| Must | Low-risk, high-volume misconfigurations auto-remediate through SSM Automation (listed below). | Config remediation configuration in the conformance pack; remediation success rate dashboard (target above 95 percent) |
| Should | The Cubic conformance pack (managed rules below) is deployed organization-wide and versioned in Git. | CI check on the conformance pack repo; Config compliance percent per account |
| Must | GuardDuty Critical or High findings of credential-compromise and exfiltration types trigger the incident process within 15 minutes. | EventBridge to paging integration; quarterly game day |
| Must | CloudTrail log integrity: logs stored with S3 Object Lock (compliance mode, TBD retention, suggested at least 1 year hot, 7 years archive per policy) and queried with Athena or CloudTrail Lake. | Config rule `s3-bucket-default-lock-enabled` on Log Archive buckets |
| Should | Suppressions in Security Hub require an exception ID from the [Cloud Exceptions Process](exceptions-process.md) and an expiry. | Automation rule that reopens suppressed findings lacking a valid exception tag; monthly review |
| Must | The team scorecard includes open findings by severity and median age per account. | Dashboard in the metrics platform (see Team Scorecard in operating-rhythm section) |

## How it works

### Detection pipeline

The flow below follows a signal from the AWS source that records it, through Security Hub in the Audit account, to a ticket, an automatic fix or a page.

```flow
title: From a signal to a fix
caption: Everything lands in Security Hub in the Audit account; severity Medium and above is routed to the owning team. Click a stage for details.
lanes: Sources | Detection and aggregation | Response
stage: Collect signals
  lane: Sources
  icon: cloud
  purpose: The organization CloudTrail trail, VPC Flow Logs, DNS logs and AWS Config in all accounts record what happens.
stage: Detect
  lane: Detection and aggregation
  icon: shield
  purpose: GuardDuty, Config rules, Inspector, Macie and Access Analyzer turn signals into findings.
stage: Aggregate in Security Hub
  lane: Detection and aggregation
  icon: chart
  purpose: All findings land in Security Hub in the Audit account, in a single home Region through cross-Region aggregation.
  artifact: Findings with a first-observed time
stage: Route by severity
  lane: Detection and aggregation
  icon: flag
  purpose: An EventBridge rule passes findings of severity Medium and above to the routing Lambda.
  gate: Severity is Medium or higher
stage: Route to the owner
  lane: Response
  icon: tasks
  purpose: The routing Lambda uses the owner tag to open a Jira ticket and a chat message.
  owner: Owning team
stage: Auto-remediate
  lane: Response
  icon: run
  purpose: Systems Manager automation fixes allow-listed classes of finding.
stage: Page for Critical
  lane: Response
  icon: launch
  purpose: Critical findings page the on-call engineer.
  gate: Critical SLA of 24 hours
```

All findings land in the Audit account in a single home Region (TBD) through cross-Region aggregation. Teams read their findings through a filtered view per account, and a read-only role is assigned to every engineer by group.

### Findings SLAs by severity

| Severity | SLA to fix or approved exception | Notification | Escalation on breach |
|----------|----------------------------------|--------------|----------------------|
| Critical | 24 hours | Page on-call, Jira Blocker | Director at 24 h, VP at 48 h |
| High | 7 days | Jira, channel alert | Engineering manager at 7 d, director at 14 d |
| Medium | 30 days | Jira | Engineering manager at 30 d, monthly review |
| Low | 90 days | Weekly digest | Quarterly review; may close as accepted risk with exception |
| Informational | None | Dashboard only | None |

Clock rules: the SLA starts when the finding first appears (Security Hub `FirstObservedAt`), not when a ticket is assigned. A finding on a resource with confirmed public data exposure or active credential compromise is treated as Critical regardless of its default severity. An approved exception pauses the SLA until its expiry date.

### Security Hub standards

| Standard | Purpose | Scope |
|----------|---------|-------|
| AWS Foundational Security Best Practices | Broad service-level best practice, the primary standard | All accounts |
| CIS AWS Foundations Benchmark | Industry baseline, audit evidence | All accounts; Level 1 mandatory, Level 2 where noted |
| NIST 800-53 or PCI DSS | Regulated workloads (TBD which apply to Cubic) | Per-account via central configuration policy |
| AWS Resource Tagging Standard | Tag coverage | All accounts |

Disable individual controls only through the central configuration policy in Git with a recorded reason (for example controls that duplicate another or are not applicable to a service in use). A disabled control without a reason is a finding against the platform team.

### AWS Config: managed rules and the conformance pack

The Cubic conformance pack starts from the AWS operational best practice packs and adds the following managed rules as the minimum:

| Rule identifier | Checks | Auto-remediation |
|-----------------|--------|------------------|
| `s3-bucket-public-read-prohibited`, `s3-bucket-public-write-prohibited` | No public bucket read or write | Yes: `AWS-ConfigureS3BucketPublicAccessBlock` |
| `s3-bucket-server-side-encryption-enabled` | Bucket default encryption | Yes: `AWS-EnableS3BucketEncryption` |
| `s3-bucket-ssl-requests-only` | TLS-only bucket policy | No (needs policy merge; ticket) |
| `encrypted-volumes`, `rds-storage-encrypted` | EBS and RDS encryption at rest | No (cannot encrypt in place; ticket) |
| `restricted-ssh`, `restricted-common-ports` | No 0.0.0.0/0 on SSH or common ports | Yes: `AWS-DisablePublicAccessForSecurityGroup` |
| `ec2-imdsv2-check` | IMDSv2 required | Yes: SSM document setting `HttpTokens=required` |
| `rds-instance-public-access-check` | RDS not public | Ticket (High) |
| `iam-user-unused-credentials-check` (maxCredentialUsageAge 90) | Dead credentials | Ticket |
| `access-keys-rotated` (maxAccessKeyAge 90) | Key age | Ticket |
| `root-account-mfa-enabled`, `root-account-hardware-mfa-enabled` | Root MFA | Page Security |
| `cloudtrail-s3-dataevents-enabled` | Data events for classified buckets | Ticket |
| `vpc-flow-logs-enabled` | Flow logs on all VPCs | Yes: deploy flow log via SSM or baseline stack |
| `kms-cmk-not-scheduled-for-deletion` | CMKs not pending deletion | Page Security |
| `rds-in-backup-plan`, `ebs-in-backup-plan`, `dynamodb-in-backup-plan` | Resources covered by AWS Backup | Ticket |
| `required-tags` (see tagging page) | Mandatory tags present | Ticket to owner |
| `lambda-function-public-access-prohibited` | No public Lambda policy | Ticket (High) |

Remediation configuration (CloudFormation) that closes public S3 buckets automatically:

```yaml
Resources:
  S3PublicReadRule:
    Type: AWS::Config::ConfigRule
    Properties:
      ConfigRuleName: s3-bucket-public-read-prohibited
      Source:
        Owner: AWS
        SourceIdentifier: S3_BUCKET_PUBLIC_READ_PROHIBITED

  S3PublicReadRemediation:
    Type: AWS::Config::RemediationConfiguration
    Properties:
      ConfigRuleName: !Ref S3PublicReadRule
      TargetType: SSM_DOCUMENT
      TargetId: AWS-ConfigureS3BucketPublicAccessBlock
      Automatic: true
      MaximumAutomaticAttempts: 3
      RetryAttemptSeconds: 60
      Parameters:
        AutomationAssumeRole:
          StaticValue:
            Values: [!Sub "arn:aws:iam::${AWS::AccountId}:role/ConfigRemediationRole"]
        BucketName:
          ResourceValue:
            Value: RESOURCE_ID
        RestrictPublicBuckets: {StaticValue: {Values: ["true"]}}
        BlockPublicAcls: {StaticValue: {Values: ["true"]}}
        IgnorePublicAcls: {StaticValue: {Values: ["true"]}}
        BlockPublicPolicy: {StaticValue: {Values: ["true"]}}
```

Auto-remediation rules of the road:

- Only remediate classes where the corrective action is safe and idempotent. Closing a public bucket is safe; resizing a database or detaching a security group from a running service is not.
- Every automation role has a permission boundary and acts only in its own account.
- Notify the resource owner on every remediation; a silent fix teaches nobody and hides a pipeline that keeps creating the problem. If the same resource is remediated 3 times in 7 days, open a ticket against the owning team for the root cause in IaC.
- Provide an opt-out only through the exception process, tagged on the resource with an exception ID.

### GuardDuty and Access Analyzer

- GuardDuty: delegated admin in Audit, auto-enable for all member accounts, S3, EKS audit and runtime, malware protection for EBS and S3, RDS login activity. Export findings to the Log Archive bucket for retention.
- Findings that always page: `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.OutsideAWS`, `CryptoCurrency:EC2/BitcoinTool.B`, `Policy:IAMUser/RootCredentialUsage`, `Stealth:IAMUser/CloudTrailLoggingDisabled`, `Exfiltration:S3/AnomalousBehavior` at High or above.
- IAM Access Analyzer: one external-access analyzer with the organization as zone of trust, plus an unused-access analyzer (90-day window). Public or cross-organization access findings default to High; unused permissions default to Low and feed least-privilege cleanups in the quarterly review.

### Operating the backlog

The platform security team owns the pipeline, not the findings. Per team, a weekly metric is reported: open findings by severity, count past SLA, median age, auto-remediation rate. Teams over SLA on any Critical or High present a plan at the weekly business review; see the operating rhythm section of the handbook.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Auto-remediate | Safe, idempotent, high volume | The fix can cause an outage or data loss | Low; needs role design and tests |
| Ticket to owner | Fix needs design judgment | Critical items needing a human right now | Backlog and SLA tracking |
| Page on-call | Active compromise indicators | Hygiene findings | High human cost; use sparingly |
| Disable a control | Truly not applicable, reason recorded | The control is inconvenient | Creates audit gap |
| Config recorder: all resources | Default | Very high-churn resources in cost-sensitive accounts (use periodic recording for those) | Config item cost scales with churn |
| CloudTrail data events | Classified buckets, critical tables | Every bucket in every account | Data events are billed per event; scope by classification |

## Anti-patterns

> **Anti-pattern:** Turning on every Security Hub standard everywhere and hoping teams will triage. Volume without routing and SLAs produces learned helplessness.

- Auto-remediation with an over-privileged role in the management account.
- Suppressing findings permanently instead of fixing or filing an exception with an expiry.
- Treating GuardDuty as optional in non-production. Attackers like sandboxes; they are the cheapest foothold.
- Findings routed to a shared mailbox. Route to the account owner via tag, and fail loudly when the tag is missing.
- Measuring "number of findings closed" rather than age against SLA; teams close easy findings and let Critical ones rot.

## Worked example

An engineer opens an S3 bucket for a quick data share. Within minutes Config marks `s3-bucket-public-read-prohibited` non-compliant. The remediation applies Block Public Access, and the owner team gets a chat message and a Low-severity ticket explaining why. Because the bucket is tagged `data-classification=confidential`, the routing Lambda raises the finding to Critical: a human checks CloudTrail data events for GETs between the bucket becoming public and remediation. The 24-hour clock was already met in 4 minutes; the ticket remains open until the review documents zero unauthorized reads, and the team adds a CDK-nag rule (see [Infrastructure as Code Standards](infrastructure-as-code.md)) so the pattern cannot recur through the pipeline.

## Review questions a Bar Raiser will ask

- What is the age of the oldest open Critical or High finding, and who owns it?
- What fraction of findings are auto-remediated, and how do we know remediations do not cause incidents?
- If GuardDuty were silently disabled in one account, how soon would we know?
- Can a team suppress a finding alone? Where is that visible?
- How do findings in a brand-new account reach the right owner on day one?

## Related pages

- [Preventive Guardrails (SCPs and IAM)](preventive-guardrails.md)
- [Security and Network Baselines](security-and-network-baselines.md)
- [Cloud Exceptions Process](exceptions-process.md)
- [Infrastructure as Code Standards](infrastructure-as-code.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
