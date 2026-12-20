---
title: Infrastructure as Code Standards
labels: aws, iac, cdk, terraform, policy-as-code
status: draft
owner: TBD
---

Infrastructure as Code (IaC) is where preventive guardrails become part of the developer's feedback loop. If every production change flows through reviewed code and a pipeline, then the pipeline is the place to run policy checks, record who changed what, and detect drift. This page sets the IaC tooling standards (AWS CDK and Terraform), module and state handling, drift detection, policy-as-code gates, and the rule that production is not changed from the console.

> **Tenet:** Production changes are made by pipelines, not people. A human with console write access to production is an incident waiting for a postmortem.

## In 60 seconds

- **Why it matters:** A console fix to a database table was undone by the next deploy, and the incident came back at peak. Console edits skip review and cause drift.
- **What you do:**
    1. Define all infrastructure in code, AWS CDK or Terraform, stored in Git.
    2. Keep human roles read-only in production; only the pipeline writes.
    3. Pass the policy-as-code check before merge and again before deploy.
    4. Apply the saved plan that was reviewed; never re-plan at apply time.
    5. Run drift detection daily in production and fix drift fast.
- **Where it fits:** This applies at build and deploy; it covers new AWS work now, and every migrated workload deploys from code with no console changes in production (see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)).
- **Start with:** [Tagging and Cost Governance](tagging-and-cost-governance.md): tags are applied in the same code.

## Why this matters

An engineer fixes a latency incident by raising a DynamoDB table's capacity in the console. It works. Three weeks later a routine deploy reverts the change because the template still says the old value, and the incident repeats at peak. Console edits are invisible to review, absent from Git history, impossible to roll back as a unit, and they create drift that makes the next deploy dangerous. The cost of the discipline is a slightly slower emergency fix; the cost of its absence is every production change becoming an unreviewed one-way door.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | All AWS infrastructure is defined in CDK (TypeScript or Python) or Terraform, stored in Git, and deployed by a pipeline. | Config rule on `aws:cloudformation:stack-id` tag coverage for CDK and CloudFormation, and on the `managed-by=terraform` tag for Terraform; weekly report of resources lacking an IaC tag (target above 98 percent managed) |
| Must | No console or CLI write changes in Prod accounts. Human roles in Prod are read-only; the pipeline role writes. | Identity Center permission sets (ReadOnly only in Prod); CloudTrail query for write events by SSO roles in Prod OU (expected zero, alerted) |
| Must | Every change passes a policy-as-code gate in CI (cdk-nag, Checkov, tfsec/Trivy, or OPA/Conftest) before merge and again before deploy. | Required status check named `iac-policy` on the repo; branch protection |
| Must | Terraform state is remote (S3 with versioning, KMS and native locking or DynamoDB lock table), one state per environment per stack, in the workload's own account. | Checkov rule on backend config; bucket Config rules `s3-bucket-versioning-enabled` |
| Must | CloudFormation and Terraform stacks have drift detection run at least daily in Prod, with alerts on drift. | Scheduled drift-detection job; drift count metric on the platform dashboard |
| Must | Deploys proceed non-prod to prod through the same artifact and template; production deploys require an approved pull request and a passing plan or change set review. | Pipeline definition; deploy role trust policy pinned to the pipeline |
| Should | Shared patterns are consumed from versioned internal modules or constructs (semantic versioning, changelog, tests) rather than copy-paste. | Module registry usage report; Checkov custom check forbidding unpinned module sources |
| Must | Providers, modules and CDK library versions are pinned; dependency updates arrive through automated PRs. | Lock file in CI; Dependabot or Renovate enabled |
| Must | Secrets never appear in code, state or plan output; reference Secrets Manager or SSM Parameter Store SecureString. | Secret scanning in CI (gitleaks); Checkov `CKV_SECRET_*`; state bucket access limited to pipeline role |
| Must | Stateful resources (databases, KMS keys, buckets with data) have deletion protection and `RETAIN` removal or `prevent_destroy`. | cdk-nag and Checkov rules; Config `rds-instance-deletion-protection-enabled`, `dynamodb-table-deletion-protection-enabled` |
| Should | Emergency "break-glass" console changes are followed by an IaC reconciliation PR within 2 business days. | Break-glass role alarm opens a tracking ticket with 2-day due date |

## How it works

### Choosing CDK or Terraform

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| AWS CDK | Application team owns AWS-only infra, wants real language, higher-level L2/L3 constructs, cdk-nag | Multi-cloud or non-AWS providers dominate | Synthesizes to CloudFormation; stack limits and slower rollbacks |
| Terraform (or OpenTofu) | Platform and networking, multi-provider, existing module estate | Teams with no remote state discipline | State management overhead; plan-time checks are strong |
| Raw CloudFormation | Control Tower customizations, tiny bootstrap stacks | Anything complex | Verbose; no abstractions |
| Console or CLI | Exploration in Sandbox only | Any non-sandbox account | Unreviewed change, drift |

