---
title: Azure to AWS Service Mapping
labels: migration, azure, aws, services, mapping
order: 3
status: draft
owner: TBD
---

This page maps common Azure services to their usual AWS equivalents. It also lists the main differences to watch. Use it as a starting point for design, not as a final answer.

Service names, features and limits change often. Verify every row against current AWS and Azure documentation before you design on it. This page states no prices and no quotas. Where two services are only roughly alike, the table says "approximate".

> **Tenet:** Similar names hide different behaviour. Map the job the service does, then check how it does it.

## In 60 seconds

- **Why it matters:** Similar names hide different behaviour. A team that swapped Service Bus for an AWS queue lost message ordering and processed orders twice.
- **What you do:**
    1. List every Azure service the workload uses.
    2. Name its AWS target and mark the match exact, approximate or none.
    3. For approximate matches, write the difference, the impact and the fix.
    4. Run a proof of concept where ordering, identity or consistency differ.
    5. Record a verified-on date and a documentation link.
- **Start with:** [Landing Zone and Guardrails First](landing-zone-and-guardrails-first.md) - what must exist before anything moves.

## Why this matters

A team moves a queue-based workflow from Azure Service Bus to an AWS queue. The names look alike, so they swap the client library and ship. In production, messages that relied on Service Bus sessions for strict ordering arrive out of order. Orders are processed twice for one customer. The fix is a redesign they could have done in week one, had the mapping noted that session ordering needs a different approach on AWS.

A mapping table prevents some of this. It does not prevent all of it, so each design also needs a review of behaviour, not names.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each design document for a migrating workload lists every Azure service in use, its AWS target, and whether the match is exact, approximate or none. | Design review checklist; [design document template](../09-templates/design-document-template.md) |
| Must | For each approximate or none match, the document states the behaviour difference, the impact and the mitigation. | Reviewer check; ARC sign-off |
| Must | Target AWS services are chosen using the [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md); a service outside the approved list needs an exception. | Design review; exception registry |
| Must | Mapping claims are verified against current vendor documentation, with the check date and document link recorded in the design. | Design document "verified on" field |
| Should | Teams run a short proof of concept on any approximate match that affects ordering, consistency, identity or latency, before committing the wave plan. | PoC note attached to the ADR |
| Should | Cross-team mapping decisions that repeat, such as the choice for managed containers, are captured once as an ADR and reused. | ADR log |
| May | A team may keep an Azure-only managed service during coexistence, if the dependency is recorded, time-boxed and visible in the programme report. | Retain list in the inventory |

## How it works

### The mapping table

Match quality: **Exact** means same job and similar behaviour. **Close** means same job with notable differences. **Approximate** means the pieces differ in shape, so design work is needed.

| Azure service | Usual AWS equivalent | Match | Main differences to watch |
|---------------|----------------------|-------|---------------------------|
| Entra ID (identity provider) | AWS IAM Identity Center for people; AWS IAM roles for workloads; Amazon Cognito for customer sign-in | Approximate | Entra ID is one directory for people, apps and devices. On AWS the jobs are split across services. Many teams keep the corporate identity provider and federate it. See [Identity and Network Migration](identity-and-network-migration.md). |
| AKS (managed Kubernetes) | Amazon EKS | Close | Cluster add-ons, node management, ingress controllers and identity binding for pods differ. Network plugin choices differ. |
| App Service | AWS Elastic Beanstalk, AWS App Runner, or containers on Amazon ECS | Approximate | No single exact match. Pick by how much control the app needs. Deployment slots have no direct equivalent. |
| Azure Functions | AWS Lambda | Close | Trigger and binding models differ. Runtime versions, timeouts and concurrency control differ. |
| Container Apps | Amazon ECS on AWS Fargate, or AWS App Runner | Approximate | Scaling rules and built-in sidecar features differ. Check event-driven scaling needs. |
| Azure SQL Database | Amazon RDS for SQL Server, or Amazon Aurora if the engine is changed | Close | Feature support, failover behaviour, maintenance windows and licensing differ. Engine change is a refactor. |
| Cosmos DB | Amazon DynamoDB, or Amazon DocumentDB depending on the API used | Approximate | Consistency levels, partitioning, indexing and query model differ. Multi-region write behaviour differs. Needs a data model review. |
| Blob Storage | Amazon S3 | Close | Access tiers, naming, versioning and lifecycle rules differ. Hierarchical namespace behaviour differs from S3 prefixes. |
| Service Bus | Amazon SQS, Amazon SNS and Amazon MQ, chosen by feature | Approximate | Sessions, dead-lettering, duplicate detection and topics split across several AWS services. |
| Event Hubs | Amazon Kinesis Data Streams, or Amazon MSK | Close | Partitioning, retention, consumer models and Kafka compatibility differ. |
| Key Vault | AWS KMS for keys; AWS Secrets Manager for secrets | Approximate | One Azure service covers keys, secrets and certificates. AWS splits them, and certificates use AWS Certificate Manager. |
| Monitor and Log Analytics | Amazon CloudWatch, AWS CloudTrail and CloudWatch Logs Insights | Approximate | Query language, retention, alert rules and cost model differ. Dashboards and alerts must be rebuilt. |
| Azure DevOps pipelines | AWS CodePipeline and CodeBuild, or keep the current tool | Approximate | See [CI/CD port](application-refactoring-and-cicd-port.md). Many teams keep Azure DevOps or move to another tool and deploy to AWS from it. |
| Bicep and ARM templates | AWS CDK, AWS CloudFormation or Terraform | Approximate | No automatic converter should be trusted. Rewrite and test. See [Infrastructure as Code](../04-aws-cloud-enforcement/infrastructure-as-code.md). |
| Azure Policy | AWS Organizations service control policies, AWS Config rules and CloudFormation Guard | Approximate | Azure Policy is one engine. AWS uses preventive and detective tools side by side. See [Preventive Guardrails](../04-aws-cloud-enforcement/preventive-guardrails.md). |
| Virtual Network and ExpressRoute | Amazon VPC, AWS Direct Connect, AWS Transit Gateway | Close | Address planning, routing, subnet scope and private endpoint models differ. |
| Front Door | Amazon CloudFront with AWS WAF, plus Route 53 for routing | Approximate | Global routing, WAF rules and caching features are split. Compare rule sets one by one. |
| API Management | Amazon API Gateway | Approximate | Policies, developer portal and product concepts differ. Some policy logic moves into code. |

