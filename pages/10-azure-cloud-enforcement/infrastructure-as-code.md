---
title: Azure Infrastructure as Code
labels: azure, iac, bicep, terraform, pipelines
status: draft
owner: TBD
---

Production Azure is changed by pipelines that read a Git repository, never by a person in the portal. This page sets the standards for Bicep and Terraform, deployment stacks, what-if review, Terraform state, pipeline authentication with OIDC federated credentials, and drift detection. It mirrors [Infrastructure as Code Standards](../04-aws-cloud-enforcement/infrastructure-as-code.md) in the AWS section and keeps the same promise: if it is not in code, it does not exist.

> **Tenet:** The pipeline is the only path to production. A change that cannot be reviewed as a diff, previewed, and rolled back is a change we do not make.

## In 60 seconds

- **Why it matters:** Portal changes leave a subscription nobody can rebuild. The audit trail says only that someone with Contributor did something. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Define production resources in Bicep or Terraform and deploy only by pipeline.
    2. Show a what-if or plan preview in every pull request.
    3. Sign pipelines in with OIDC (short-lived tokens), never client secrets.
    4. Pin module and provider versions; update them by reviewed pull request.
    5. Run drift checks daily and fix drift in code.
- **Start with:** [Azure Security and Network Baselines](security-and-network-baselines.md) - the settings your templates must set.

## Why this matters

Portal changes are fast, invisible and unrepeatable. The first one saves ten minutes. The fiftieth leaves a subscription nobody can rebuild, a disaster recovery plan that depends on a person's memory, and an audit trail that says only "someone with Contributor did something". Code gives you review, history, previews, repeatable environments and a rollback path. The pipeline adds a second benefit that matters for security: only one identity holds write access to production, and that identity has no secrets to steal.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | All production Azure resources are defined in Bicep or Terraform and deployed by a pipeline. Portal and CLI writes to production are limited to break-glass and recorded as such. | Activity Log query for write operations by user principals on Prod subscriptions (expected zero outside break-glass); Sentinel alert |
| Must | Teams use Bicep (with Azure Verified Modules where available) or Terraform with the `azurerm` or `azapi` providers. Any other tool needs an ADR. | Repo template and CI lint; architecture committee ADR log |
| Must | Every change to a production environment shows a preview (Bicep what-if or Terraform plan) in the pull request, and a human approves the exact change that is applied. | Pipeline stores the plan or what-if output as an artifact; the apply stage consumes that artifact; branch protection requires approval |
| Must | Pipelines authenticate to Azure with OIDC federated credentials on a Microsoft Entra workload identity (user-assigned managed identity or app registration). No client secrets, no stored certificates. | Entra credential report; CI check that rejects secrets in pipeline variables; secret scanning on repos |
| Must | Federated credentials are scoped to a repository, environment and branch or tag (the OIDC subject claim), and the identity holds the least privilege role at the narrowest scope. | Federated credential definitions in code; quarterly review of role assignments for pipeline identities |
| Must | Terraform remote state lives in an Azure Storage account with Entra ID authentication, shared key access disabled, versioning and soft delete on, private endpoint access, and one state file per deployable unit. | Policy assignment on the state storage account; plan job fails on local backend |
| Must | Production resources that platform owns are deployed as deployment stacks (Bicep) or have an equivalent managed lifecycle in Terraform, with deny settings against out-of-band deletion or write where the resource is critical. | Stack definitions in the repo; Resource Graph query for resources under stacks; test that a manual change is denied |
| Must | Policy-as-code and static checks run before merge: Bicep linter, `terraform validate`, a security scanner (such as Checkov or Trivy config scanning), and a check that required tags and approved Regions are present. | Required status checks in branch protection |
| Must | Drift is detected at least daily for production: scheduled what-if or plan runs raise a ticket on difference, and untracked changes are reconciled in code, not hidden. | Scheduled pipeline; drift report; alert if the job has not run in 36 hours |
| Must | Modules and providers are pinned to versions and updated through reviewed pull requests; no floating references. | Dependency scan; CI check on lock file (`.terraform.lock.hcl`) and module version pins in Bicep registries |
| Should | Environments (dev, test, prod) use the same templates with different parameter files, not separate copies. | Repo structure check; code review |
| Must | Secrets are never parameters or outputs in code. Key Vault references or runtime identity-based access are used. | Secret scanner; Bicep linter rule on secure parameters; Terraform sensitive output check |
| Must | Production deployments use the progressive deployment safety practices in [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md): staged environments, bake time, automatic rollback where the platform supports it. | Pipeline template; deployment audit |
| Should | Every repo includes a documented rollback or roll-forward procedure for infrastructure changes, tested in non-production. | Runbook link in repo template; ORR check |
| Should | Shared modules have an owner, a changelog, semantic versions and tests against a throwaway subscription. | Module repo CI; module registry metadata |

