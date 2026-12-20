---
title: Security and Network Baselines
labels: aws, network, kms, secrets, backup, waf
status: draft
owner: TBD
---

A baseline is the configuration every account and VPC starts with and cannot drop below. It covers network topology, edge protection, TLS, encryption keys, secrets and backups. Baselines are delivered by the landing zone and shared IaC modules so teams inherit them for free, and verified by Config and Security Hub so deviation is visible. This page defines those baselines with concrete values.

> **Tenet:** Secure by default means the secure path is the easiest path. If a team must do extra work to be safe, a fraction of teams will not.

## In 60 seconds

- **Why it matters:** A database in a public subnet or an open security group is a five-minute mistake that ends in a breach notice. Baselines remove that choice.
- **What you do:**
    1. Build virtual private clouds (VPCs) from the shared module; keep databases off the internet.
    2. Put public apps behind CloudFront or a load balancer with a web application firewall.
    3. Encrypt data at rest; keep secrets in Secrets Manager with 30-day rotation.
    4. Back up critical data to another account and test restores each quarter.
    5. Send private subnet internet traffic through a central, allow-listed path.
- **Where it fits:** The shared modules deliver this at build; it applies now to new AWS work, and migrated workloads follow the same network and encryption baseline (see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)).
- **Start with:** [Infrastructure as Code Standards](infrastructure-as-code.md): shared modules deliver these baselines for you.

## Why this matters

A public subnet with a database, a security group open to the internet, an unencrypted snapshot shared across accounts: each is a five-minute mistake that ends in a breach notification. Teams under delivery pressure take shortcuts when the secure design requires a ticket and a week. Baselines remove the choice: the shared VPC module has no route from the data tier to an internet gateway, the KMS key policy template already separates administrators from users, and every database is created inside an AWS Backup plan through tags.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | VPCs use the three-tier subnet layout (public, private-app, private-data) across at least 2 AZs (3 for Prod), created from the shared VPC module. | Checkov and OPA policy on VPC resources; Config rule `vpc-default-security-group-closed` |
| Must | Data-tier resources (databases, caches, search) have no route to an internet gateway and no public IP. | Config `rds-instance-public-access-check`, `ec2-instance-no-public-ip`, `opensearch-in-vpc-only`; Security Hub RDS.2 |
| Must | VPC Flow Logs are enabled on every VPC to the Log Archive account; Route 53 Resolver query logging is enabled. | Config `vpc-flow-logs-enabled`; Security Hub EC2.6 |
| Must | Gateway endpoints for S3 and DynamoDB, and interface endpoints for high-volume services (ECR, Secrets Manager, STS, CloudWatch Logs, KMS, SSM), exist in every VPC with endpoint policies. | Baseline module test; Config custom rule listing required endpoints |
| Must | Internet egress from private subnets flows through a centrally managed path (NAT with firewall or proxy) with domain allow-listing for Prod. | Route table check in OPA; AWS Network Firewall rule group in Git |
| Must | No security group allows 0.0.0.0/0 or ::/0 ingress on any port except 80 and 443 on internet-facing load balancers. Admin access uses SSM Session Manager, not SSH or RDP. | Config `restricted-ssh`, `restricted-common-ports`; Security Hub EC2.18, EC2.19 |
| Must | Internet-facing HTTP endpoints are behind CloudFront or ALB with AWS WAF (managed rule groups) attached; Shield Standard everywhere, Shield Advanced for TBD tier-0 services. | Config `wafv2-web-acl-not-empty`-style check plus custom rule `alb-waf-enabled`; Security Hub ELB.x |
| Must | TLS 1.2 minimum, TLS 1.3 preferred; ALB, CloudFront and API Gateway use current AWS security policies; certificates come from ACM with auto-renewal. | Config `alb-http-to-https-redirection-check`, `elbv2-acm-certificate-required`; Security Hub ELB.17 and CloudFront.x |
| Must | All data at rest is encrypted. Confidential and Restricted data uses customer managed KMS keys (CMKs), with automatic rotation enabled. | Config `encrypted-volumes`, `rds-storage-encrypted`, `s3-default-encryption-kms`, `cmk-backing-key-rotation-enabled` |
| Must | KMS key policies separate key administrators from key users, never grant `kms:*` to `*`, and restrict cross-account use to named principals or `aws:PrincipalOrgID`. | Access Analyzer external-access findings; IAM policy validation in CI |
| Must | Secrets live in AWS Secrets Manager (or SSM Parameter Store SecureString for non-rotating config); database credentials rotate automatically at 30 days or less. | Config `secretsmanager-rotation-enabled-check`, `secretsmanager-scheduled-rotation-success-check`; Security Hub SecretsManager.1, .4 |
| Must | Workloads fetch secrets at runtime via role; no secrets in environment-baked images, source, IaC state or CI variables beyond bootstrap tokens. | Gitleaks in CI; ECS/Lambda task-definition scan for plaintext secret environment variables |
| Must | Every stateful resource of classification Confidential or above is covered by an AWS Backup plan with cross-account copy to a backup account; vault lock in compliance mode for Restricted. | Config `rds-in-backup-plan`, `ebs-in-backup-plan`, `dynamodb-in-backup-plan`, `efs-in-backup-plan`; restore test report |
| Must | Restores are tested at least quarterly for Tier 0 and 1 data stores; results recorded. | Backup Audit Manager framework report; ORR checklist |
| Should | Inter-service traffic inside a VPC is encrypted in transit (TLS or mesh mTLS) for Confidential and above. | Architecture review; Security Hub controls for in-transit encryption per service |
| Must | Default VPCs are deleted in every Region of every account; no default security group rules. | Config `vpc-default-security-group-closed`; vending pipeline step |

