---
title: Azure Tagging and Cost Governance
labels: azure, tagging, cost, finops
status: draft
owner: TBD
---

Cloud spend is an engineering output, and an owner must exist for every dollar. This page applies the Cubic tag schema to Azure through Azure Policy, sets how Cost Management budgets and alerts reach teams, how commitments (reservations and savings plans) are reviewed, and how the FinOps cadence runs. It mirrors [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md) in the AWS section. The tag keys and allowed values are owned there so there is one schema across clouds; this page covers how Azure enforces them.

> **Tenet:** If a resource has no owner tag, it has no owner, and a resource with no owner is a cost and a risk nobody is managing.

## In 60 seconds

- **Why it matters:** Without tags, a forgotten cluster can run for weeks before the invoice shows it. Findings also cannot find an owner. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Tag every resource with owner, service, environment, cost-center and data-classification.
    2. Set tags in IaC, not by hand.
    3. Give each subscription a monthly budget with alerts at 50, 80 and 100 percent.
    4. Turn on cost anomaly alerts routed to the owning team.
    5. Leave commitment purchases to FinOps; review them monthly.
- **Start with:** [Azure Detective Guardrails](detective-guardrails.md) - tags are how findings reach their owners.

## Why this matters

Azure bills at subscription, resource group and resource level, and most teams discover their spend from a monthly invoice. By then a forgotten GPU cluster or a Log Analytics workspace ingesting every log category has been running for weeks. Tags, budgets, anomaly alerts and a regular review turn that into a daily conversation. Tags are also how findings find their owner (see [Azure Detective Guardrails](detective-guardrails.md)), so tagging quality is a security control as well as a cost one.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every taggable resource carries the five mandatory Cubic tags (`owner`, `service`, `environment`, `cost-center`, `data-classification`) with the allowed values defined in [Tagging and Cost Governance (AWS)](../04-aws-cloud-enforcement/tagging-and-cost-governance.md). | Policy initiative `Cubic tags` (Audit then Deny); tag coverage query in Resource Graph, target 98 percent |
| Must | Tags are applied in IaC at module or stack level, not by hand. | Bicep and Terraform checks for tag parameters in the pipeline (see [Azure Infrastructure as Code](infrastructure-as-code.md)); drift report |
| Must | Creating a resource group or a resource in a Landing Zone subscription without `owner` and `cost-center` is denied. | Policy `Deny` for required tags on resource groups; Policy `Modify` to inherit tags to resources; compliance report |
| Must | Subscription-level tags and resource group tags are inherited to resources by Policy `Modify` for the mandatory keys; tag inheritance is enabled in Cost Management so cost data carries them. | Policy remediation status; Cost Management tag inheritance setting verified by a quarterly check |
| Must | Allowed values for `environment` and `data-classification` are enforced by Policy; changes to `data-classification` go through a reviewed pull request. | Policy deny on invalid values; RBAC limiting `Microsoft.Resources/tags/write` for workload principals on protected tags where feasible |
| Must | Each subscription has a monthly Cost Management budget with notifications at 50, 80 and 100 percent actual and 100 percent forecast, sent to the owning team's action group. | Vending pipeline creates the budget; Resource Graph or API report of subscriptions without budgets |
| Must | Cost anomaly alerts are enabled per subscription and route to the owning team within 24 hours. | Alert rules in IaC; anomaly SLA report |
| Must | Commitments (reservations and savings plans) are reviewed monthly by FinOps against target coverage and utilization bands, with changes recorded. | Cost Management reservation and savings plan reports; monthly FinOps review record |
| Should | Azure Advisor cost recommendations and rightsizing suggestions are reviewed quarterly per team and either actioned or declined with a reason. | Advisor export to the team backlog; rightsizing dashboard |
| Must | Untagged or ownerless resources are escalated: ticket at day 0, owner chase at day 7, stop or quarantine in non-prod at day 14. | Policy compliance plus escalation job; weekly count |
| Should | Each service reports a unit cost (for example cost per 1,000 requests or per active customer) in its scorecard. | Scorecard metric derived from Cost Management export |
| Must | New services above the design-review cost threshold (owned by [Tagging and Cost Governance (AWS)](../04-aws-cloud-enforcement/tagging-and-cost-governance.md)) include an Azure cost estimate in the design document. | Design review checklist |
| Must | Cost Management data is exported daily to a storage account or the FinOps data store, so cost analysis is not limited to the portal retention and views. | Export definitions in IaC; freshness alert |
| Should | Non-production resources use auto-shutdown, scale-to-zero or schedule where the service supports it, and Dev/Test pricing only where the licensing terms permit it. | Policy audit on schedules; FinOps review. Verify Dev/Test pricing eligibility against current Microsoft terms. |
| Should | Azure Hybrid Benefit and other license entitlements are applied where Cubic holds eligible licenses, tracked by FinOps. | Cost Management license benefit report; license inventory |

