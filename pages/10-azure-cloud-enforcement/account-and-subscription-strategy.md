---
title: Azure Account and Subscription Strategy
labels: azure, landing-zone, management-groups, entra-id
status: draft
owner: TBD
---

This page defines how Cubic organizes Azure: one Entra ID tenant, a management group hierarchy that carries policy, one subscription per workload and environment, and subscriptions created only through a vending pipeline. It follows the Azure Landing Zones reference architecture from the Cloud Adoption Framework and adapts it to the same four-layer enforcement model as [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md) in the AWS section.

> **Tenet:** The hierarchy is the enforcement surface. Policy and RBAC flow down it, so a subscription in the wrong place is a guardrail that does not apply.

## In 60 seconds

- **Why it matters:** Without a clear hierarchy, one shared subscription (a billing and access boundary) means admin rights reach production data. A second tenant (a separate Entra ID sign-in directory) splits users and leavers. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Put every subscription under the Cubic management group, never the Tenant Root Group.
    2. Keep production and non-production in separate subscriptions.
    3. Create subscriptions only through the vending pipeline, never the portal.
    4. Keep two cloud-only break-glass accounts, with an alert on any sign-in.
    5. Make admin roles eligible in PIM (time-limited admin rights), activated with a reason.
- **Start with:** [Azure Preventive Guardrails](preventive-guardrails.md) - the Policy and role rules that flow down this hierarchy.

## Why this matters

In Azure, the subscription is the boundary for billing, quotas, networking defaults and most RBAC scoping. The management group is the boundary for policy inheritance. Teams that start with one shared subscription for everything find, a year later, that they cannot give a team admin rights without giving it access to production data, cannot attribute cost, and are close enough to a subscription-level quota that a noisy neighbour breaks a release. Splitting a subscription after the fact means redeploying resources, because most resources cannot move across subscriptions without constraints. Verify the current move support for each resource type against Azure documentation before you plan one.

The second failure is identity. Azure resources trust an Entra ID tenant. If two tenants exist because two teams each signed up for a trial, there are two sets of users, two sets of Conditional Access policies and no single place to revoke a leaver. Tenant sprawl is the Azure equivalent of AWS accounts outside the Organization.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | All Azure subscriptions belong to the single Cubic production Entra ID tenant and sit under the Cubic management group hierarchy defined on this page. No subscriptions parked directly under the Tenant Root Group. | Scheduled job listing subscriptions (Azure Resource Graph, `resourcecontainers`) whose management group ancestry does not include the Cubic root; alarm on any result |
| Must | Production and non-production workloads run in separate subscriptions. A production subscription holds one workload (or one tightly coupled product), never several unrelated workloads. | Subscription vending pipeline enforces one workload per subscription; quarterly review of the subscription registry |
| Must | Subscriptions are created only through the subscription vending pipeline, which places them in the correct management group and applies the baseline. | Azure RBAC: no human or team principal holds the subscription creation right on the billing scope; Activity Log alert on subscription creation not made by the vending identity |
| Must | The hierarchy follows the Azure Landing Zones shape: a Cubic root management group, Platform (Identity, Management, Connectivity), Landing Zones (Corp, Online), Sandbox and Decommissioned. Any deviation is an ADR. | Management group tree exported from Resource Graph and diffed against the landing-zone repo in CI |
| Must | A dedicated Management subscription holds the central Log Analytics workspace, Automation, Sentinel and the Activity Log archive. Workload principals have no write access beyond diagnostic settings delivery. | Policy assignment `deployIfNotExists` for diagnostic settings; RBAC audit showing zero workload role assignments on the Management subscription |
| Must | The Entra ID tenant has at least two cloud-only break-glass accounts, protected with phishing-resistant authentication, excluded from no more than the minimum set of Conditional Access policies, and monitored for any sign-in. | Sentinel analytic rule alerting on any sign-in by the break-glass accounts; quarterly test record in the access register |
| Must | Standing Owner and User Access Administrator roles at management group scope and above are held by no human. Privileged roles are Eligible in Privileged Identity Management (PIM) and activated with justification. | PIM configuration exported to Git and compared with the live tenant; Entra ID access reviews on Eligible assignments |
| Must | Each subscription has a registered owner team, cost center, environment and data classification in the subscription registry and as tags on the subscription. | Policy `modify` or vending-pipeline output; Resource Graph query for subscriptions missing tags |
| Should | Sandbox subscriptions have a spend cap through budgets with automation, a restricted Policy set that blocks connectivity to Corp, and an auto-expiry date. | Budget and Policy assignments in vending stack; weekly expiry report |
| Must | Decommissioned subscriptions move to the Decommissioned management group, are disabled before deletion, and are retained disabled for a period set by Security (TBD) before deletion. | Management group membership check; deletion approvals in the change log |

