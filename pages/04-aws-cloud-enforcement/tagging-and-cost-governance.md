---
title: Tagging and Cost Governance
labels: aws, tagging, finops, cost
status: draft
owner: TBD
---

Tags are the join key between a running resource and the people, money and risk attached to it. Without reliable tags you cannot route a security finding, allocate a bill, find the owner of a runaway cluster or decide what to back up. This page defines the mandatory tag set, how tags are enforced (tag policies, SCPs, IaC and Config), and the cost governance mechanisms on top: budgets, anomaly detection, commitment review cadence, rightsizing and FinOps metrics.

> **Tenet:** Every dollar and every resource has an owner. Cost is a design constraint measured at launch, not a surprise at month end.

## In 60 seconds

- **Why it matters:** With 40 percent of spend untagged, nobody could say who owned a bill rise or a runaway cluster. Weeks went to digging.
- **What you do:**
    1. Apply five tags in code: owner, service, environment, cost-center, data-classification.
    2. Use a team name as owner, never a person.
    3. Set a monthly budget on every account, alerting at 50, 80 and 100 percent.
    4. Turn on cost anomaly alerts that reach a team channel within 24 hours.
    5. Report a unit cost, such as cost per 1,000 requests.
- **Where it fits:** Tags go on at build, from the first deploy, and budgets run while you operate; this applies now to new AWS work, and migrated resources are tagged from first deploy (see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)).
- **Start with:** [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md): the sizing side of the same discipline.

## Why this matters

A monthly bill rises 40 percent. Finance asks who is responsible. Forty percent of spend carries no `owner` tag, and the owning team of a 3 TB OpenSearch domain left the company a year ago. Weeks go to archaeology, and nobody can say if the growth is customer-driven or waste. With enforced tags, the anomaly alert names the team, the cost center and the service in the first message, and unit-cost trends (cost per request, per tenant) tell you whether growth is healthy. See [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md) for the sizing side of the same discipline.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every taggable resource carries the five mandatory tags in the table below with allowed values. | AWS Organizations tag policy plus Config rule `required-tags`; Security Hub finding if coverage below 98 percent |
| Must | Tags are applied in IaC at stack level (CDK `Tags.of(app)`, Terraform provider `default_tags`) and not by hand. | OPA and Checkov rule on tags; cdk-nag custom rule |
| Must | Creation of selected resource types (EC2, EBS, RDS, ECS and EKS clusters, EMR, Lambda, DynamoDB, OpenSearch, ElastiCache) is denied when the `owner` and `cost-center` tags are absent from the request. | SCP statements `RequireOwnerAndCostCenterOnCreate` and `RequireCostCenterOnCreate` below; S3 buckets are covered by the Config `required-tags` backstop because tag-on-create support for bucket creation varies (verify against current AWS documentation) |
| Must | The mandatory tags are activated as cost allocation tags in the Billing console and appear in Cost and Usage Reports within 24 hours. | Platform check of `ce:ListCostAllocationTags`; CUR to Athena validation query |
| Must | Tags on resources may be changed only by the pipeline or the platform role; `data-classification` is changed only through a reviewed PR. | SCP protecting tag keys with `aws:TagKeys` and `aws:PrincipalArn` conditions |
| Must | Each account has an AWS Budget (monthly, cost) with alerts at 50, 80, 100 percent actual and 100 percent forecast, sent to the owner team. | Vending pipeline stack; Config-style report of accounts without budgets |
| Must | AWS Cost Anomaly Detection monitors for each service dimension and for each cost-center tag, alerting within 24 hours to a team channel and ticket. | Monitor and subscription IaC in landing zone; anomaly SLA report |
| Must | Commitments (Savings Plans, Reserved Instances) are reviewed monthly by FinOps with a target coverage and utilization band. | Monthly FinOps review record; Cost Explorer coverage and utilization reports |
| Should | Rightsizing recommendations (Compute Optimizer, Trusted Advisor) are reviewed quarterly per team; actioned or explicitly declined with a reason. | Compute Optimizer export; rightsizing backlog dashboard |
| Must | Untagged or ownerless resources detected by Config are escalated: ticket at day 0, owner chase at day 7, stop or quarantine at day 14 in non-prod. | Config `required-tags` plus the escalation job; weekly count |
| Should | Each service reports a unit cost (for example cost per 1,000 requests or per active customer) in its scorecard. | Team scorecard metric; CUR-derived dashboard |
| Must | New services above TBD monthly cost (suggested USD 5,000 per month projected) include a cost estimate in the design document. | Design review checklist (see design review process) |

