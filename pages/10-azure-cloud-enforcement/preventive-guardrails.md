---
title: Azure Preventive Guardrails
labels: azure, policy, rbac, pim, guardrails
status: draft
owner: TBD
---

Preventive guardrails make a class of mistake impossible rather than merely discouraged. In Azure they come in two forms: Azure Policy, which evaluates resource requests and existing resources against rules (deny, modify, audit), and identity controls, which are Azure RBAC role design, Entra ID Privileged Identity Management (PIM) and Conditional Access. This page gives the Policy baseline, the RBAC and PIM standards, and the rules for changing them safely. It mirrors [Preventive Guardrails (SCPs and IAM)](../04-aws-cloud-enforcement/preventive-guardrails.md) in the AWS section.

> **Tenet:** A deny policy at a management group is a one-way door for every team beneath it. Write it narrowly, test it in audit mode, then in a canary scope, and never let an engineer discover it in production at 2 a.m.

## In 60 seconds

- **Why it matters:** A stolen owner-level role could open storage to the internet or switch off logging. Policy makes those moves impossible or loud. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Assign the baseline Azure Policy at the Cubic root, managed as code.
    2. Allow resources only in approved Regions.
    3. Deny public blob access and require HTTPS on storage accounts.
    4. Test a new deny in audit mode, then a canary scope, then everywhere.
    5. Keep standing human access at Reader; make Owner eligible in PIM (time-limited admin rights).
- **Start with:** [Azure Detective Guardrails](detective-guardrails.md) - it catches what prevention cannot stop.

## Why this matters

A realistic worst case in Azure is a compromised owner-level role on a workload subscription. The attacker's first moves are to create resources in a Region you do not watch, open a storage account to the internet, add a role assignment that survives the cleanup, and turn off the diagnostics that would show it. Policy can make the first three impossible or loud, and PIM shrinks how often anyone holds the rights to try. Preventive controls are also cheap to operate: a deny that works produces no findings and no tickets. The cost is paid at design time, in the pipeline, which is where we want it.