## How it works

### The hierarchy

```diagram
title: Management group hierarchy (Azure Landing Zones shape)
stages: Tenant Root Group ~ not assigned to directly | Cubic root ~ baseline Policy and RBAC | Platform ~ shared services | Landing Zones ~ workloads
cols: Identity | Management | Connectivity | Corp (private, hybrid) | Online (internet facing) | Sandbox | Decommissioned
band: One subscription per workload and environment sits under Corp or Online
```

Assign to the Cubic root management group, not the Tenant Root Group. The Tenant Root Group is hard to reorganize and any assignment there applies to every subscription in the tenant, including ones you have not met yet. Keep it nearly empty, and restrict who can assign at that scope.

The intermediate hierarchy should be shallow. Management group depth is limited (verify the current depth and count limits against Azure documentation), and deep trees make inheritance hard to reason about. The Azure Landing Zones guidance recommends organizing by what policy needs, not by the org chart. A team reorganization should never require moving subscriptions.

### What lives where

| Management group | Holds | Policy character |
|------------------|-------|------------------|
| Cubic root | Nothing directly | Baseline: allowed Regions, required diagnostic settings, Defender for Cloud plans, tag rules, security benchmark initiative |
| Platform / Identity | Domain controllers or identity services, if any are needed | Tighter network and RBAC rules |
| Platform / Management | Log Analytics, Sentinel, Automation, backup vaults for shared use | Restricted RBAC; no workload access |
| Platform / Connectivity | Hub VNet or Virtual WAN, Azure Firewall, DNS, ExpressRoute or VPN | Network-change role limited to the network team |
| Landing Zones / Corp | Workloads that need private connectivity to other workloads or on-premises | Deny public IPs on most resource types; private endpoint required |
| Landing Zones / Online | Internet-facing workloads | Front Door and WAF requirement; public access allowed only through approved ingress |
| Sandbox | Experiments | Relaxed, isolated, budget-capped, auto-expiring |
| Decommissioned | Disabled subscriptions awaiting deletion | Deny all create actions |

### Subscription vending

A request for a subscription is a pull request, not a ticket. The vending pipeline reads a small definition file (owner team, environment, cost center, data classification, management group) and does the following:

1. Creates the subscription through the supported subscription alias mechanism on the billing scope. The billing agreement type (Enterprise Agreement or Microsoft Customer Agreement) determines the exact permissions required; the billing sponsor is TBD.
2. Places the subscription in the target management group.
3. Applies the baseline: budget, Defender for Cloud plans, diagnostic settings, resource group layout, default RBAC groups.
4. Registers resource providers that the workload needs, and no more.
5. Creates a workload identity with a federated credential for the team's deployment pipeline (see [Azure Infrastructure as Code](infrastructure-as-code.md)).
6. Writes the subscription to the registry.

The Azure Landing Zones Bicep and Terraform accelerators, and the Azure Verified Modules they use, give you a starting point. Pin module versions, review changes to them like any dependency, and do not fork them without a recorded reason.

### Entra ID tenancy

Cubic uses one production tenant. Rules of thumb:

- **One tenant for production and corporate identity.** Guests (B2B) are used for partners. Customer identities, if needed, belong in a separate customer-facing identity product with its own design, not in the workforce tenant.
- **A separate lab tenant is allowed for testing tenant-level changes** (Conditional Access, PIM settings, connectors). It holds no production data and no production subscriptions. Treat any change that could lock out administrators as something to try in the lab first.
- **Groups, not users, in role assignments.** Assign Azure RBAC roles to Entra ID security groups, with membership owned by the team and reviewed through access reviews.
- **Workload identities, not secrets.** Pipelines and services use managed identities or federated credentials. See [Azure Security and Network Baselines](security-and-network-baselines.md).
- **Conditional Access** requires phishing-resistant multifactor authentication for administrators, and compliant devices for privileged activation. The exact policy set is owned by Security (TBD) and held as code where the tooling supports it.