## How it works

### The mandatory tag standard

| Tag key | Purpose | Allowed values | Example | Set by |
|---------|---------|----------------|---------|--------|
| `owner` | Team accountable for the resource; routes findings and alerts | Team identifier from the account registry (not an individual) | `payments-platform` | IaC default tags |
| `service` | Logical service or workload name | Registered service name, lowercase hyphenated | `payments-ledger` | IaC default tags |
| `environment` | Lifecycle stage | `prod`, `stage`, `dev`, `sandbox` | `prod` | IaC default tags (from account) |
| `cost-center` | Financial allocation | Valid code from finance list (TBD) | `TBD-CC-1234` | Account vending, inherited |
| `data-classification` | Highest classification the resource holds | `public`, `internal`, `confidential`, `restricted` | `confidential` | IaC; reviewed PR to change |

Recommended optional tags: `backup` (`tier01`, `tier2`, `tier3`, `none`; matches the backup plans for the service tiers in [Security and Network Baselines](security-and-network-baselines.md)), `compliance-scope`, `expiry` (ISO date for temporary resources; Sandbox cleanup honors it), `exception-id` (links a deviation to the registry), `managed-by` (`cdk`, `terraform`), `repo`.

Rules: keys are lowercase and hyphenated; keys and values are case-consistent (tag policies enforce it); no personal data in tags (they appear in billing exports and logs); max 50 tags per resource, so the mandatory five must stay compact.

### Tag policy (Organizations)

Tag policies standardize keys and values and, with enforcement, block non-compliant tagging for supported services. Attach at the Root.

```json
{
  "tags": {
    "environment": {
      "tag_key": {"@@assign": "environment"},
      "tag_value": {"@@assign": ["prod", "stage", "dev", "sandbox"]},
      "enforced_for": {"@@assign": ["ec2:instance", "ec2:volume", "rds:db", "s3:bucket", "dynamodb:table", "lambda:function"]}
    },
    "data-classification": {
      "tag_key": {"@@assign": "data-classification"},
      "tag_value": {"@@assign": ["public", "internal", "confidential", "restricted"]},
      "enforced_for": {"@@assign": ["ec2:volume", "rds:db", "s3:bucket", "dynamodb:table"]}
    },
    "owner":       {"tag_key": {"@@assign": "owner"}},
    "service":     {"tag_key": {"@@assign": "service"}},
    "cost-center": {"tag_key": {"@@assign": "cost-center"}}
  }
}
```

Tag policies check only tags that already exist; they do not require presence. Presence is enforced by the SCP and Config rule.