One Azure-specific point: Azure Policy is not an identity control. A deny effect blocks a resource operation that violates a rule; it does not stop a principal from reading data they should not read. Policy and RBAC answer different questions and you need both.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | The baseline Policy initiatives below are assigned at the Cubic root management group (or each non-Sandbox child) and managed as code through a pipeline. | CI job that compares live assignments (Resource Graph `policyresources`, or the Policy REST API) with the Git repo; drift alert |
| Must | Resources can be created only in approved Regions (list TBD, plus a paired DR Region TBD), with documented exceptions for global resources. | Policy `Allowed locations` assigned with `Deny`; Resource Graph weekly query for resources outside approved Regions, expected zero |
| Must | Storage accounts deny public blob access, require secure transfer (HTTPS) and a minimum TLS version, and deny shared key access unless an exception is recorded. | Built-in Policy definitions for those settings in the baseline initiative, effect Deny; Defender for Cloud recommendations |
| Must | Data services (SQL, Cosmos DB, Key Vault, Storage, Service Bus, Event Hubs and others in the data-plane list TBD) deny public network access in Corp subscriptions and require private endpoints. | Policy assignments with Deny or `DeployIfNotExists`; Defender for Cloud network recommendations |
| Must | Security tooling (diagnostic settings to the central workspace, Defender for Cloud plans, Activity Log export) is deployed by Policy and cannot be removed by workload principals. | `DeployIfNotExists` and `DenyAction` assignments; custom RBAC role without `Microsoft.Insights/diagnosticSettings/delete` for workload principals; alert on denied attempts |
| Must | Resources that support it require managed identities rather than stored credentials: no connection strings with keys in app settings where an identity-based connection exists. | Policy audit (Deny for new resources once the exception count is zero); code scan in CI |
| Should | Virtual machine and managed disk SKUs are restricted to an approved list in Prod and NonProd landing zones; GPU or very large SKUs require an exception. | Policy `Allowed virtual machine size SKUs` (Deny); Cost Management anomaly review |
| Must | Policy changes follow the change procedure on this page: audit mode first, canary scope, soak period, two Platform Security reviewers. | Pull request template and required reviewers on the Policy repo; `enforcementMode` recorded in assignment history |
| Must | Standing human role assignments at subscription scope or above are limited to Reader. Contributor, Owner and User Access Administrator are Eligible in PIM only. | PIM role settings exported to Git; Entra ID access review; Sentinel rule for permanent assignments of privileged roles |
| Must | PIM activation for privileged roles requires justification, multifactor authentication and a maximum activation duration of 4 hours (1 hour for Owner and User Access Administrator); Owner activations require approval. | PIM role settings in Git; exported audit history |
| Must | Role assignments are made to Entra ID groups, not to individual users, except for break-glass accounts. | Resource Graph or Azure Authorization query for user principals with role assignments; weekly report |
| Must | Custom roles and role assignments that include `Microsoft.Authorization/roleAssignments/write` are limited to the vending pipeline and the platform team; teams that need to grant access use the delegated-assignment pattern below. | Custom role definitions in Git; Policy audit of role assignment conditions; Activity Log alert on role assignment writes outside the pipeline |
| Must | Resources tagged `exception-id` have a matching exemption record with an expiry date; untracked exemptions are removed. | Daily job compares Policy exemptions to the registry; see [Azure Exceptions Process](exceptions-process.md) |
| Should | Policy `modify` and `append` effects are used for defaults (tags, diagnostic settings); Deny is used for conditions that are never legitimate. | Initiative review at the quarterly governance meeting |
| Must | Service principals and app registrations used by workloads have no client secrets or certificates with expiry beyond TBD days; federated credentials or managed identities are preferred. | Entra ID app credential report in Sentinel or a scheduled Graph query; Defender for Cloud identity recommendations |

## How it works

### Policy mechanics you must know

- **Effects.** A Policy definition carries an effect. The ones that matter for guardrails are `Deny`, `Audit`, `Modify`, `Append`, `DeployIfNotExists`, `AuditIfNotExists`, `DenyAction` and `Disabled`. Check current documentation for the evaluation order and which effects apply to which operations.
- **Scope and inheritance.** An assignment at a management group applies to every subscription beneath it, including ones created later. Assignments inherit down, never up.
- **Initiatives.** An initiative (policy set) groups definitions so you assign, exempt and report on them as a unit. Our baseline is one custom initiative that includes the Microsoft cloud security benchmark built-ins plus Cubic's own definitions.
- **Enforcement mode.** An assignment can run with enforcement `DoNotEnforce`. The rule is evaluated and reported but nothing is blocked. This is how you test a deny safely.
- **Managed identity and remediation.** `Modify` and `DeployIfNotExists` assignments need a managed identity with the roles to make the change. Existing non-compliant resources are corrected by a remediation task, not automatically. Newly created or updated resources are handled at request time.
- **Exemptions.** Exemptions are scoped to a resource or resource group or subscription, carry a category (Waiver or Mitigated) and can have an expiry date. They are the only sanctioned way to relax an assignment. See [Azure Exceptions Process](exceptions-process.md).
- **Limits.** There are limits on definitions, assignments, initiative size and rule complexity. Verify against current Azure documentation and plan the initiative layout around them.

### Baseline rule 1: allowed Regions

Example to adapt. A parameterised custom definition (or the built-in `Allowed locations`) with a deny effect. Keep the Region list in one parameter file in the Policy repo.

```json
{
  "properties": {
    "displayName": "Cubic - allowed locations",
    "mode": "Indexed",
    "parameters": {
      "listOfAllowedLocations": { "type": "Array" }
    },
    "policyRule": {
      "if": {
        "allOf": [
          { "field": "location", "notIn": "[parameters('listOfAllowedLocations')]" },
          { "field": "location", "notEquals": "global" }
        ]
      },
      "then": { "effect": "deny" }
    }
  }
}
```

