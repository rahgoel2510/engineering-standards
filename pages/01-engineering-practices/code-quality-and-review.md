---
title: Code Quality and Review
labels: code-quality, code-review, engineering-practices
order: 1
status: draft
owner: TBD
---

Code review is the cheapest place in the lifecycle to find a defect, a design mistake or a security flaw, and the only place where knowledge is spread deliberately. It also becomes a bottleneck and a rubber stamp very easily. This page sets limits on the size of a change, the speed of review and the automation that must run before a human looks, so that human attention goes to design and correctness rather than formatting.

> **Tenet:** The author owns the quality of the change; the reviewer owns the quality of the codebase. Both are accountable, and neither is a substitute for automation.

## In 60 seconds

- **Why it matters:** A 2,400-line pull request gets approved in 20 minutes. A hidden rounding change then under-bills customers for six weeks.
- **What you do:**
    1. Keep each pull request to 400 changed lines or fewer.
    2. Get a first review within 1 business day.
    3. Let automated checks run format, lint, type and secret scans before asking a human.
    4. Describe what changed, why, how you tested it and how to roll back.
    5. Get a second, domain-qualified reviewer for API, schema, IAM or infrastructure changes.
- **Start with:** [Testing Strategy](testing-strategy.md), the next step: proving your change works.

## Why this matters

A team merges a 2,400-line PR titled "Refactor billing and add proration". Two reviewers approve in 20 minutes because nobody can hold that much context. A rounding change hidden in the refactor under-bills 3 percent of annual plans for six weeks before finance notices. Nothing was malicious; the process made the defect invisible. Reviewers find fewer defects as a change grows, so we cap size. The 400-line figure is a starting default, not a measured law; tune it with your own data (median PR size and defects found per review).

## The standard

| Level | Statement | Verified by |
|---|---|---|
| Must | Every change to a production code path merges through a pull request with at least one approval from a code owner who is not the author. | Branch protection rule (required reviews, CODEOWNERS enforced); repo settings audit |
| Must | Direct pushes to the default branch are disabled for everyone, including admins. | Branch protection config checked by scheduled repo-compliance job |
| Should | PRs are 400 changed lines or fewer (excluding generated code, lockfiles and snapshots). PRs over 800 lines require a written justification in the description. | PR size check in CI posts a status; dashboard of median and p90 PR size |
| Should | First review response within 1 business day; PRs are merged or closed within 3 business days of being opened. | Review-latency dashboard (time to first review, time to merge) reviewed in team WBR |
| Must | Formatting, linting, type checking, and secret scanning pass in CI before human review is requested. | Required status checks on branch protection |
| Must | Changes that alter a public API, a data schema, IAM policy or infrastructure require review from a second, domain-qualified reviewer. | CODEOWNERS entries for those paths; review gate |
| Should | Reviews that approve with unresolved design questions record the decision in the PR or an ADR. | Spot audit by Bar Raiser during quarterly review sampling |
| May | Teams may use pair or mob programming as a substitute for asynchronous review when the second person is a code owner and is recorded as co-author. | Co-authored-by trailer present on merge commit |

## How it works

### Author responsibilities

The author's job is to make the review easy and the change safe. A good PR description answers four questions: what changed, why, how it was tested, and how to roll it back. Use a template so nobody has to remember.

```markdown
## What and why
One paragraph. Link the ticket and, if relevant, the design doc or ADR.

## How I tested it
- Unit: new tests in OrderServiceTest
- Integration: ran against staging stack, output attached
- Not tested: concurrent refund path (tracked in TICKET-123)

## Risk and rollback
- Blast radius: checkout only, behind flag `proration_v2` (default off)
- Rollback: disable flag; no schema change
```

Authors self-review the diff before requesting review. In our experience a share of review comments on a first pass are things the author would have caught by reading their own diff (we have no measured figure; track it on your own team).

### Reviewer responsibilities

Review in this order, and stop at the first level that fails:

1. **Is this the right change?** Does it solve the stated problem, and does it belong in this service?
2. **Is it correct and safe?** Error paths, concurrency, idempotency, input validation, authorization, data migration safety.
3. **Is it operable?** Logs, metrics, alarms, timeouts, retries and rollback.
4. **Is it maintainable?** Naming, coupling, test quality.
5. **Style.** Should be machine-enforced; if a human is commenting on style, automate it.

Label comments so the author knows what blocks the merge:

| Prefix | Meaning | Blocks merge |
|---|---|---|
| `blocker:` | Defect, security or design problem | Yes |
| `question:` | Reviewer needs an answer to approve | Yes until answered |
| `suggestion:` | Better approach, author may decline with reason | No |
| `nit:` | Minor preference | No |

### Automation before humans

The flow below follows a change from the author's self-review to merge, with automated checks (including static application security testing, SAST) running before any human is asked.