### SCP: require tags at creation

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "RequireOwnerAndCostCenterOnCreate",
      "Effect": "Deny",
      "Action": ["ec2:RunInstances", "ec2:CreateVolume", "rds:CreateDBInstance", "rds:CreateDBCluster", "dynamodb:CreateTable", "lambda:CreateFunction", "es:CreateDomain", "elasticache:CreateCacheCluster", "ecs:CreateCluster", "eks:CreateCluster", "elasticmapreduce:RunJobFlow"],
      "Resource": "*",
      "Condition": {"Null": {"aws:RequestTag/owner": "true"}}
    },
    {
      "Sid": "RequireCostCenterOnCreate",
      "Effect": "Deny",
      "Action": ["ec2:RunInstances", "ec2:CreateVolume", "rds:CreateDBInstance", "rds:CreateDBCluster", "dynamodb:CreateTable", "lambda:CreateFunction", "es:CreateDomain", "elasticache:CreateCacheCluster", "ecs:CreateCluster", "eks:CreateCluster", "elasticmapreduce:RunJobFlow"],
      "Resource": "*",
      "Condition": {"Null": {"aws:RequestTag/cost-center": "true"}}
    },
    {
      "Sid": "ProtectTagKeys",
      "Effect": "Deny",
      "Action": ["ec2:CreateTags", "ec2:DeleteTags", "tag:TagResources", "tag:UntagResources"],
      "Resource": "*",
      "Condition": {
        "ForAnyValue:StringEquals": {"aws:TagKeys": ["owner", "cost-center", "data-classification"]},
        "ArnNotLike": {"aws:PrincipalArn": ["arn:aws:iam::*:role/cdk-*", "arn:aws:iam::*:role/iac-deploy-*", "arn:aws:iam::*:role/PlatformAdmin"]}
      }
    }
  ]
}
```

Caveats: not every service supports tag-on-create conditions, and RunInstances needs the condition on the instance resource ARN for accurate evaluation. The action list above must match the resource types in the Must row; verify each action in a canary OU first (see [Preventive Guardrails](preventive-guardrails.md)). Where the SCP cannot reach, the Config `required-tags` rule is the backstop.

IaC default tags:

```hcl
provider "aws" {
  region = "us-east-1"
  default_tags {
    tags = {
      owner               = "payments-platform"
      service             = "payments-ledger"
      environment         = "prod"
      cost-center         = "TBD-CC-1234"
      data-classification = "confidential"
      managed-by          = "terraform"
    }
  }
}
```

```typescript
import { Tags } from 'aws-cdk-lib';
Tags.of(app).add('owner', 'payments-platform');
Tags.of(app).add('service', 'payments-ledger');
Tags.of(app).add('environment', 'prod');
Tags.of(app).add('cost-center', 'TBD-CC-1234');
Tags.of(app).add('data-classification', 'confidential');
```

### Cost governance mechanisms

| Mechanism | Setting | Owner | Cadence |
|-----------|---------|-------|---------|
| AWS Budgets, per account | Monthly cost budget; alerts 50, 80, 100 percent actual, 100 percent forecast | Service owner | Always on |
| Budget actions | Sandbox at 100 percent applies deny SCP; non-prod at 120 percent notifies director | Platform | Always on |
| Cost Anomaly Detection | Monitors: AWS service, linked account, cost-category and cost-center tag; threshold TBD (suggested absolute USD 100 and 20 percent); daily summaries | FinOps | Alerts within 24 h; triage in 1 business day |
| Cost Categories | Group accounts and tags into business views | FinOps | Reviewed quarterly |
| CUR 2.0 to S3 and Athena | Resource-level data, split cost allocation for ECS and EKS | FinOps | Daily load |
| Compute Optimizer | Rightsizing for EC2, EBS, Lambda, ECS on Fargate, ASG | Service owner | Quarterly |
| Savings Plans and RIs | Compute Savings Plans first, EC2 Instance SP and RI for stable databases and caches | FinOps with finance | Monthly |
| Trusted Advisor, idle resource checks | Idle load balancers, unattached EBS, unused EIPs | Service owner | Monthly |

Budget as code:

```yaml
TeamBudget:
  Type: AWS::Budgets::Budget
  Properties:
    Budget:
      BudgetName: payments-ledger-prod-monthly
      BudgetType: COST
      TimeUnit: MONTHLY
      BudgetLimit: { Amount: 20000, Unit: USD }   # TBD per service
    NotificationsWithSubscribers:
      - Notification: { NotificationType: ACTUAL, ComparisonOperator: GREATER_THAN, Threshold: 80, ThresholdType: PERCENTAGE }
        Subscribers: [ { SubscriptionType: EMAIL, Address: payments-platform@TBD.example } ]
      - Notification: { NotificationType: FORECASTED, ComparisonOperator: GREATER_THAN, Threshold: 100, ThresholdType: PERCENTAGE }
        Subscribers: [ { SubscriptionType: EMAIL, Address: payments-platform@TBD.example } ]