## How it works

### Tag policy

Azure has no tag-policy object like the AWS Organizations one. The equivalent is a set of Azure Policy definitions in a single initiative:

- **Require a tag on resource groups** (Deny): the creation of an unlabeled container fails early.
- **Inherit a tag from the resource group or subscription** (Modify): fills in tags on resources automatically, so teams do not repeat themselves.
- **Allowed values for a tag** (Deny): stops `Prod` versus `prod` versus `production` from fragmenting reports.
- **Audit missing tags on resources** (Audit): the safety net, and the data source for the coverage metric.

Example to adapt: a Deny that restricts the `environment` tag to the approved list.

```json
{
  "properties": {
    "displayName": "Cubic - environment tag allowed values",
    "mode": "Indexed",
    "parameters": {
      "allowed": { "type": "Array", "defaultValue": ["prod", "stage", "dev", "sandbox"] }
    },
    "policyRule": {
      "if": {
        "allOf": [
          { "field": "tags['environment']", "exists": "true" },
          { "field": "tags['environment']", "notIn": "[parameters('allowed')]" }
        ]
      },
      "then": { "effect": "deny" }
    }
  }
}
```

Not every resource type supports tags, and some types are not covered by the `Indexed` mode. Verify the coverage for the resource types you use, and treat tag coverage as a percentage rather than an absolute. Some resources created by Azure itself (for example managed resource groups for AKS or Databricks) are tagged through the service and need specific handling.

Roll tag Policy out in the order Audit, Modify (inheritance), Deny. Starting with Deny in a mature subscription breaks every deployment that omitted a tag.

### The inheritance trap

Tags on a resource group are not automatically on its resources, and Cost Management does not automatically use them for resource-level allocation unless you enable tag inheritance. Two separate mechanisms exist and you want both:

1. **Policy `Modify`** to physically add the tag to resources (so searches, alerts and Defender recommendations see it).
2. **Cost Management tag inheritance** so cost records inherit subscription and resource group tags (so reports are right even for resources that cannot be tagged).

Verify the current behaviour of tag inheritance and the supported scopes in Azure documentation.

### Budgets and alerts

Cost Management budgets can be scoped to management groups, subscriptions or resource groups, with thresholds on actual and forecast spend and an action group. Create them in the vending pipeline so no subscription exists without one.

```bicep
resource budget 'Microsoft.Consumption/budgets@2023-05-01' = {
  name: 'budget-monthly'
  properties: {
    category: 'Cost'
    amount: monthlyAmount
    timeGrain: 'Monthly'
    timePeriod: { startDate: startDate }
    notifications: {
      actual80: {
        enabled: true
        operator: 'GreaterThan'
        threshold: 80
        thresholdType: 'Actual'
        contactGroups: [ actionGroupId ]
      }
      forecast100: {
        enabled: true
        operator: 'GreaterThan'
        threshold: 100
        thresholdType: 'Forecast'
        contactGroups: [ actionGroupId ]
      }
    }
  }
}

param monthlyAmount int
param startDate string
param actionGroupId string
```

Treat this as an example; check the current API version and notification properties. Budgets alert, they do not stop spend. Where a hard stop matters (Sandbox), wire the budget action group to an automation that disables or deletes the resources, and test it.

Anomaly alerts in Cost Management flag unusual spend patterns for a subscription or scope. They do not replace budgets: budgets catch the slow climb, anomaly alerts catch the sudden jump.

### Commitments