```flow
title: From push to merge
caption: Automation runs first, so reviewer attention goes to design and correctness. Click a stage for details.
lanes: Author | Automation | Reviewer
stage: Describe and self-review
  lane: Author
  icon: doc
  purpose: Read your own diff and write what changed, why, how it was tested and how to roll back.
  owner: Author
  artifact: Pull request description
stage: Run automated checks
  lane: Automation
  icon: check
  purpose: Format, lint, type check, unit tests, secret scan and SAST run on every push.
  owner: CI pipeline
  artifact: Required status checks
  gate: All checks green before human review is requested
stage: Fix and re-push
  lane: Author
  icon: code
  purpose: If any check fails, the author fixes it and pushes again.
  owner: Author
stage: Review in order
  lane: Reviewer
  icon: review
  purpose: Check the right change, then correct and safe, then operable, then maintainable; style is automated.
  owner: Code owner who is not the author
  artifact: Labelled comments (blocker, question, suggestion, nit)
  gate: Blockers and questions resolved
stage: Second reviewer for risky paths
  lane: Reviewer
  icon: shield
  purpose: API, schema, IAM and infrastructure changes also need a domain-qualified reviewer.
  owner: Domain-qualified reviewer
stage: Merge
  lane: Author
  icon: launch
  purpose: Merge through the pull request; direct pushes to the default branch are disabled.
  owner: Author
  artifact: Merged commit
```

The reference CI fragment below shows the automated checks in one configuration.

A reference CI configuration fragment (GitHub Actions syntax; the principle is tool-agnostic):

```yaml
jobs:
  pr-checks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - name: Format and lint
        run: make fmt-check lint
      - name: Type check
        run: make typecheck
      - name: PR size
        run: |
          LINES=$(git diff --numstat origin/main...HEAD -- . ':!*.lock' ':!**/generated/**' | awk '{s+=$1+$2} END {print s}')
          echo "changed lines: $LINES"
          [ "$LINES" -le 800 ] || { echo "PR exceeds 800 lines; split it or justify"; exit 1; }
      - name: Secret scan
        run: gitleaks detect --redact
```

### Making large changes reviewable

Large work is delivered as a stack of small, independently safe PRs, each of which can be deployed. Prefer: (1) a PR that adds the new code path behind a flag, (2) a PR that migrates callers, (3) a PR that removes the old path. Mechanical changes (renames, formatting, dependency bumps) go in their own PRs with a clear "no behavior change" label so reviewers can skim them.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|---|---|---|---|
| Asynchronous PR review | Default for almost all changes | Urgent incident fix with nobody available | Latency; context switching |
| Pair or mob programming | Complex or risky change, onboarding | Routine change; distributed time zones | Two engineers' time up front |
| Trunk-based with short-lived branches (under 2 days) | Mature CI, feature flags available | No flag system and no fast tests | Needs strong test and flag discipline |
| Long-lived feature branches | Rare: one-way migrations that cannot be flagged | Almost always | Merge pain; big-bang integration risk |
| Post-merge review | Sev1 mitigation only | Any non-emergency | Defects reach production unreviewed |

Emergency changes during a Sev1 may merge with one approval from the incident commander's delegate. A retroactive full review is required within 2 business days and tracked in the COE.

## Anti-patterns

> **Anti-pattern:** The rubber-stamp review. Approvals within minutes on large PRs, "LGTM" with no comments, and reviewers who never request changes. Track the ratio of PRs with at least one substantive comment; if it falls low (30 percent is a starting default, tune it with your own data) the process is theater.

- **The mega-PR.** Mixing refactor, feature and dependency bump. Split it.
- **Style wars in review.** Humans arguing about brace placement. Encode it in a formatter and move on.
- **Reviewer as gatekeeper.** One person reviews everything and becomes a single point of failure. Rotate and widen the CODEOWNERS list.
- **Silent approval of own design concerns.** If you approve with doubts, write them down.
- **Coverage-driven review.** Approving because the coverage number went up, without reading the tests.
- **Review by seniority.** Junior engineers' reviews are valuable; they find the unclear code.

## Worked example

A payments team has a p90 PR size of 1,100 lines and a median time to merge of 6 days. The manager proposes three changes and measures for a quarter.

1. Add the PR size check at 800 lines (warn at 400), generated files excluded.
2. Add a review rota: each engineer is the first-responder reviewer for one day per week, with a 4-hour first-response target during business hours.
3. Add the PR template and move formatting and lint to a required check.

After 8 weeks: median PR size 210 lines, p90 520, median time to merge 1.4 days, and escaped defects attributed to review gaps fell from 5 to 2 per quarter. The cost: a modest rise in PR count and the effort of learning to slice work. The team now plans stories as "three deployable slices" rather than one large change.

## Review questions a Bar Raiser will ask

- What is the median and p90 PR size for this team, and what do you do when a PR exceeds the limit?
- How long does a PR wait for its first review? Who is accountable when it waits too long?
- Which checks are required by branch protection, and can an admin bypass them?
- Show me a recent PR that was rejected or substantially changed in review. What did the reviewer catch?
- How do you ensure schema, IAM and infrastructure changes get qualified reviewers?
- What happened the last time an emergency change skipped review, and was the retroactive review done?

## Related pages

- [Testing Strategy](testing-strategy.md)
- [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md)
- [Security Engineering](security-engineering.md)
- [Technical Debt Management](technical-debt-management.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Infrastructure as Code Standards](../04-aws-cloud-enforcement/infrastructure-as-code.md)
