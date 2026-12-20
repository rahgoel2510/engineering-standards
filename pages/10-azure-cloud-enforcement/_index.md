---
title: Azure Cloud Enforcement
labels: azure, enforcement, governance
status: draft
owner: TBD
---

Cubic is moving from Azure to AWS, and the [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md) section remains the reference for how we enforce cloud usage. This section gives Azure the same depth. It applies whenever a team runs a workload in Azure: because a product requires a Microsoft-native service, because a customer mandates Azure, because an acquisition arrives on Azure, or because a platform decision, recorded as an ADR, selects it. It does not make Azure a default. It makes Azure safe to use when it is chosen.

> **Direction:** Azure is the current state; AWS is the destination. Use this section to run Azure workloads safely while they exist and to see what must be matched on AWS. For the move itself, read [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).

Every standard here names the mechanism that verifies it: an Azure Policy assignment, a Defender for Cloud recommendation, an Entra ID setting held in code, a pipeline check. A standard without a mechanism is a wish, and wishes do not scale past a handful of teams.

> **Tenet:** Good intentions do not scale; mechanisms do. If a rule matters, a machine must enforce it before the change lands or detect it within hours after.

## In 60 seconds

- **Why it matters:** Azure runs workloads today, and a workload with no guardrails invites exposed data and surprise bills. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Read this page, then the account and subscription page.
    2. Check whether your workload runs on Azure or depends on an Azure service.
    3. Record in an ADR why Azure was chosen over the AWS default.
    4. Pick the right layer: prevent what is never fine, detect the rest.
- **Start with:** [Azure Account and Subscription Strategy](account-and-subscription-strategy.md) - nothing else makes sense without the hierarchy.

## How enforcement is layered

The four layers are the same as in AWS. Only the products change.

```diagram
title: Azure enforcement layers
stages: Layer 1 PREVENT ~ cannot be done | Layer 2 DETECT ~ found within minutes | Layer 3 REMEDIATE ~ fixed within SLA | Layer 4 GOVERN ~ decided, dated, owned
cols: Azure Policy deny and modify, RBAC, PIM, IaC policy gates | Defender for Cloud, Policy compliance, Activity Log, Sentinel | Remediation tasks, Logic Apps playbooks, tickets with SLA | Well-Architected reviews, exemptions registry, Bar Raiser decisions
```

Prefer a higher layer when the cost of a false positive is acceptable. Prevent what is never legitimate, detect what is sometimes legitimate, review what needs judgment.

## When to use this section

Read it before you do any of the following:

- Request an Azure subscription or a new Entra ID tenant.
- Design a workload that will run on Azure, including a workload that runs on AWS but depends on an Azure service such as Entra ID, Azure OpenAI or a Microsoft SaaS integration.
- Review a design that targets Azure, as an author or as a Bar Raiser.
- Ask for an exception to an Azure standard.

If your workload is AWS-only, you do not need this section. If it spans both clouds, you need both, and you must also have a written reason for the second cloud. Multi-cloud for its own sake is a standing cost: two sets of guardrails, two on-call skill sets, two sets of findings. The architecture committee expects that cost to be named in the design document.

## One-way and two-way doors on Azure

The expensive decisions on Azure are made early and are hard to undo. Treat them as one-way doors and take them through a design review (see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)).

| Decision | Door | Why |
|----------|------|-----|
| Number of Entra ID tenants | One-way | Subscriptions are bound to a tenant. Moving them between tenants is possible but disruptive: role assignments, managed identities and some resources do not survive. Verify against current Azure documentation before planning a transfer. |
| Management group hierarchy | Two-way, with friction | You can move subscriptions between management groups, but every Policy assignment inherited from the old parent changes at once. |
| Hub-spoke versus Virtual WAN topology | One-way | Re-platforming connectivity touches every spoke and every routing assumption. |
| Region choice for stateful data | One-way | Moving data across Regions is a migration project, and some services cannot be moved in place. |
| Policy effect `Deny` on a widely used resource type | Two-way, but it fails deployments | Roll back is quick; the blast radius while it is live is every deployment pipeline beneath the scope. |
| A single tag key and value convention | Two-way, expensive late | Retro-tagging at scale is a long project. |

## Pages in this section

| Page | What it decides | Rules |
|------|-----------------|---------|
| [Azure Account and Subscription Strategy](account-and-subscription-strategy.md) | Management groups, subscriptions, landing zone, Entra ID tenancy, break-glass | 10 rules |
| [Azure Preventive Guardrails](preventive-guardrails.md) | Azure Policy deny and modify, initiatives, RBAC, PIM, blocked Regions and SKUs | 15 rules |
| [Azure Detective Guardrails](detective-guardrails.md) | Defender for Cloud, Policy compliance, Activity Log, Log Analytics, Sentinel, alert routing | 15 rules |
| [Azure Infrastructure as Code](infrastructure-as-code.md) | Bicep and Terraform, deployment stacks, what-if, state, OIDC pipelines, drift | 15 rules |
| [Azure Security and Network Baselines](security-and-network-baselines.md) | Hub-spoke, Private Link, NSGs, Azure Firewall, Key Vault, managed identities, encryption, Front Door and WAF | 20 rules |
| [Azure Tagging and Cost Governance](tagging-and-cost-governance.md) | Tag policy, Cost Management budgets, commitments, FinOps | 15 rules |
| [Azure Well-Architected Reviews](well-architected-reviews.md) | Five pillars, review cadence, link to readiness review and Bar Raiser | 10 rules |
| [Azure Exceptions Process](exceptions-process.md) | Policy exemptions, expiry, approvals | 10 rules |
| [Azure Service Selection Guide](service-selection-guide.md) | Compute, data, messaging decisions and the AWS to Azure mapping | 10 rules |