Creating a second production tenant is a one-way door. It needs a design review and a written reason that a management group and subscription boundary cannot satisfy.

### Break-glass access

Break-glass accounts exist for the day Entra ID, a federated identity provider or Conditional Access is itself broken. Follow Microsoft's emergency access guidance (verify the current version) and add these Cubic rules:

- At least two accounts, cloud-only, on the tenant's initial domain, not tied to a person.
- Strong credentials such as FIDO2 security keys or certificate-based authentication, stored in separate physical locations under dual control.
- Permanent Global Administrator is the one accepted exception to the rule that no human holds standing owner access, and only for these accounts.
- Every sign-in raises a high-severity alert to the on-call security engineer and the director (see [Azure Detective Guardrails](detective-guardrails.md)).
- Tested on a schedule, with the test recorded, and the credentials rotated after every use.

This is the same idea as the AWS break-glass role in the AWS section: the exception is allowed because it is rare, loud and recorded.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| One subscription per workload and environment | Default | Hundreds of tiny workloads with identical risk | More subscriptions to vend and track; automated by the pipeline |
| Shared subscription per product with resource group boundaries | A product has many small components with one owner | Different data classifications or different on-call teams | Quota and RBAC blast radius is shared |
| Single tenant | Default | Hard regulatory or contractual isolation of identity | Single place for a tenant-level mistake |
| Second tenant | Acquired company awaiting consolidation; regulatory isolation | Convenience | Duplicate identity governance, duplicate break-glass, no shared policy |
| Management groups by workload risk class | Policy differences follow risk | Org chart changes frequently | Needs a rule for where borderline workloads go |

## Anti-patterns

> **Anti-pattern:** Assigning Azure Policy at the Tenant Root Group "to be safe". One bad assignment then applies to subscriptions the platform team does not know about, and fixing it requires tenant-level rights.

- Creating subscriptions in the portal "just this once". The subscription skips the baseline and the registry, and nobody finds it until the invoice arrives.
- Treating resource groups as the isolation boundary for production and non-production. Policy exemptions, quotas and role assignments leak across them.
- Granting Contributor or Owner at the subscription to a whole team group for convenience, then relying on tags to limit damage.
- Break-glass accounts that are exempted from monitoring "because they never sign in".
- Management groups mirroring the org chart, so a reorganization becomes a policy change.
- Per-team Entra ID tenants created for trials, with real data later loaded into them.

## Worked example

A product team asks for Azure to host a partner-facing integration because the partner requires a Microsoft-native identity flow. The tech lead files an ADR with the reason for Azure (see the [Azure Service Selection Guide](service-selection-guide.md) for the decision), then opens a vending pull request for `partner-integration-prod` in Landing Zones / Online and `partner-integration-nonprod` in Landing Zones / Corp. The pipeline creates both, applies the baseline, and creates the pipeline identity. The first deployment fails with a Policy deny because the Bicep file requests a Region outside the approved list. That is the system working: the team fixes the template and moves on without a ticket.

## Review questions a Bar Raiser will ask

- Which management group is this subscription in, and which Policy assignments will it inherit? Show me the effective assignments.
- What happens if the Entra ID tenant is unavailable or Conditional Access locks out administrators? Who can get in, and when did we last test it?
- Who can create a subscription outside the pipeline? How would we know?
- Is this a one-way door (tenant, Region, topology), and where is the ADR?
- What is the blast radius of one compromised owner-level role assignment on this subscription?
- Where does this subscription's cost go, and who gets the budget alert?

## Related pages

- [Azure Cloud Enforcement](_index.md)
- [Azure Preventive Guardrails](preventive-guardrails.md)
- [Azure Infrastructure as Code](infrastructure-as-code.md)
- [Azure Exceptions Process](exceptions-process.md)
- [Account Strategy and Landing Zone (AWS)](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
