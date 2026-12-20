---
title: Azure Exceptions Process
labels: azure, exceptions, policy, governance
status: draft
owner: TBD
---

Every guardrail will sometimes be wrong for a legitimate case. The question is whether the deviation is visible, bounded and temporary, or invisible and permanent. This page defines how Azure exceptions work at Cubic: what a Policy exemption is, how it maps to the registry, how long it may last, who approves it and what happens when it expires. It applies the cloud-neutral rules in the [Cloud Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md) to Azure Policy, and those rules (durations, approval ladder, emergency exceptions) are owned there and not restated.

> **Tenet:** An exception is a loan, not a gift. It has a lender, an amount, a due date and interest, and the interest is the compensating control.

## In 60 seconds

- **Why it matters:** Informal exceptions pile up. One subscription-wide Policy exemption (a rule waiver) made during an incident can hide a hundred non-compliant resources for years. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Open a pull request in the exceptions repository with a registry record.
    2. Deploy and verify the compensating control first.
    3. Create the exemption in code with an expiry date and the exception ID.
    4. Scope it to one resource, then a resource group; never a management group.
    5. Let it expire, or file a new request.
- **Start with:** [Azure Preventive Guardrails](preventive-guardrails.md) - the rules an exemption relaxes.

## Why this matters

Without an exception path, teams either stop shipping or find a way around the control. Both are worse than a managed exception. With an informal path, exceptions accumulate: an exemption on a whole subscription, created during an incident, still there two years later, hiding a hundred non-compliant resources behind one green compliance tick. Azure makes this easy to do accidentally because a Policy exemption is a single resource that can be created by anyone with the right to write exemptions at that scope, and it silently removes the resource from compliance reporting for that assignment. The mechanism has to make the quiet path the loud one.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Any deviation from a Must in the Azure Cloud Enforcement section requires an approved exception in the registry before it reaches production. | Policy exemption creation is alerted; Sentinel rule matches exemption to registry ID; unmatched exemptions are reverted |
| Must | Exceptions use the durations, approval levels, required request fields and emergency procedure defined in [9 rules](../04-aws-cloud-enforcement/exceptions-process.md). Azure adds no separate numbers. | Registry schema shared across clouds; review sample each quarter |
| Must | Every Azure Policy exemption has an `expiresOn` date equal to the approved exception expiry, an `exemptionCategory` (`Waiver` or `Mitigated`) that matches the exception type, and a display name and description containing the exception ID. | Exemption definitions in IaC only; Resource Graph query for exemptions without expiry or without the ID, expected zero |
| Must | Exemptions are created through the exceptions repository by pull request, not in the portal. The pull request links the registry record and is approved by Platform Security and the approver tier defined in the AWS exceptions process. | Branch protection on the repo; RBAC allows exemption writes only for the pipeline identity (`Microsoft.Authorization/policyExemptions/write`); Activity Log alert on writes by others |
| Must | Exemptions are scoped to the narrowest scope that works: a single resource, then a resource group, then a subscription. Management group scope exemptions are not allowed; use a different assignment or a policy change instead. | Weekly Resource Graph report of exemptions by scope (management group scope expected zero); Activity Log alert on exemption writes at that scope |
| Must | Specific policy definitions inside an initiative are exempted by reference ID, not the whole initiative, unless the exception covers the initiative in full. | Review checklist; exemption definition field `policyDefinitionReferenceIds` required by repo schema |
| Must | Resources under an exemption carry the tag `exception-id`, and the registry lists them. Expiry and renewal follow the AWS owner page, with notices at 30 and 7 days. | Policy audit on `exception-id` vs exemptions; scheduled job notifications |
| Must | When an exemption expires, Azure Policy resumes evaluating the resource; findings reopen and the SLA restarts, and the pipeline fails if a deployment relies on the expired exemption. | Policy behavior on expiry; pipeline Policy preflight; findings report |
| Must | Compensating controls are deployed and verified before the exemption takes effect. For a `Mitigated` exemption the control is named in the request and linked in the exemption description. | Reviewer checklist with evidence links; Defender for Cloud recommendation for the control |
| Should | Three or more similar exemptions in two quarters trigger a review of the Policy or the paved road, with the outcome recorded in the standards process. | Quarterly roll-up; [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md) |