Pick one primary tool per workload and stay with it. Mixing both in one stack's resources creates ownership ambiguity. Choose with the team's skills and existing modules; both are acceptable. Migrating between them is a migration project, see the [Migration Playbook](../06-architecture-governance/migration-playbook.md).

### Module and construct standards

- Interfaces: inputs validated (types, enums, regex), outputs documented, sensible secure defaults. A bucket module defaults to encryption on, Block Public Access on, TLS-only policy, versioning on.
- Versioning: semantic versions; breaking change requires a major version and a migration note. Consumers pin exact versions (`~>` ranges only for patch).
- Testing: unit tests (CDK assertions, `terraform validate`, `terraform test`), one integration test deployed to a sandbox account in CI for each module release.
- Ownership: each module has a named owner team, a CODEOWNERS entry and a support channel (TBD). Unowned modules are deprecated after 90 days.
- No `count`/`for_each` over unknown values that make plans non-deterministic; no `null_resource` or `local-exec` for infrastructure behavior without review.

### State handling (Terraform)

```hcl
terraform {
  required_version = ">= 1.10"   # use_lockfile (native S3 locking) needs Terraform 1.10 or later
  backend "s3" {
    bucket         = "TBD-tfstate-<account-id>-<region>"
    key            = "payments-ledger/prod/network/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    kms_key_id     = "alias/tfstate"
    use_lockfile   = true   # native S3 locking; or dynamodb_table = "tfstate-lock"
  }
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.80" }
  }
}
```

- One state per environment per stack (network, data, app) to bound blast radius and plan time; no state over roughly 500 resources.
- State bucket: versioning on, KMS, Block Public Access, access only for the pipeline role and a small break-glass group; bucket policy denies non-TLS.
- Never edit state by hand outside a reviewed `terraform state` runbook; imports and moves are done in code (`import` and `moved` blocks).

### CDK specifics

- Use `cdk synth` output as the deploy artifact and promote the same cloud assembly through environments; do not re-synthesize per environment.
- Bootstrap each account with the standard bootstrap template customized to attach the permission boundary and use the org's KMS and qualifier.
- Enable `@aws-cdk/core:validationReportJson` and run cdk-nag as an Aspect at the app level:

```typescript
import { App, Aspects } from 'aws-cdk-lib';
import { AwsSolutionsChecks, NagSuppressions } from 'cdk-nag';

const app = new App();
const stack = new PaymentsStack(app, 'payments-ledger-prod', { env: { account: 'TBD', region: 'us-east-1' }});
Aspects.of(app).add(new AwsSolutionsChecks({ verbose: true }));

// Suppression requires a reason that references an exception ID
NagSuppressions.addResourceSuppressions(stack.legacyBucket, [
  { id: 'AwsSolutions-S1', reason: 'EXC-2026-014: access logs sent to central bucket via replication; expires 2027-03-31' },
]);
```

### Policy-as-code in CI

| Tool | Scope | Where it runs | Fails the build on |
|------|-------|---------------|--------------------|
| cdk-nag (AwsSolutions, NIST, HIPAA packs) | CDK constructs | `cdk synth` | Any error-level rule without suppression |
| Checkov | Terraform, CloudFormation, Kubernetes, Dockerfiles | PR and pre-deploy | High and Critical failures; custom checks for Cubic tags |
| OPA / Conftest | Terraform plan JSON, Kubernetes manifests, org-specific rules | PR and pre-deploy | Any `deny` rule |
| Gitleaks | Secrets in code | Pre-commit and PR | Any detection |
| Trivy / Inspector | Container and package vulnerabilities | Build | Critical vulnerabilities with a fix available |
| IAM Access Analyzer `validate-policy` | IAM policies in templates | PR | Security warnings and errors |

Example OPA rule (Conftest against `terraform show -json` output) rejecting a security group open to the world on admin ports and any untagged resource:

```rego
package terraform.aws

import rego.v1

deny contains msg if {
  some rc in input.resource_changes
  rc.type == "aws_security_group_rule"
  rc.change.after.type == "ingress"
  "0.0.0.0/0" in rc.change.after.cidr_blocks
  rc.change.after.from_port in {22, 3389}
  msg := sprintf("%s: world-open admin port", [rc.address])
}

required_tags := {"owner", "service", "environment", "cost-center", "data-classification"}

deny contains msg if {
  some rc in input.resource_changes
  rc.change.after.tags_all
  missing := required_tags - {k | rc.change.after.tags_all[k]}
  count(missing) > 0
  msg := sprintf("%s: missing tags %v", [rc.address, missing])
}
```

### Example pipeline gate