## How it works

### Choosing Bicep or Terraform

| Question | Bicep | Terraform |
|----------|-------|-----------|
| Azure-only workload | Natural fit; new Azure features appear quickly | Works, with some lag on brand-new features; `azapi` can fill gaps |
| Multi-cloud or Azure plus AWS or SaaS | Azure only | One language and workflow across providers |
| State | None; Azure Resource Manager holds deployment state | You manage a state file |
| Preview | `what-if` | `plan` |
| Lifecycle management | Deployment stacks manage and can delete resources removed from the template | Plan and apply delete resources removed from config |
| Team skills | ARM or Azure-focused engineers | Existing Terraform users, including those from the AWS side |

Rule of thumb: Azure-only platform and workload teams use Bicep; teams that already run Terraform for AWS or SaaS keep Terraform and do not add a second tool for Azure. Do not mix both in one deployable unit. Choosing a tool is a two-way door at the start of a workload and a one-way door a year in.

### Repository layout

```text
infra/
  modules/            # shared modules, versioned
  stacks/
    network/          # one deployable unit per directory
    data/
    app/
  params/
    dev.bicepparam
    prod.bicepparam
  pipelines/
```

One deployable unit per directory keeps blast radius, plan time and state files small. A unit that takes more than a few minutes to preview is a unit that is too big.

### Pipelines with OIDC federated credentials

Pipelines request a short-lived token from the CI platform (for example GitHub Actions or Azure DevOps) and exchange it for an Entra ID access token through a federated credential. No secret is stored, so there is nothing to leak or rotate.

1. Create a user-assigned managed identity or app registration per environment per repository, in the vending pipeline.
2. Add a federated credential whose issuer and subject match the CI platform. Scope the subject to the repository and the protected environment (and branch or tag where supported), not a wildcard.
3. Assign the narrowest role at the narrowest scope: for example Contributor on one resource group, plus a role-assignment condition for any role assignments the pipeline must make.
4. Use separate identities for plan (Reader plus state access) and apply (write) so a pull request from a fork or an unreviewed branch can preview but never change anything.
5. Require an environment with approvals for the apply job.

Example fragment, to adapt, showing a GitHub Actions job using the Azure login action with OIDC. Check the current action version and inputs against its documentation.

```yaml
permissions:
  id-token: write
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: prod
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      # preview, then apply the approved artifact
```

The client ID, tenant ID and subscription ID are identifiers, not secrets. The absence of a secret is the point.

### Bicep: what-if and deployment stacks

`what-if` evaluates a template against the target scope and reports the resources that would be created, modified or deleted, without making changes. Treat it as a review aid, not a guarantee: results can contain noise and some resource types are not fully supported, so reviewers still read the template diff. The same applies to Terraform plan: it is accurate about what it knows.

Deployment stacks manage a set of resources as a unit. Removing a resource from the template can delete or detach it, depending on the unmanage setting, and deny settings can block out-of-band changes by principals other than the pipeline. Verify the available deny modes, exclusions and supported scopes against current Azure documentation, because the feature has evolved.

A small example of a Bicep module call, to adapt:

```bicep
targetScope = 'resourceGroup'

param location string = resourceGroup().location
param tags object

module storage 'br/public:avm/res/storage/storage-account:<pinned-version>' = {
  name: 'storage'
  params: {
    name: 'stpartnerintprod'
    location: location
    tags: tags
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
    minimumTlsVersion: 'TLS1_2'
    publicNetworkAccess: 'Disabled'
  }
}
```

Check the module's current parameter names when you pin a version. Where Policy already enforces a setting (see [Azure Preventive Guardrails](preventive-guardrails.md)), the template should still set it explicitly, so a Policy denial is a surprise only when someone makes a mistake.

### Terraform: state and structure

Terraform state contains resource attributes and can contain secrets. Treat it as sensitive data.