## How it works

### VPC design

Default IPv4 plan: Cubic assigns CIDRs from an organization-wide IPAM pool (AWS VPC IPAM in the Network account) so ranges never overlap. A typical workload VPC is a /19 (8,192 addresses): TBD supernet allocation owned by the Network team. The layout below uses 3 AZs x (/24 + /22 + /24) = 3 x 1,536 = 4,608 addresses, so a /20 (4,096) would not fit; the /19 leaves about 3,500 spare for growth.

```diagram
title: VPC 10.TBD.0.0/19 (3 AZs, Prod)
caption: Public tier /24 | Private-app tier /22 | Private-data tier /24
stages: ALB, NAT GW (per AZ) ~ route: IGW | ECS, EKS, Lambda ENIs (per AZ) ~ route: NAT / TGW | RDS, ElastiCache, OpenSearch (per AZ) ~ route: local only
cols: Security group: 443 from internet | SG refs from ALB SG to app port | SG refs from app SG to db port only
band: Endpoints: S3, DynamoDB (gateway); ECR, Logs, STS, KMS, Secrets (interface)
band: Flow logs: all traffic to Log Archive
```

Rules of thumb: each tier gets one subnet per AZ; size app subnets generously (EKS pods and Lambda ENIs consume addresses); never peer VPCs with overlapping CIDRs; connect VPCs through the Transit Gateway in the Network account rather than a mesh of peering connections once there are more than about 5 VPCs. Security groups reference other security groups, not CIDR blocks, for east-west traffic; network ACLs stay at default allow unless a compliance control requires them.

### Endpoints and egress control

| Pattern | Use when | Avoid when | Cost |
|---------|----------|-----------|------|
| Gateway endpoints (S3, DynamoDB) | Always | Never | Free; saves NAT data charges |
| Interface endpoints (PrivateLink) | High-volume AWS API calls or no-internet subnets | Low-volume dev accounts (billed hourly per AZ) | About USD 7-8 per endpoint per AZ per month plus data |
| NAT gateway per AZ | Private egress to the internet | Traffic that could use endpoints | Hourly plus per-GB; one per AZ for HA |
| Central egress VPC with Network Firewall | Prod egress allow-listing, inspection | Dev, to save cost | Higher; includes firewall endpoint cost |
| Egress proxy with domain allow-list | Strict SaaS-only egress | Many dynamic destinations | Operating the proxy |

Prod egress is deny-by-default with a domain allow-list in Git (Network Firewall stateful domain list, or proxy ACL). Adding a destination is a pull request reviewed by the Network team, target turnaround 1 business day. Endpoint policies restrict endpoints to the organization: `"Condition": {"StringEquals": {"aws:PrincipalOrgID": "o-TBD"}}` on the S3 endpoint policy blocks exfiltration to external buckets through the endpoint.

### Edge: WAF, Shield, TLS