## Reading order

1. **Everyone:** this page, then [Azure Account and Subscription Strategy](account-and-subscription-strategy.md). Nothing else makes sense without the hierarchy.
2. **Engineers building a workload:** [Service Selection Guide](service-selection-guide.md), [Security and Network Baselines](security-and-network-baselines.md), [Infrastructure as Code](infrastructure-as-code.md), then [Tagging and Cost Governance](tagging-and-cost-governance.md).
3. **Platform and security engineers:** [Preventive Guardrails](preventive-guardrails.md), then [Detective Guardrails](detective-guardrails.md).
4. **Tech leads and Bar Raisers:** [Well-Architected Reviews](well-architected-reviews.md) and [Exceptions Process](exceptions-process.md).

## How Azure maps to the AWS section

The structure is deliberately identical so a reviewer who knows one section can review the other. Where a rule is cloud-neutral (finding SLAs, exception durations, review cadence), the Azure page links to the AWS owner page and does not restate the number. One rule, one owner.

| AWS section page | Azure section page | Main concept translation |
|------------------|--------------------|--------------------------|
| Account Strategy and Landing Zone | Account and Subscription Strategy | AWS Organization and OUs map to the Entra ID tenant and management groups; AWS account maps to subscription; Control Tower maps to Azure Landing Zones |
| Preventive Guardrails (SCPs and IAM) | Preventive Guardrails | SCP deny maps to Azure Policy `deny`; permission boundary maps loosely to custom RBAC roles plus Policy; Identity Center permission sets map to Entra ID groups and PIM |
| Detective Guardrails | Detective Guardrails | Security Hub and GuardDuty map to Defender for Cloud and Sentinel; Config rules map to Policy compliance; CloudTrail maps to Activity Log |
| Infrastructure as Code | Infrastructure as Code | CDK maps to Bicep as the Azure-native option; CloudFormation stacks map to deployment stacks; Terraform is shared |
| Security and Network Baselines | Security and Network Baselines | VPC maps to VNet; PrivateLink maps to Private Link; KMS maps to Key Vault and Managed HSM; CloudFront and WAF map to Front Door and WAF |
| Tagging and Cost Governance | Tagging and Cost Governance | Tag policies map to Azure Policy tag rules; AWS Budgets map to Cost Management budgets; Savings Plans have a direct Azure equivalent |
| Well-Architected Reviews | Well-Architected Reviews | Six pillars in AWS; five in the Azure Well-Architected Framework |
| Cloud Exceptions Process | Exceptions Process | SCP exemption lists map to Policy exemptions with an expiry date |
| AWS Service Selection Guide | Service Selection Guide | Includes a service mapping table in both directions |

Two differences matter in practice. First, Azure Policy is both a preventive and a detective control: the same assignment can deny a deployment and report compliance on existing resources, so the preventive and detective pages cross-reference heavily. Second, Azure separates identity (Entra ID) from resource hierarchy (management groups and subscriptions). A tenant-level mistake is a different class of incident from a subscription-level one, and the standards treat them separately.

## Rules by page

Each page lists its own rules.

| Page | Must | Should | May | Total |
|------|------|--------|-----|-------|
| [Account and Subscription Strategy](account-and-subscription-strategy.md) | 9 | 1 | 0 | 10 |
| [Preventive Guardrails](preventive-guardrails.md) | 13 | 2 | 0 | 15 |
| [Detective Guardrails](detective-guardrails.md) | 12 | 3 | 0 | 15 |
| [Infrastructure as Code](infrastructure-as-code.md) | 12 | 3 | 0 | 15 |
| [Security and Network Baselines](security-and-network-baselines.md) | 18 | 2 | 0 | 20 |
| [Tagging and Cost Governance](tagging-and-cost-governance.md) | 11 | 4 | 0 | 15 |
| [Well-Architected Reviews](well-architected-reviews.md) | 7 | 3 | 0 | 10 |
| [Exceptions Process](exceptions-process.md) | 9 | 1 | 0 | 10 |
| [Service Selection](service-selection-guide.md) | 7 | 3 | 0 | 10 |

## A note on accuracy

Azure products are renamed, retired and re-priced faster than a handbook can be reviewed. This section names the real products and describes their documented behaviour, but it does not quote prices, quotas or limits that change. Where a number matters, the page says "verify against current Azure documentation" and names the owner who verifies it. Code samples are examples to adapt, not production templates; the platform team keeps the maintained versions in the landing-zone repository (location TBD).

## Open items

| Item | Owner |
|------|-------|
| Approved Azure Regions and paired DR Region | TBD, Platform Engineering |
| Entra ID tenant ownership and Global Administrator custody | TBD, Security |
| Management group naming prefix | TBD, Platform Engineering |
| Billing scope (EA or MCA) and subscription vending sponsor | TBD, FinOps |

## Related sections

- [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md) for the reference implementation of every layer.
- [Security Engineering](../01-engineering-practices/security-engineering.md) for application-level security practice.
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md) for pipeline design.
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md) for zone and multi-Region design.
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md) for sizing and unit economics.
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md) for how standards change.
