---
title: AI Adoption Policy
labels: ai, policy, security
status: draft
owner: TBD
---

This page sets the working agreements for using AI assistants and agents in day-to-day engineering: review depth for AI-assisted code, attribution in pull requests, test requirements, license and IP, and the handling of secrets and data. It also defines the repo instruction files (`CLAUDE.md` or `AGENTS.md`) that give assistants the context a new engineer would need. Where legal or contractual rules apply, Legal and Security own them; items marked TBD are for those owners to fill in.

> **Tenet:** The person who merges AI-assisted code owns it exactly as if they had typed it, and no data goes into a tool that we have not approved for that data class.

## In 60 seconds

- **Why it matters:** One pasted stack trace can put a customer ID and a connection string in a third party's logs. Security then spends days finding what else leaked.
- **What you do:**
    1. Use only tools on the approved AI tool list.
    2. Keep secrets and customer personal data out of prompts.
    3. Label AI-assisted pull requests and write what you verified.
    4. Review AI code like any code; risky areas get a second reviewer.
    5. Keep a short `AGENTS.md` or `CLAUDE.md` instruction file in each repo.
- **Try it:** Ask Kiro to draft an instruction file for one repo. Cut it to build commands, three conventions and three "do not" rules.
- **Start with:** [AI Code Security and Data Rules](ai-code-security-and-data-rules.md), to see what may go to which tool.

## Why this matters

An engineer pastes a stack trace containing a customer identifier and a connection string into a public chat assistant to find a bug faster. The fix is correct. The string is now in a third party's logs, a credential rotation is required, and Security spends two days establishing what else was exposed. Separately, a reviewer approves a generated function that reproduces a well-known open-source snippet under a license incompatible with the product. Both failures are preventable with five plain rules applied consistently.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Only tools on the approved AI tool list are used with company code or data; the list records permitted data classes per tool | Tool list (owner TBD); network egress policy; access reviews |
| Must | No secrets, credentials, private keys, customer PII or regulated data are placed in prompts, repo instruction files or tool configuration unless the tool is approved for that class | Secret scanning on commits; DLP controls; training |
| Must | AI-assisted PRs carry an attribution label and a short "what I verified" statement | PR template; CI check that the field is present |
| Must | AI-assisted code receives the same review as any code; changes to auth, crypto, payments, data deletion or IAM receive a second reviewer | CODEOWNERS; branch protection |
| Must | AI-assisted code meets the standard test bar: tests for new behavior, at least one human-verified test per requirement | CI coverage on changed lines; reviewer checklist |
| Must | Generated code passes license and dependency scanning; code similar to public code with a restrictive license is rejected | SCA and code-similarity scan where available; Legal guidance TBD |
| Should | Each active repo has an instruction file (`AGENTS.md` or `CLAUDE.md`) reviewed like code | Repo audit; Team Scorecard |
| Must | Model outputs used in production decisions are not trained on or retained by the vendor beyond what the approved agreement allows | Vendor review; contract terms (owner TBD) |
| Should | Teams do not use AI to bypass a control (disabling a linter, suppressing a finding, widening an IAM policy) without the owner's approval | Review; audit of suppressions |

## How it works

### Review depth

Review effort scales with risk, not with who or what produced the change.

| Change type | Reviewers | What the reviewer must do |
|-------------|-----------|---------------------------|
| Docs, comments, tests for existing behavior | 1 | Read; confirm accuracy |
| Application logic, small to medium diff | 1 | Read every line; run or inspect tests; challenge error handling and edge cases |
| Auth, crypto, payments, data deletion, IAM, infrastructure | 2, one from the owning team | Read every line; threat-check; confirm rollback |
| Large generated diff (more than about 400 changed lines) | Ask author to split | Reject as a single review; split by concern |
| Agent-authored PR | 1 or 2 as above | Verify the agent's stated scope matches the diff; check no unrelated files changed |

Reviewers look for patterns AI produces often: plausible but nonexistent APIs, missing timeouts and backoff, swallowed exceptions, over-broad IAM, N+1 queries, hard-coded values, and tests that restate the implementation.

### Attribution in pull requests

The PR template includes:

```text
AI assistance: none | assisted | agent-authored
Tool: <name and version, if any>
What I verified: <one or two sentences: ran tests X, read all lines, checked behavior Y>
```

Attribution is for traceability and learning, not blame. It lets us correlate defects with AI use and tune controls. Commit trailers (for example `Co-Authored-By`) are acceptable in addition. Do not remove attribution to avoid scrutiny.

### Test requirements

- New behavior has tests in the PR. The tests exist before approval, not as follow-up work.
- At least one test per requirement is written or explicitly verified by a human against the ticket, not against the implementation.
- Prefer property-based tests and boundary cases for generated parsing, math and state logic.
- Run mutation testing on high-risk changed code; a surviving mutant often exposes a tautological test. See [Testing Strategy](../01-engineering-practices/testing-strategy.md).

### License and IP