## How it works

### What a Policy exemption is

An exemption is a resource of type `Microsoft.Authorization/policyExemptions` created at a scope (management group, subscription, resource group or resource). It excludes that scope from a specific policy assignment, or from specific definitions inside an initiative, either in full or for the listed definition reference IDs. It has a category:

| Category | Meaning | Use for |
|----------|---------|---------|
| Waiver | The resource is non-compliant and the risk is accepted | Risk-accepted deviation with a remediation plan |
| Mitigated | The intent of the policy is met in another way | A compensating control is in place and verified |

An exemption can carry an expiry date. After it passes, the exemption stops applying and the resource is evaluated again. Verify current exemption behavior, including what happens to resources already deployed, against Azure Policy documentation.

An example to adapt, as Bicep:

```bicep
targetScope = 'resourceGroup'

param assignmentId string
param exceptionId string
param expiresOn string

resource exemption 'Microsoft.Authorization/policyExemptions@2022-07-01-preview' = {
  name: 'exc-${exceptionId}'
  properties: {
    displayName: '${exceptionId} public access for partner ingest'
    description: 'Exception ${exceptionId}. Compensating control: Front Door WAF with IP allow list.'
    policyAssignmentId: assignmentId
    policyDefinitionReferenceIds: [ 'deny-public-network-access-storage' ]
    exemptionCategory: 'Mitigated'
    expiresOn: expiresOn
  }
}
```

The API version above is an example. Use the current one.

### Request to expiry

The flow below takes an exception from the pull request to expiry, with the team, the reviewers and the pipeline each in their own lane.

```flow
title: Exception lifecycle, from request to expiry
caption: The control comes first, the exemption always has an expiry, and renewal is a new request with a new review. Click a stage for details.
lanes: Requesting team | Platform Security and approvers | Pipeline and Azure Policy
stage: Request
  lane: Requesting team
  icon: inbox
  purpose: Open a pull request in the exceptions repository with the standard ID, scope, justification, risk assessment, compensating control, remediation plan and requested expiry.
  owner: Requesting team
  artifact: Pull request and registry record
stage: Review
  lane: Platform Security and approvers
  icon: review
  purpose: Platform Security checks scope and controls, and the approver tier defined on the AWS owner page signs off.
  owner: Platform Security
  gate: High-risk exceptions to Security Musts go to the same risk forum as AWS
stage: Deploy the control first
  lane: Requesting team
  icon: shield
  purpose: The compensating control is deployed before the exemption is merged, and the reviewer checks it by evidence, not by promise.
  owner: Requesting team
  artifact: Verified compensating control
stage: Create the exemption
  lane: Pipeline and Azure Policy
  icon: code
  purpose: The pipeline creates the exemption resource with an expiry, tags the affected resources with the exception ID and updates the registry.
  owner: Exceptions pipeline
  artifact: Policy exemption in infrastructure as code
stage: Monitor
  lane: Pipeline and Azure Policy
  icon: chart
  purpose: The compliance view shows the resource as exempt, and the findings dashboard counts exemptions by category, owner and age.
  owner: Platform team
stage: Expire
  lane: Pipeline and Azure Policy
  icon: flag
  purpose: Notices go out at 30 and 7 days; on expiry Azure Policy resumes evaluation.
  owner: Platform team
  gate: The team has remediated, or files a new request
```

Expiry is not the end of the process: the team either fixes the finding or starts again at the request.

### Exemption versus other tools

Not every deviation needs an exemption. Choose the lightest tool that fits.