- Use the `azurerm` backend with a dedicated storage account in the Management subscription or a dedicated state subscription, a container per environment, and Entra ID authentication in place of access keys. Disable shared key access on the account. Blob leases provide state locking.
- Enable blob versioning and soft delete so a corrupted state can be restored. Restrict who can read state; the plan identity needs read access, humans normally need none.
- Keep the state account behind a private endpoint, with pipelines reaching it through a private runner or an approved network rule. Choose one and record it.
- Pin the provider and module versions, commit the lock file, and use `default_tags` equivalents or a shared locals map for required tags.
- Never use workspaces to represent production versus non-production in the same state account without separate access controls. Separate subscriptions and separate state containers are clearer and safer.

```hcl
terraform {
  required_version = ">= 1.6"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "sttfstatecubic"
    container_name       = "prod"
    key                  = "network.tfstate"
    use_oidc             = true
    use_azuread_auth     = true
  }
}

provider "azurerm" {
  features {}
  storage_use_azuread = true
}
```

This is an example to adapt. Provider and backend arguments change between versions; check the current `azurerm` documentation before copying it.

### Drift

Drift is the gap between what code says and what Azure holds. It comes from portal changes, from other automation (for example Policy `Modify` effects adding tags), and from the platform itself. A daily scheduled preview job runs against production, filters known noise (a list in code, reviewed monthly), and opens a ticket when a real difference appears. Fix drift by one of two routes only: revert the resource to match the code, or update the code to match a legitimate change. "Ignore" is not a route.

Policy-added tags are the classic false drift. Either ignore those tag keys in Terraform with `ignore_changes`, or set the tag in code too. Decide once, in the module.

### Pipeline gates

| Gate | Tool | Blocks |
|------|------|--------|
| Lint and validate | Bicep linter, `terraform validate` | Syntax and best-practice violations |
| Security scan | Checkov or Trivy config scanning, or equivalent | Public access, missing encryption, open NSG rules |
| Policy preflight | Policy compliance test, or `DoNotEnforce` assignments evaluated against the plan | Deny-class violations before deploy |
| Preview | what-if or plan | Unexpected deletes and replacements |
| Approval | Environment approval | Unreviewed production change |
| Post-deploy check | Smoke test, alarms | Promotion to the next wave |

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Bicep with deployment stacks | Azure-only, lifecycle control matters | Multi-cloud estate | Azure-only skills |
| Terraform with remote state | Multi-cloud or existing Terraform skills | Teams with no Terraform experience and Azure-only scope | State management and locking |
| Federated credential per environment | Default | Never skip | More identities to manage; automated by vending |
| Shared module library | Many teams repeat the same pattern | Few teams | Ownership and versioning burden |
| Deployment stack deny settings | Critical platform resources | Fast-moving dev resources | Debugging friction on blocked changes |

## Anti-patterns

> **Anti-pattern:** A service principal with a client secret in a pipeline variable and Owner on the subscription. When that secret leaks, so does the subscription.

- "Click-ops then export template": the exported template is a snapshot of an accident, not a design.
- A single giant template or state file for the whole subscription.
- Apply runs with a different plan than the one reviewed (re-planning at apply time).
- Terraform state in a storage account with public network access and shared keys.
- Suppressing every scanner finding with a blanket ignore file.
- Running `terraform apply` or a deployment from a laptop to "fix prod quickly".

## Worked example

A team's apply job tries to change a network security group rule on a platform-managed VNet. The change was made in the portal during an incident and now conflicts with the stack. The daily drift job had already reported it; the ticket was waiting on the owning team. The fix is a pull request that adds the rule to the template, with the incident link in the description, and a what-if preview that shows a single modified rule. The reviewer approves the exact artifact. The stack's deny settings stop the next portal edit.

## Review questions a Bar Raiser will ask

- Show me the last production change: where is the preview, who approved it, and was the applied change the same one?
- What secrets does your pipeline hold? What identity does it use and at what scope?
- What happens if someone changes a resource in the portal? When would we know?
- Where is the Terraform state, who can read it, and how do we restore it?
- How big is the blast radius of one deployable unit, and how long does a preview take?
- What is the rollback for this change, and when did you last exercise it?

## Related pages

- [Azure Preventive Guardrails](preventive-guardrails.md)
- [Azure Security and Network Baselines](security-and-network-baselines.md)
- [Azure Tagging and Cost Governance](tagging-and-cost-governance.md)
- [Infrastructure as Code Standards (AWS)](../04-aws-cloud-enforcement/infrastructure-as-code.md)
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