```yaml
# .github/workflows/iac.yml (pattern; use the equivalent in the standard CI system)
name: iac
on: { pull_request: {}, push: { branches: [main] } }
permissions: { id-token: write, contents: read, pull-requests: write }
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::TBD-ACCOUNT-ID:role/iac-plan-readonly
          aws-region: us-east-1
      - run: terraform init -backend-config=env/${ENV}.hcl && terraform validate
      - run: terraform plan -out=tfplan && terraform show -json tfplan > plan.json
      - uses: actions/upload-artifact@v4     # hand the reviewed plan to the deploy job
        with: { name: tfplan, path: tfplan }
      - name: iac-policy (required check)
        run: |
          checkov -f plan.json --framework terraform_plan --hard-fail-on HIGH,CRITICAL
          conftest test plan.json -p policy/
          gitleaks detect --no-banner
  deploy-prod:
    needs: validate
    if: github.ref == 'refs/heads/main'
    environment: production          # requires approval; deploy role trust pinned to this environment
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4            # same commit as the plan job
      - uses: actions/download-artifact@v4   # the saved plan produced by the validate job
        with: { name: tfplan }
      - uses: aws-actions/configure-aws-credentials@v4
        with: { role-to-assume: "arn:aws:iam::TBD-ACCOUNT-ID:role/iac-deploy-prod", aws-region: us-east-1 }
      - run: terraform init -backend-config=env/${ENV}.hcl
      - run: terraform apply -auto-approve tfplan   # the reviewed, saved plan; never re-plan at apply
```

The deploy job downloads the saved plan file as a pipeline artifact from the validate job (the two jobs run on different runners, so the file must be passed explicitly) and applies it. A plan generated at apply time can differ from the one reviewed; if state changed since the plan, Terraform refuses the stale plan and the pipeline must plan again. Treat the plan artifact as sensitive: it can contain secret values, so restrict who can read it.

### Drift detection

- CloudFormation and CDK: scheduled `DetectStackDrift` per stack daily in Prod, weekly elsewhere; results to an EventBridge rule and a metric.
- Terraform: scheduled `terraform plan -detailed-exitcode` (exit code 2 means drift) daily in Prod; post a summary to the owning channel.
- Drift response: Prod drift older than 2 business days is a Medium finding against the owner. Resolve by reverting the manual change or codifying it, never by ignoring.
- Console-change detection: a CloudTrail EventBridge rule on write API calls by human SSO principals in Prod OU pages the owner and the platform team.

## Trade-offs and decisions

| Decision | Option A | Option B | Guidance |
|----------|----------|----------|----------|
| Policy gate strictness | Hard-fail on High/Critical | Warn only | Hard-fail for security; warn for style rules for the first 30 days after a rule is introduced |
| Mono-repo vs repo per stack | One repo, many stacks | Repo per stack | Mono-repo for platform; per workload for app teams; avoid splitting a stack's network and compute across repos |
| Auto-apply on merge | Yes in non-prod | Manual approval | Approval for Prod, auto for dev and stage |
| Module sharing | Internal registry | Git tag sources | Registry once more than a handful of consumers |
| Emergency fix | Console then reconcile | PR with expedited review | Prefer expedited PR; console only via break-glass |

## Anti-patterns

> **Anti-pattern:** "We will codify it later." Un-codified production infrastructure is technical debt that compounds at the next incident.

- Suppressing cdk-nag or Checkov rules wholesale at the app level instead of per resource with a reason and expiry.
- One giant Terraform state for an entire account; a single `plan` takes 20 minutes and a typo has account-wide blast radius.
- Pipeline role with `AdministratorAccess` in every account. Scope deploy roles to the services the stack uses and put them under the permission boundary.
- `terraform apply` from laptops with local credentials.
- Copying a module into the repo and editing it; the fork stops receiving security fixes.

## Worked example

A team adds a public ALB to expose an internal API. The Checkov check `CKV_AWS_2` (HTTPS listener) passes, but the OPA rule fails: the target security group allows 0.0.0.0/0 on port 22, which the engineer added while debugging. The `iac-policy` check blocks merge in 3 minutes. After the fix, the plan is saved, a reviewer approves the `production` environment, and the saved plan applies. Next morning's drift job reports clean. Had the engineer added the rule in the console instead, no pipeline check would have seen it; Config `restricted-ssh` would have flagged it within minutes, auto-remediation removing it, and a note to the owner.

## Review questions a Bar Raiser will ask

- What fraction of this workload's resources are managed by IaC, and what is the rest?
- If I delete this stack by accident, what is retained and how do you restore?
- Show me the last policy-gate failure. What did it catch?
- How does an engineer make an emergency change at 3 a.m., and how is it reconciled?
- Who owns the shared module you depend on, and what is its upgrade path?

## Related pages

- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)
- [Preventive Guardrails (SCPs and IAM)](preventive-guardrails.md)
- [Detective Guardrails and Findings SLAs](detective-guardrails.md)
- [Tagging and Cost Governance](tagging-and-cost-governance.md)
- [Cloud Exceptions Process](exceptions-process.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