- Use only tools whose terms do not claim rights over our code and do not train on it by default (Legal confirms per vendor; owner TBD).
- Run SCA on every PR. A generated dependency suggestion is a new dependency and goes through the normal approval.
- If a suggestion looks verbatim from a public project, do not merge it; ask the assistant for a different approach or write it directly.
- Do not feed third-party confidential code (customer or partner) into an assistant unless the contract allows it.

### Secrets and data handling

| Data class | Examples | Approved tools | Rule |
|------------|----------|----------------|------|
| Public | Open-source code, public docs | Any approved tool | No restriction |
| Internal | Source code, designs, internal tickets | Approved enterprise tools with no-training terms | Allowed; no personal accounts |
| Confidential | Customer data, credentials, keys, regulated data | Only tools explicitly approved for this class (TBD) | Prefer synthetic or masked data; never paste secrets |

Practical rules: use synthetic data for debugging prompts; scrub logs before sharing; keep secrets in AWS Secrets Manager and reference them by name; run secret scanning in pre-commit and CI. If a secret reaches a prompt, treat it as compromised: rotate it, and report to Security within the incident process.

### Repo instruction files

An instruction file tells an assistant how this repo works: build and test commands, conventions, boundaries, and things it must never do. Treat it as code: reviewed, versioned, short, and free of secrets. Put the same facts a new hire needs on day one.

EXAMPLE `AGENTS.md` (also valid as `CLAUDE.md`):

```markdown
# Orders Service

## What this is
Java 21 service on ECS Fargate that owns the order lifecycle. Owner: TBD team.
Upstream: checkout-api. Downstream: payments-service (sync), order-events (SNS).

## Commands
- Build: `./gradlew build`
- Unit tests: `./gradlew test`
- Integration tests: `./gradlew integrationTest` (uses LocalStack; no real AWS)
- Lint and format: `./gradlew spotlessApply detekt`
- Run locally: `docker compose up` then `./gradlew bootRun`

## Conventions
- Hexagonal layout: `domain/` has no framework imports; adapters live in `adapters/`.
- All outbound calls use the shared HTTP client with a 2s timeout and 3 retries with jitter.
- Errors: return typed results; do not catch and ignore exceptions.
- Money is `BigDecimal` in minor units; never `double`.
- Logging: structured JSON; never log request bodies or PII fields.
- Database changes: Flyway migrations, backward compatible for one release.

## Testing rules
- Every behavior change needs a test. Prefer testing through public interfaces.
- Do not edit existing test assertions to make a failing test pass; explain the change.
- Aim for tests that fail if the logic is wrong, not tests that mirror the code.

## Boundaries (do not)
- Do not modify `infra/`, IAM policies, or `.github/workflows/` without a human instruction.
- Do not add dependencies without listing them and the license in the PR description.
- Do not read or write `.env`, credential files, or anything under `secrets/`.
- Do not run commands that touch real AWS accounts; use LocalStack.

## Pull requests
- Small, single-purpose; under 400 changed lines.
- Fill in the AI attribution fields in the PR template.
- Link the ticket and state how it was tested.
```

Keep instruction files under about 150 lines; long files dilute the signal. Review changes to them like changes to build scripts, because they steer automated edits.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Single approved enterprise assistant | Most teams | Specialized needs not met | Simple governance; vendor concentration |
| Several approved tools, per data class | Mixed workloads | Small org without owner to maintain list | More review effort; better fit |
| Local or self-hosted models | Confidential data that cannot leave the boundary | Teams without ML platform skills | Infrastructure and quality cost |
| Block-all-AI for a repo | Contractual or regulatory prohibition | General use | Productivity loss; shadow use risk |

## Anti-patterns

> **Anti-pattern:** Using a personal account with an unapproved assistant because it is faster. This bypasses data, license and retention controls and is a policy breach regardless of intent.

- A giant instruction file that restates the wiki. Assistants follow short, specific, testable rules better than prose.
- Hiding AI use. Undisclosed use removes the signal we need to improve controls.
- Letting an assistant "fix" a failing test by weakening the assertion.
- Copying prompts that contain internal hostnames, account IDs or customer names into public forums.

## Worked example

EXAMPLE: An engineer asks an assistant to add pagination to a list endpoint. The assistant also changes the IAM policy in `infra/` to allow `dynamodb:Scan` because its first approach scanned the table.

The reviewer, following the checklist, sees an unrelated `infra/` change in a logic PR, rejects the infra part, and asks for a query on an existing index instead. The author updates the PR attribution to say the first approach was discarded. The instruction file gains a line: "Do not modify `infra/` without a human instruction", which it already had; the team checks why the assistant ignored it (file not loaded by the tool) and adds the check to onboarding.

## Review questions a Bar Raiser will ask

- Which data classes does this tool see, and where is that approved?
- What did the author verify personally, and how would we know?
- What in the diff is unrelated to the stated task?
- Is the instruction file current, and does it forbid the risky actions in this repo?
- If this code had a license problem, how would we find it?

## Related pages

- [AI-SDLC](ai-sdlc.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md)
- [Testing Strategy](../01-engineering-practices/testing-strategy.md)
- [Documentation Standards](../01-engineering-practices/documentation-standards.md)
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
