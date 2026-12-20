---
title: Build and Quality Gates
labels: delivery-workflow, build, quality-gates
order: 7
status: draft
owner: TBD
---

While a quarter's scope is being built, every change passes through gates. A gate is a check that must pass before work moves on. This page lists the gates, says which existing handbook page holds the detail for each, and names the evidence a team must keep. It does not repeat those pages. It ties them to the delivery flow.

> **Tenet:** A gate that a person can skip is a suggestion. Put the check in the pipeline and keep the evidence.

## In 60 seconds

- **Why it matters:** If scan output is not saved at build time, validation a quarter later has no proof. The team re-runs scans, finds new issues, and the launch slips.
- **What you do:**
    1. Open every change as a pull request with a reviewer who is not the author.
    2. Let the pipeline run tests and security scans before merge.
    3. Deploy only through the pipeline, never by hand.
    4. State in the pull request how a failure will be seen.
    5. Link all evidence from the work item and the release.
- **Start with:** [Validation and Launch Readiness](validation-and-launch-readiness.md) to see how this evidence gets used later.

## Why this matters

A team finishes its CY27 Q1 build. In CY27 Q2 validation, the testers ask for proof that security scans ran. The scans did run, but the output was never saved. The team re-runs them, finds two issues, and the launch slips a week. Saving the output at build time would have cost minutes.

Gates protect quality. Evidence protects the schedule.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every change reaches the main branch through a pull request with at least one reviewer who is not the author. | Branch protection rule; see [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md) |
| Must | Every pull request passes automated tests in the pipeline before merge. | Required status check on the pipeline |
| Must | Every build runs the security scans required by [Security Engineering](../01-engineering-practices/security-engineering.md), and a failing critical finding blocks merge. | Pipeline gate; scan report stored with the build |
| Must | Every change reaches production only through the deployment pipeline described in [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md). | Deployment permissions limited to the pipeline identity |
| Must | Every change that affects behaviour in production states how it will be observed: which metric, log or alarm shows if it fails. | Pull request template field; reviewer check |
| Must | The evidence for each gate is stored in one place that is linked from the work item and the release. | Evidence link field on the work item; launch checklist |
| Should | Tests are written at the same time as code, and each acceptance criterion maps to at least one test. | Test-to-criterion table in the pull request or the work item |

## The gates and where the detail lives

Every change walks through six gates, and each gate saves evidence that the work item and the release link to.

```gates
title: Gates in the build stage
caption: A sample run: each gate must pass before the change moves on, and a pending gate has not run yet.
gate: Code review | pass | A reviewer who is not the author approves; evidence is the approved pull request link.
gate: Testing | pass | Behaviour matches the acceptance criteria; evidence is the test report from the pipeline.
gate: CI/CD | pass | The build is repeatable and the deploy goes only through the pipeline; evidence is the pipeline run ID.
gate: Security | pass | No known critical flaws and no secrets in code; evidence is the scan report.
gate: Observability | pass | The change states how a failure would be seen; evidence is the dashboard and alarm links.
gate: Documentation | pending | The runbook and design are current; evidence is the document links.
outcome: The change moves on only when every gate has passed and its evidence is linked.
```

The table below says where the detail for each gate lives.

| Gate | What it checks | Standard page | Evidence to keep |
|------|----------------|---------------|-------------------|
| Code review | Correctness, clarity, size | [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md) | Approved pull request link |
| Testing | Behaviour matches acceptance criteria | [Testing Strategy](../01-engineering-practices/testing-strategy.md) | Test report and coverage output from the pipeline |
| CI/CD | Build is repeatable, deploy is staged, rollback works | [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md) | Pipeline run ID |
| Security | No known critical flaws, no secrets in code | [Security Engineering](../01-engineering-practices/security-engineering.md) | Scan report |
| Observability | Failure would be seen | [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) | Dashboard and alarm links |
| Documentation | Runbook and design are current | [Documentation Standards](../01-engineering-practices/documentation-standards.md) | Document links |

Numbers such as pull request size, coverage targets and bake times are set in those pages. This page does not set them again.

## Code review

Review is a conversation about the change. Keep pull requests small, so reviewers can read them. Link the work item. Explain the why in the description. See [Capabilities and Work Items](capabilities-and-work-items.md) for how to slice.

Reviewers check that the change meets its acceptance criteria, that tests exist, and that the evidence fields are filled in. They do not need to rerun everything. The pipeline does that.

## Testing

Tests are the proof that acceptance criteria are met. Map each criterion to one or more tests. Keep the test report. The validation stage a quarter later will ask for it.

A flaky test is a broken test. Fix it or remove it. See [Testing Strategy](../01-engineering-practices/testing-strategy.md).

## CI/CD

The pipeline builds, scans, packages and deploys. People do not deploy by hand. In this flow, builds in the build quarter go to test and pre-production environments. The path to production is opened by the launch decision in validation. See [Validation and Launch Readiness](validation-and-launch-readiness.md).

## Security

Security checks run in the pipeline. Handle secrets through the approved secret store, never in code. Review new dependencies. For work moving from Azure to AWS, apply the [AWS security and network baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md) to the target.

## Observability

Before a change is called done, answer one question: if this breaks in production, how will we know? The answer is a metric, a log line or an alarm. Link it. See [Observability and SLOs](../01-engineering-practices/observability-and-slos.md).

## Where AI fits

Kiro and Copilot may write code, tests and descriptions. The same gates apply to AI-written code as to human-written code. There are no shortcuts. Add checks the [Agent and Tool Guardrails](../07-ai-engineering/agent-and-tool-guardrails.md) page requires when an AI agent can change code or infrastructure.

## Evidence

Evidence is a link to proof. It is not a statement like "tests passed". It is the pipeline run, the report, the dashboard.

| Evidence type | Good example | Poor example |
|---------------|--------------|--------------|
| Review | Link to approved pull request | "Reviewed offline" |
| Tests | Report attached to pipeline run | "All green on my machine" |
| Security | Scan report for this build | "Scans ran last week" |
| Observability | Alarm configuration link | "We will add alarms later" |

Store evidence where the work item can link to it. The work item then links to the release. At validation, the team reads the links instead of asking people to remember.

## Worked example

An engineer finishes the extraction job. The pull request is small, references the work item, and lists the tests that map to each acceptance criterion. The pipeline runs tests and scans and saves both reports. The reviewer checks the observability field. It names an alarm on job failure. The alarm link is in the description. After merge, the work item evidence field holds four links. In validation, a tester follows them and finds everything in two minutes.

## Try it

1. Open your most recent merged pull request.
2. Find the five evidence links in the table above. Mark any that are missing.
3. Add the missing fields to your pull request template.

## Anti-patterns

> **Anti-pattern:** Merging with the gates turned off "just this once", with no record of why.

- Evidence that lives only in a chat thread.
- Approving your own pull request through a shared account.
- Treating AI-generated code as pre-reviewed.
- A pipeline with a bypass flag that anyone can use.
- Adding alarms after the first incident.

## Review questions

- Which gate can a person skip today?
- Where is the evidence for the last release, and how fast can you find it?
- Which acceptance criterion has no test?
- How will we know if this fails at 3 a.m.?
- Which gate failed most often last quarter, and why?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [Capabilities and Work Items](capabilities-and-work-items.md)
- [Validation and Launch Readiness](validation-and-launch-readiness.md)
- [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md)
- [Testing Strategy](../01-engineering-practices/testing-strategy.md)
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