```

### Commitment and rightsizing cadence

1. Monthly: FinOps reviews coverage and utilization. Target bands (starting values, TBD tune with finance): Savings Plans utilization at or above 95 percent; compute coverage 60 to 80 percent for steady-state, leaving headroom for growth and architecture change.
2. Before buying: confirm the baseline has been stable for 30 days, accounting for planned migrations (for example to Graviton or serverless) that would strand commitments. Prefer 1-year, no-upfront or partial-upfront; 3-year only for demonstrably stable footprints.
3. Quarterly: each team reviews Compute Optimizer findings. Over-provisioned instances (average CPU below 20 percent and peak below 50 percent over 14 days) are resized, moved to Graviton where compatible, or documented as intentional headroom.
4. Continuously: schedule non-prod shutdown (nights and weekends saves about 65 percent of compute hours), S3 lifecycle policies and Intelligent-Tiering for unknown access patterns, gp3 over gp2, delete orphaned snapshots.

### FinOps metrics

| Metric | Definition | Target | Where reported |
|--------|-----------|--------|----------------|
| Tag coverage | Spend with all 5 mandatory tags / total spend | At least 98 percent | FinOps dashboard, scorecard |
| Unallocated spend | Spend with no owner or cost-center | Under 2 percent | FinOps dashboard |
| Commitment coverage and utilization | Covered usage / eligible usage; used / purchased | Coverage 60-80, utilization 95+ percent | Monthly review |
| Waste ratio | Idle and unattached resource cost / total | Under 5 percent | Quarterly team review |
| Unit cost | Cost per business unit (request, tenant, GB processed) | Flat or falling quarter on quarter | Team scorecard |
| Anomaly time to triage | Alert to owner acknowledgement | Under 1 business day | FinOps weekly |
| Forecast accuracy | Actual vs forecast | Within 10 percent | Monthly |

## Trade-offs and decisions

| Decision | Option | Use when | Avoid when | Cost |
|----------|--------|----------|-----------|------|
| Commitments | Compute Savings Plan | Mixed EC2, Fargate, Lambda; changing architecture | Stable single-family fleets (RI may discount more) | Flexible, lower discount |
| Commitments | Standard RI | Stable RDS, ElastiCache, OpenSearch | Likely to change instance class | Best discount for the match |
| Tag enforcement | SCP deny on create | Services support tag-on-create | Services that tag after create (deny breaks provisioning) | Provisioning friction |
| Tag enforcement | Config detect plus quarantine | Where SCP cannot reach | Production, where quarantine means outage (ticket instead) | Needs process |
| Idle non-prod | Scheduled stop | Dev and stage | Systems with warm-up cost or stateful ephemeral disks | Saves compute, adds ops logic |
| Reporting | Showback | Early adoption | Mature, finance-driven (use chargeback) | Low |

## Anti-patterns

> **Anti-pattern:** Treating tags as optional metadata. Unreliable tags break findings routing, chargeback, backup selection and incident response at once.

- Tagging individuals (`owner=jsmith`); people leave. Tag teams.
- Buying 3-year commitments ahead of a known migration, stranding spend.
- Using Savings Plans to hide an inefficient architecture rather than fixing it.
- Cost alerts to a mailbox nobody reads. Alerts must reach a channel with an owner and an SLA.
- Letting Sandbox accounts connect to shared networks, so a runaway experiment cannot be cut off cleanly.
- Tag drift: renaming `environment` values in one repo only; tag policy compliance shows it.

## Worked example

A data team launches an EMR cluster. The SCP denies the create call for lack of a `cost-center` tag; the engineer sees the explicit message and adds the tag in the IaC (it had been missed because the workflow used a custom module). The cluster runs; on day 3 Cost Anomaly Detection flags a 4x daily spend on the `data-platform` cost center and posts to the team channel naming the service and the `service=feature-pipeline` tag. The team finds a retry loop writing duplicate shuffle data to S3 and fixes it the same day, saving an estimated USD 1,800 per day. Monthly, FinOps sees tag coverage at 98.6 percent and moves the team's steady baseline into the next Savings Plan purchase.

## Review questions a Bar Raiser will ask

- What does this service cost per unit of customer value today, and what will it cost at 10x?
- What fraction of this account's spend is untagged, and who owns that?
- Which commitments cover this workload, and what happens to them if you migrate to Graviton or serverless?
- How quickly does the owning team learn of a cost anomaly?
- What is the budget and who is paged at 100 percent forecast?

## Related pages

- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
- [Account Strategy and Landing Zone](account-strategy-and-landing-zone.md)
- [Preventive Guardrails (SCPs and IAM)](preventive-guardrails.md)
- [Infrastructure as Code Standards](infrastructure-as-code.md)
- [AWS Service Selection Guide](aws-service-selection-guide.md)
- [Well-Architected Reviews](well-architected-reviews.md)