Azure offers two main compute commitment instruments, Reservations for specific resource types and Savings Plans for compute across a flexible set of services. Rules for Cubic:

- Commit only to steady-state baseline usage, measured over at least a quarter, and only after rightsizing.
- Review coverage and utilization monthly. Under-utilized reservations are waste; over-coverage reduces flexibility.
- Keep a mix of terms so you can respond to change. The exact terms, scopes (shared or single subscription) and exchange or cancellation policies change; the FinOps owner verifies them against current Azure documentation before each purchase.
- Commitments are made by FinOps, not teams. Teams inform the forecast, FinOps buys.
- Applying a commitment is a two-way door only until the term starts. Treat purchases as one-way doors in the approval process.

### FinOps cadence

| Cadence | Forum | What happens |
|---------|-------|--------------|
| Daily | Alerts | Budget and anomaly alerts routed to the owning team |
| Weekly | Team review | Top cost movers, untagged resources, unused resources |
| Monthly | FinOps review | Commitments coverage and utilization, forecast versus budget, anomaly log, unit cost trends |
| Quarterly | Business review | Rightsizing backlog, architecture changes with cost impact, Region and SKU decisions |

The metrics are in the [Metric Definitions](../08-operating-rhythm-and-metrics/metric-definitions.md) page: unit cost, tag coverage, commitment coverage and utilization, idle resource count. Do not invent a new definition here.

### Log and data cost

The biggest Azure surprises are rarely virtual machines. They are Log Analytics ingestion, data egress between Regions, premium storage tiers left behind, and always-on non-production environments. Include these in the monthly review explicitly. For logs, see the ingestion budget in [Azure Detective Guardrails](detective-guardrails.md). For architecture choices that move cost, see [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md).

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Reservations | Stable, specific SKU usage | Workloads likely to change family or Region | Lock-in; large discount |
| Savings plans | Stable compute spend with changing shape | Tiny baseline | Flexible; smaller discount than best-case reservations (verify current discounts) |
| Pay as you go | Spiky or uncertain workloads | Predictable baseline | Highest unit price |
| Policy Deny on missing tags | Mature environment | Day one in an existing estate | Deployment failures if rolled out blindly |
| Policy Modify inheritance | Always | Where resource-level tags must differ | Remediation tasks to manage |
| Budget with automation to stop | Sandbox | Production | Risk of an unwanted shutdown |

## Anti-patterns

> **Anti-pattern:** Buying a three-year reservation because the discount is large, before the workload has run for a quarter or been rightsized.

- Tags applied by hand in the portal, which are then overwritten or removed by the next deployment.
- A tag schema per team, so reports need a translation table.
- Budgets that alert to a mailbox of someone who left.
- Reading the monthly invoice as the primary cost control.
- Putting personal names in tags. Tags appear in exports and logs.
- Logging everything to Log Analytics "just in case".

## Worked example

A new Online subscription is vended with a monthly budget of TBD and alerts to the team's action group. In week three the budget alert at 80 percent fires with a forecast above 100 percent. The tag coverage report shows that the spike is in a resource group with no `service` tag. The Cost Management view by resource shows an App Service plan scaled up for a load test and never scaled down. The team scales it down, the anomaly alert clears, and the retrospective adds a schedule to the load test pipeline and a `expiry` tag to temporary environments. The commitment review that month holds the purchase because the baseline moved.

## Review questions a Bar Raiser will ask

- What does this workload cost per unit of business work, and how will we see it change?
- Show me tag coverage for this subscription, and what happens to an untagged resource at day 7.
- Where do budget alerts go, and who acknowledged the last one?
- What is the cost of the dominant component at 10 times the load?
- Which parts of this design are covered by a commitment, and what happens if we change SKU family next year?
- How much of this bill is logs and data transfer?

## Related pages

- [Azure Preventive Guardrails](preventive-guardrails.md)
- [Azure Detective Guardrails](detective-guardrails.md)
- [Azure Account and Subscription Strategy](account-and-subscription-strategy.md)
- [Tagging and Cost Governance (AWS)](../04-aws-cloud-enforcement/tagging-and-cost-governance.md)
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
- [Metric Definitions](../08-operating-rhythm-and-metrics/metric-definitions.md)