### How to read the difference column

The differences fall into a few patterns.

- **One service becomes several.** Key Vault, Service Bus and Entra ID are examples. Plan for more than one component and more than one owner.
- **Same feature, different edge cases.** Ordering, retries, consistency and timeouts. Test these.
- **Different security model.** Roles, scopes and policy engines differ. Do not copy permissions one to one.
- **Different operating model.** Alerts, logs, deployments and upgrades are done in different tools.

```diagram
title: Mapping decision flow
caption: For each Azure service in a workload
stages: List ~ every Azure service the workload uses | Match ~ pick the AWS candidate from this page | Check ~ read current docs for both sides | Test ~ proof of concept if approximate | Record ~ ADR or design note with differences
band: Anything outside the approved AWS list needs an exception first
```

### Where equivalence is weakest

Spend extra review time on these areas.

1. **Identity.** Entra ID roles, groups and app registrations do not map line by line.
2. **Data stores with strong guarantees.** Cosmos DB consistency levels and Service Bus sessions are two examples.
3. **Policy and governance.** Azure Policy assignments do not translate into guardrails automatically. The AWS section already has the target rules.
4. **Monitoring.** Queries, alerts and dashboards are rebuilt. Budget time for this; it is often missed.
5. **Global edge.** Front Door rules and API Management policies carry business logic that is easy to forget.

## Worked example

A team runs an App Service web app, an Azure SQL database, Blob Storage and Key Vault. The design document table reads: App Service to containers on ECS with Fargate (approximate, no deployment slots, so use a canary deploy instead); Azure SQL to RDS for SQL Server (close, check feature list, check failover behaviour); Blob Storage to S3 (close, rebuild lifecycle rules); Key Vault to Secrets Manager and KMS (approximate, secrets and keys have separate owners). A short proof of concept confirms the canary deploy. An ADR records the container choice for reuse by later teams. All claims carry a "verified on" date.

## Try it

1. List the Azure services your workload uses. Use the resource inventory, not memory.
2. Fill in the three columns: target, match quality, difference.
3. Pick the weakest match and write a half-page note on what could break and how you would test it.

## Anti-patterns

> **Anti-pattern:** Searching for the AWS service with the same name and moving on. Names are marketing; behaviour is the contract.

- Treating an approximate match as exact.
- Copying Azure role assignments into AWS policies line by line.
- Rebuilding dashboards last, after cutover.
- Relying on a conversion tool for Bicep with no review.
- Citing this page as the proof. It is a map, not the source.

## Review questions

- Which rows in your mapping are approximate and what changes?
- Where did you verify the claim, and on what date?
- Which behaviour does your workload depend on that the target may not provide?
- What did the proof of concept show?

## Related pages

- [Azure to AWS Migration](_index.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
- [Azure Service Selection Guide](../10-azure-cloud-enforcement/service-selection-guide.md)
- [Multi-Cloud Portability and Vendor Risk](../02-system-design/multi-cloud-portability-and-vendor-risk.md)
- [Migration Strategy and Waves](migration-strategy-and-waves.md)