| Situation | Tool |
|-----------|------|
| A rule is wrong for everyone in a scope | Change the Policy (see [Azure Preventive Guardrails](preventive-guardrails.md)); this is a standards change |
| A rule is wrong for one workload for a limited time | Policy exemption, `Waiver` or `Mitigated`, with expiry |
| A workload type legitimately needs a different baseline | A separate management group with its own assignments, set by ADR |
| A finding is a false positive | Defender for Cloud recommendation exemption or suppression with a reason, recorded in the registry as a finding exception |
| A deviation during an incident | Emergency procedure on the AWS owner page, then regularize |

Defender for Cloud recommendations can be exempted separately from Policy. Treat those exemptions the same way: registry ID, expiry and category. Do not let a recommendation exemption become a back door around a Policy deny.

### Guardrails around the exemption mechanism itself

- Restrict who can write exemptions. The right is `Microsoft.Authorization/policyExemptions/write`; give it to the exceptions pipeline identity and the platform team only. See the exemption rule in the table above.
- Alert on every exemption creation, change and deletion in the Activity Log and match it against the registry in Sentinel. An exemption with no registry record is reverted by the pipeline and raises an incident.
- Report weekly: exemptions by assignment, scope, category, owner, age and days to expiry, plus exemptions with no expiry (expected zero).
- Do not exempt the deny assignments that protect the security tooling or the exemption mechanism. Those require a Policy change, reviewed by Platform Security.

### Handling long-lived needs

If the same exemption is renewed twice, it is not an exception; it is a requirement the standard does not meet. Either change the standard (a standards change through the process on [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)), or fix the workload. The registry flags exemptions on their second renewal automatically.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Resource-scope exemption | Default | Wide changes needed | Many small exemptions to track |
| Resource group exemption | A deployment unit with several resources | Resources owned by different teams | Wider blast radius |
| Subscription exemption | Never as a first choice | Any production | Hides future resources too |
| `Waiver` | Accepting risk during a remediation | Having a verified control | Weakens the baseline |
| `Mitigated` | Verified alternative control | Control not yet deployed | Requires evidence and maintenance |
| Changing the Policy | The rule is wrong in general | One-off case | Needs the full change procedure |

## Anti-patterns

> **Anti-pattern:** Creating a subscription-scope exemption in the portal during an incident, with no expiry and no ticket, and then forgetting it. Every future resource in that subscription is now also exempt.

- Exemptions with no `expiresOn`.
- Exempting a whole initiative to skip one definition.
- Renewing an exemption by editing the date rather than by a new review.
- Exemptions created by team administrators with Owner rights.
- Using `Mitigated` for a control that does not exist yet.
- Letting the registry drift from the live exemption list.

## Worked example

A partner must push files to a storage account over the internet for six weeks while the partner's network moves behind a private link. The tech lead files a request: Policy `deny-public-network-access-storage` exempted for one storage account, category `Mitigated`, compensating controls of an IP allow list, private endpoint ready for cutover, and Defender for Storage enabled. The control is deployed and verified first. Platform Security and the director approve, with the expiry at six weeks. The pipeline creates the exemption, tags the account `exception-id`, and the registry shows it. At 30 days and 7 days the team is reminded. They cut over at week five, delete the exemption and the allow list, and close the record. If they had not, the account would have shown as non-compliant on the expiry date and the finding SLA would have restarted.

## Review questions a Bar Raiser will ask

- Which exemptions exist on this workload, what is each one's scope and expiry?
- What compensating control backs a `Mitigated` exemption, and who verified it?
- Has this exemption been renewed before? Why is it still an exception?
- How would we find out if someone created an exemption outside the process?
- Is the exception telling us the standard is wrong?
- What breaks, for the team and for customers, on the day the exemption expires?

## Related pages

- [Azure Cloud Enforcement](_index.md)
- [Azure Preventive Guardrails](preventive-guardrails.md)
- [Azure Detective Guardrails](detective-guardrails.md)
- [Cloud Exceptions Process (AWS)](../04-aws-cloud-enforcement/exceptions-process.md)
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