Some resource types have no `location` or use `global`. Test against your real resource inventory in `DoNotEnforce` first. If you adopt the built-in `Allowed locations` definition instead, read its documented behaviour on resource groups and global resources before relying on it.

### Baseline rule 2: deny public network access, with a private endpoint expectation

Many services expose a `publicNetworkAccess` property. The pattern below is an example; the alias name differs per resource provider, so look it up (the Policy alias list) before you write the rule.

```json
{
  "properties": {
    "displayName": "Cubic - deny public network access on storage accounts",
    "mode": "Indexed",
    "policyRule": {
      "if": {
        "allOf": [
          { "field": "type", "equals": "Microsoft.Storage/storageAccounts" },
          { "field": "Microsoft.Storage/storageAccounts/publicNetworkAccess", "notEquals": "Disabled" }
        ]
      },
      "then": { "effect": "deny" }
    }
  }
}
```

Corp landing zones get this at Deny. Online landing zones get it as Audit plus a documented ingress path (Front Door, Application Gateway), because internet-facing workloads legitimately have public front doors but their data stores should not.

### Baseline rule 3: tag inheritance with Modify

Modify is how you set defaults without bothering teams. Example: copy the `cost-center` tag from the resource group when missing. Tag design is on [Azure Tagging and Cost Governance](tagging-and-cost-governance.md).

```json
{
  "policyRule": {
    "if": { "field": "tags['cost-center']", "exists": "false" },
    "then": {
      "effect": "modify",
      "details": {
        "roleDefinitionIds": [
          "/providers/Microsoft.Authorization/roleDefinitions/<contributor-role-guid>"
        ],
        "operations": [
          { "operation": "addOrReplace", "field": "tags['cost-center']",
            "value": "[resourceGroup().tags['cost-center']]" }
        ]
      }
    }
  }
}
```

Use the least privileged role that can write tags rather than Contributor, where one fits. The GUID above is a placeholder.

### RBAC and PIM standards

| Topic | Standard | Mechanism |
|-------|----------|-----------|
| Human access | Entra ID groups mapped to roles at the narrowest scope; no direct user assignments | Resource Graph query |
| Privileged access | Eligible through PIM, activated with justification and MFA | PIM settings in Git |
| Machine access | Managed identities or federated credentials; no secrets in pipelines | See [Azure Infrastructure as Code](infrastructure-as-code.md) |
| Least privilege | Built-in roles first; custom roles only when no built-in fits, held in Git | Custom role repo; quarterly access review |
| Delegated assignment | Team leads may assign a named list of roles within their own subscription, using a role-assignment condition that limits which roles and principal types may be assigned | Role assignment condition (ABAC for delegation) in the vending stack; verify current syntax in Azure documentation |
| Deny assignments | Prefer Policy `DenyAction` and deployment stack deny settings; do not rely on hand-made deny assignments | Deployment stack deny settings, covered in the IaC page |
| Conditional Access | Admin roles require phishing-resistant MFA and a compliant device | CI-reviewed Conditional Access export; owner Security (TBD) |

PIM requires the appropriate Entra ID licensing. Verify licence requirements with the identity owner before committing to a rollout date.

### Blocked Regions and SKUs

Region and SKU restrictions are cost and risk controls. They are not a data-residency control on their own; residency requires a documented design, verified against how each service stores and replicates data.

- Keep the approved Region list short. Add a Region through a pull request with the reason, the service availability check, and the DR pairing. Verify which services are available in a Region against current Azure documentation, because availability and zone support vary.
- For SKUs, deny categories (for example very large or GPU virtual machine sizes) rather than listing every acceptable size. Keep an allow list for the VM families the platform supports and review it with FinOps.
- Quota is not a guardrail. Quotas can be raised on request. Use Policy.

### Changing a Policy safely