- CloudFront or an ALB fronts every public HTTP service; no EC2 or container public IPs. Public APIs on API Gateway use a WAF web ACL on the stage.
- WAF baseline web ACL (managed in a module): AWSManagedRulesCommonRuleSet, KnownBadInputsRuleSet, SQLiRuleSet, AmazonIpReputationList, plus a rate-based rule (default TBD, suggested 2,000 requests per 5 minutes per IP) and Bot Control for login and checkout paths. New rules run in Count mode for 7 days before Block.
- Shield Standard is automatic. Shield Advanced is used for TBD tier-0 internet services where DDoS cost protection and the response team justify the monthly commitment.
- TLS: ALB policy `ELBSecurityPolicy-TLS13-1-2-2021-06` (or the current recommended equivalent), CloudFront `TLSv1.2_2021` minimum, API Gateway TLS_1_2 security policy. Terminate TLS with ACM certificates; do not import certificates except for a documented reason. Redirect 80 to 443 at the load balancer. HSTS on public sites.

### Encryption and KMS key policy standards

| Topic | Standard |
|-------|----------|
| Default keys | AWS managed keys acceptable for Internal and Public data; CMK for Confidential and Restricted |
| Key ownership | Key lives in the account of the data owner; key per workload and data class, not one per account |
| Rotation | Automatic annual rotation enabled on symmetric CMKs |
| Admin/user split | Administrators manage; they cannot use. Users use; they cannot manage |
| Deletion | Waiting period 30 days; alarm on `ScheduleKeyDeletion` |
| Multi-Region keys | Only for workloads with a cross-Region DR need (see [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)) |
| Aliases | `alias/<service>-<env>-<purpose>` |

Minimal key policy template with separation of duties:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Sid": "EnableIAMPolicies", "Effect": "Allow",
     "Principal": {"AWS": "arn:aws:iam::TBD-ACCOUNT-ID:root"}, "Action": "kms:*", "Resource": "*",
     "Condition": {"StringEquals": {"kms:CallerAccount": "TBD-ACCOUNT-ID"}}},
    {"Sid": "KeyAdministrators", "Effect": "Allow",
     "Principal": {"AWS": "arn:aws:iam::TBD-ACCOUNT-ID:role/KeyAdmin"},
     "Action": ["kms:Create*", "kms:Describe*", "kms:Enable*", "kms:List*", "kms:Put*", "kms:Update*", "kms:Revoke*", "kms:Disable*", "kms:Get*", "kms:TagResource", "kms:UntagResource", "kms:ScheduleKeyDeletion", "kms:CancelKeyDeletion"],
     "Resource": "*"},
    {"Sid": "KeyUsers", "Effect": "Allow",
     "Principal": {"AWS": "arn:aws:iam::TBD-ACCOUNT-ID:role/app-payments-runtime"},
     "Action": ["kms:Decrypt", "kms:Encrypt", "kms:GenerateDataKey*", "kms:ReEncrypt*", "kms:DescribeKey"],
     "Resource": "*"},
    {"Sid": "AllowGrantsForAWSServices", "Effect": "Allow",
     "Principal": {"AWS": "arn:aws:iam::TBD-ACCOUNT-ID:role/app-payments-runtime"},
     "Action": ["kms:CreateGrant", "kms:ListGrants", "kms:RevokeGrant"], "Resource": "*",
     "Condition": {"Bool": {"kms:GrantIsForAWSResource": "true"}}}
  ]
}
```

Note that granting the account root principal in the key policy enables IAM policies to govern access, which is the standard pattern; the real control is the specific IAM and SCP layer above it.

### Secrets management

- Secrets Manager for credentials that rotate (database users, API keys with a rotation Lambda); rotation default every 30 days for database credentials, 90 days for third-party API keys.
- SSM Parameter Store SecureString for static, non-rotating configuration values (cheaper, no rotation).
- Access via IAM role plus resource policy scoped to the workload role; encrypt with a CMK; cache secrets in the application (for example the AWS secrets caching library) and refresh on a short TTL (suggested 5 minutes) rather than reading on every request.
- Prefer eliminating the secret: IAM database authentication for RDS and Aurora, IAM roles for service-to-service calls, OIDC for CI.
- A leaked secret is a Critical finding: rotate first, investigate second.

### Backup baseline (AWS Backup)

Tiers are the service tiers (0 to 3) defined in [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md#service-tiers-default-targets); each backup frequency must be at least as frequent as that tier's RPO.

| Service tier | Plan | Frequency | Retention | Copy |
|--------------|------|-----------|-----------|------|
| Tier 0 and 1 (critical data) | `tier01-continuous` | Continuous (PITR where supported) plus daily | 35 days PITR, daily 90 days, monthly 1 year (TBD per policy) | Cross-account vault and cross-Region |
| Tier 2 | `tier2-pitr-daily` | PITR where supported (for the RPO under 1 hour), plus daily | 35 days | Cross-account |
| Tier 3 (RPO under 24 hours) | `tier3-daily` | Daily | 14 days (TBD per policy) | Cross-account |

Selection is by tag: resources tagged `backup=tier01` are picked up automatically by the plan, so backup coverage is a tagging decision. Vaults use KMS CMKs; a Restricted vault uses Vault Lock in compliance mode after a 3-day cooling-off. A backup that has never been restored is a hypothesis. RPO and RTO targets come from the service's tier in [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md).

```yaml
BackupPlan:
  Type: AWS::Backup::BackupPlan
  Properties:
    BackupPlan:
      BackupPlanName: tier01-continuous
      BackupPlanRule:
        - RuleName: daily-with-pitr
          TargetBackupVault: !Ref TierOneVault
          ScheduleExpression: cron(0 5 * * ? *)
          EnableContinuousBackup: true
          Lifecycle: { DeleteAfterDays: 35 }
          CopyActions:
            - DestinationBackupVaultArn: arn:aws:backup:us-east-1:TBD-BACKUP-ACCOUNT:backup-vault:tier01-copy
              Lifecycle: { DeleteAfterDays: 90 }
BackupSelection:
  Type: AWS::Backup::BackupSelection
  Properties:
    BackupPlanId: !Ref BackupPlan
    BackupSelection:
      SelectionName: tag-tier01
      IamRoleArn: !GetAtt BackupRole.Arn
      ListOfTags: [{ ConditionType: STRINGEQUALS, ConditionKey: backup, ConditionValue: tier01 }]
```

## Trade-offs and decisions

| Decision | Option | Use when | Avoid when | Cost |
|----------|--------|----------|-----------|------|
| Key type | AWS managed key | Internal data, low sharing | Cross-account sharing, audit of key policy | Free |
| Key type | Customer managed key | Confidential data, cross-account | Thousands of tiny keys | About USD 1 per key per month plus API calls |
| Edge | CloudFront in front of ALB | Global users, caching, DDoS absorption | Internal-only services | Per-request and transfer |
| Remote access | SSM Session Manager | Always | Never SSH | Free; needs endpoints |
| Secrets store | Secrets Manager | Rotation needed | Static config | About USD 0.40 per secret per month |
| Egress | NAT per AZ | HA workloads | Dev (single NAT acceptable) | NAT hourly plus per GB |

## Anti-patterns

> **Anti-pattern:** Putting a database in a public subnet "temporarily" for a vendor tool. Use a bastion-less path through SSM port forwarding or a private link instead.

- One KMS key for the whole account; key policy edits then affect every workload.
- Allowing `kms:*` for `Principal: "*"` conditioned only on `kms:ViaService`; any principal in that service path can decrypt.
- Interface endpoints in every dev account across 3 AZs when nobody calls those APIs; the hourly charge adds up.
- Secrets in Lambda environment variables as plaintext; they appear in console and API reads.
- Backups in the same account and Region as the source with the same administrators; one compromise deletes both.
- Open egress so "tests do not break"; exfiltration then needs no exploit.

## Worked example

A new Tier 1 service needs a PostgreSQL database and a public API. The team uses the shared VPC module (3 AZs, data tier with no IGW route), instantiates the Aurora module (encrypted with a CMK from the key module, IAM auth enabled, deletion protection on, tag `backup=tier01`), and fronts the API with CloudFront plus an ALB with the baseline web ACL. The pipeline runs Checkov and OPA; the Aurora module already passes. Day one: Config shows `rds-in-backup-plan` compliant because of the tag, Security Hub shows zero new Highs, and the team's first restore test is scheduled in the ORR checklist. Had the team tried a public subnet for Aurora, the OPA rule would have failed the PR; had they bypassed IaC, `rds-instance-public-access-check` would have produced a High within minutes.

## Review questions a Bar Raiser will ask

- Draw the path of a packet from the internet to the data, and every control it crosses.
- Which keys protect this data, who can administer them, who can use them, and what happens if the key is deleted?
- How does a developer get a shell on a production instance, and where is it logged?
- When did you last restore from backup, and how long did it take against your RTO?
- What can this workload reach on the internet, and who approved each destination?

## Related pages

- [Account Strategy and Landing Zone](account-strategy-and-landing-zone.md)
- [Detective Guardrails and Findings SLAs](detective-guardrails.md)
- [Infrastructure as Code Standards](infrastructure-as-code.md)
- [Tagging and Cost Governance](tagging-and-cost-governance.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [Load Balancing](../03-scaling-and-reliability/load-balancing.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