1. Pull request in the Policy repo with the definition diff, the reason, and a Resource Graph or Activity Log query showing which existing resources and recent deployments would be affected.
2. Assign with `DoNotEnforce` at the target scope and review compliance results for at least 7 days. Teams see the impact in the compliance view before anything is blocked.
3. Switch to enforcement in a canary management group (a few non-critical subscriptions) and soak for 7 days. Watch Activity Log for `RequestDisallowedByPolicy` errors.
4. Two Platform Security reviewers approve. Roll out to NonProd, then Prod, at least 48 hours apart.
5. Keep a tested one-command rollback: set the assignment back to `DoNotEnforce`, which is faster and safer than deleting it.

Pipelines should surface the `RequestDisallowedByPolicy` message and the policy name in the failure output, so a developer sees the rule and the owner without opening a ticket.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Policy Deny | The condition is never legitimate in this scope | The condition is legitimate for some teams (use Audit and an exemption path) | Zero runtime cost; failed deployments teach by friction |
| Policy Modify or DeployIfNotExists | A default can be applied safely | The change could alter behavior (for example, network rules) | Remediation tasks and managed identity roles to maintain |
| Policy Audit | Discovering the blast radius first | Harm occurs at the instant of the call | Findings and SLAs |
| PIM Eligible roles | Any privileged human access | Break-glass accounts, which must work when PIM does not | Activation friction; licence cost |
| Custom RBAC role | No built-in role fits | A built-in role is close enough | Roles must be reviewed as Azure adds permissions |
| Policy exemption with expiry | Time-boxed exceptions | Permanent special cases (change the standard instead) | Weakens the baseline for that scope |

## Anti-patterns

> **Anti-pattern:** Switching a new Deny assignment on at the root on a Friday because it passed in a single dev subscription. Every pipeline in the tenant now fails, and the people who can roll it back are the people who wrote it.

- Hand-edited Policy assignments in the portal. They drift, cannot be reviewed and cannot be rolled back.
- Region deny without handling global resources, breaking deployments of Front Door, DNS or Entra ID dependent resources.
- Exemptions with no expiry date, scoped to a whole subscription "for now".
- Granting Owner to a pipeline identity so that it can assign roles, when a scoped delegated-assignment condition would do.
- Relying on Azure Policy to protect data. Policy governs resource configuration, not who reads a blob.
- Using tags set by workload principals as the condition for a security decision, when those same principals can change the tag.

## Worked example

During a drill, a red team gets an Owner activation on `payments-ledger-prod` and tries three things: delete the diagnostic setting that sends the Activity Log to the central workspace, create a storage account with public blob access in a Region outside the approved list, and add a permanent Owner assignment for a new user. The diagnostic setting deletion fails under a `DenyAction` assignment, the storage account is rejected twice by Policy (Region and public access), and the role assignment write triggers a Sentinel alert because it did not come from the pipeline. The drill is repeated quarterly and each denied action is logged as evidence for the Security pillar of the [Azure Well-Architected Reviews](well-architected-reviews.md).

## Review questions a Bar Raiser will ask

- Which of these controls can a compromised Owner on this subscription bypass, and how do you know?
- What is the rollback for this Policy assignment, and has it been rehearsed?
- Who has standing privileged access on this scope today? Show me the PIM export.
- How will we learn that a legitimate workflow is being denied before customers do?
- Is this restriction in the right layer: Policy deny, Policy audit with exemption, RBAC, or a review?
- Which exemptions exist on this assignment and when does each expire?

## Related pages

- [Azure Account and Subscription Strategy](account-and-subscription-strategy.md)
- [Azure Detective Guardrails](detective-guardrails.md)
- [Azure Infrastructure as Code](infrastructure-as-code.md)
- [Azure Exceptions Process](exceptions-process.md)
- [Preventive Guardrails (SCPs and IAM) in the AWS section](../04-aws-cloud-enforcement/preventive-guardrails.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
