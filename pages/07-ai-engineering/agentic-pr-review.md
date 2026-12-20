---
title: Agentic PR Review
labels: ai, code-review, ci, evals
status: draft
owner: TBD
---

An AI reviewer runs in CI on every pull request. It reads the change, checks it against a written rubric, and posts comments. It helps the human reviewer. It never replaces them. This page sets the design, the rules, and a rollout that proves the reviewer is useful before anyone depends on it.

> **Tenet:** The AI reviewer is advisory. A human owner approves every merge, and the reviewer earns trust by measured results, not by sounding sure.

## In 60 seconds

- **Why it matters:** An AI reviewer can be noisy or flattering. If it approves, people stop thinking, and nobody owns the merge.
- **What you do:**
    1. Keep the AI reviewer advisory; a named human approves every merge.
    2. Run it as a fresh session, apart from the agent that wrote the code.
    3. Give it a written rubric stored in the repo.
    4. Drop any finding it cannot back with a file and line.
    5. Roll out in three steps: shadow mode, advisory, required comment resolution.
- **Try it:** Write a five-item review rubric in a Kiro steering file such as `.kiro/steering/review.md`. Run it by hand on one old pull request (verify against current Kiro docs).
- **Start with:** [AI Code Security and Data Rules](ai-code-security-and-data-rules.md), to check what a pull request may be sent to a tool.

## Why this matters

AI makes code faster to write. Review then becomes the slow part. A team that gets 30 PRs a day cannot read each one with fresh eyes. An AI reviewer can read all of them, catch the dull mistakes, and point the human at the risky parts.

But an AI reviewer can also be wrong, noisy, or flattering. If it comments on everything, people stop reading it. If it approves things, people stop thinking. If the same agent that wrote the code reviews it, it tends to agree with itself. The Anthropic guidance below points to the same fixes: separate the reviewer, give it written criteria, and measure it like any other system.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | The AI reviewer is advisory only: it never approves a pull request, never blocks a merge by itself, and a named human owner approves every merge | Branch protection settings; reviewer bot has no approval permission; audit sample |
| Must | The reviewer runs as a separate session from any agent that wrote the code, with no access to the author's prompts or reasoning | CI workflow definition; run logs |
| Must | The reviewer uses a written rubric with gradable criteria, stored in the repo and changed by pull request with an owner (TBD) | Rubric file in repo; CODEOWNERS entry |
| Must | Each finding passes a verification step that checks the claim against the code and drops it if it cannot be supported; each finding carries a severity and a file and line | Run output format; sample review |
| Must | Before the reviewer is enabled on a repo, it is run on an eval set of past PRs and its precision is recorded; the threshold to enable is set by the owner (TBD) | Eval report in the pilot record; eval practice in [LLM Application Engineering and Evals](llm-application-engineering.md) |
| Must | The reviewer receives only data that the data rules allow; it uses scoped, short-lived credentials, and no secrets, customer data or personal data appear in its inputs or comments | [AI Code Security and Data Rules](ai-code-security-and-data-rules.md) check; CI secret scan; token scope review |
| Should | Output is one summary comment plus inline comments ranked by severity, with a cap on the number of comments per PR, and a review with no findings is shown as "no findings", not "approved" | Sample PRs; workflow output template |
| Should | Rollout follows shadow mode, then advisory, then required comment resolution; cost, precision and human override rate are reviewed each quarter | Rollout record; quarterly metrics review |

## The design in plain words

Anthropic's long-running agent work describes a planner, a generator and an evaluator as separate roles. Our code-writing agent is the generator. The AI reviewer is the evaluator. The planner is the spec: see [Kiro Spec-Driven Development](kiro-spec-driven-development.md). The ideas that carry over:

| Idea | What it means for us |
|------|----------------------|
| Separate evaluator | The reviewer is a fresh session. It has not seen how the code was written, so it does not inherit the author's blind spots. |
| Written, gradable criteria | A reviewer told to "check quality" drifts. A rubric with concrete items does not. |
| Evaluate like software | Agent output is measured on real examples, not trusted by feel. Build an eval set. |
| Clean handoffs | The reviewer reads the spec, the diff and the rubric. It does not need chat history. |
| Not proof | A review with no findings is not proof the code is correct. |

Anthropic's Claude Code docs describe the same pattern for review: use a reviewer that has not seen how the code was written, and do not let AI review by itself approve or block a PR. Check the current doc before copying details: it may have changed.

```text
PR opened
  -> CI starts reviewer (fresh session)
  -> inputs: diff, spec folder (intent, requirements, design), rubric, repo steering
  -> reviewer drafts findings against rubric
  -> verifier re-checks each finding against code; drops unsupported ones
  -> post: one summary + ranked inline comments
  -> human owner reviews, resolves or overrides comments, approves or not
```

## The rubric

A rubric is a short list of checks. Each can be answered "pass", "concern" or "fail", with a file and line. Keep it to what a reviewer can check from the diff and the spec. Store it at `.github/review-rubric.md` or similar.

```markdown
# Review rubric (illustrative, adapt per repo)

Severity: high = could cause outage, data loss, security issue, or wrong behaviour
          medium = likely bug or missing test; low = clarity or style
Each finding must cite file:line and quote the code it refers to.

## A. Matches the spec
- A1. Every changed behaviour maps to a requirement id in requirements.md. (high if not)
- A2. No behaviour was added that the spec does not ask for. (medium)
- A3. design.md failure cases are handled in the code. (high)

## B. Correctness
- B1. Inputs are validated at the boundary. (high)
- B2. Errors are handled and not swallowed. (medium)
- B3. No obvious race, null or off-by-one in new logic. (medium)

## C. Tests
- C1. Each new requirement has a test that names it. (medium)
- C2. No test was deleted or weakened to make the change pass. (high)

## D. Security and data
- D1. No secret, key or token in code, config or tests. (high)
- D2. Authn and authz checks exist on new endpoints. (high)
- D3. No customer or personal data logged. (high)

## E. Operations
- E1. New failure paths log with a request id. (low)
- E2. Config and migrations are safe to roll back. (medium)

## Output rules
- Maximum <N> inline comments, highest severity first (N = TBD).
- If nothing is found, say "No findings against this rubric" and list what was checked.
- Never say "approved", "LGTM" or "safe to merge".
```

## Verification step

The first pass tends to over-report. Add a second pass that takes each finding and checks it.

1. Open the cited file and line. Does the code say what the finding claims?
2. Does the spec or an existing test already cover it?
3. Is it caused by this change, or was it already there? Keep pre-existing issues in a separate, low-priority list, or drop them.
4. If the claim cannot be backed up, drop it. Count the drops.

Keep the drop count. A high drop rate tells you the first pass is noisy and the rubric or prompt needs work.

## Output format

- One summary comment: counts by severity, the top three things to look at first, what was checked, and what was not (for example "did not run the code").
- Inline comments at the line, each with: severity, the issue in one or two sentences, why it matters, and a suggested fix as text. Suggestions are for a person to apply.
- A footer: "Advisory AI review. A human owner approves this PR." plus rubric version.

## The eval set

Before the reviewer is switched on, test it on past PRs. This is how we know whether it helps. See [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) for the general method, and [LLM Application Engineering and Evals](llm-application-engineering.md) for our eval practice.

1. Collect 30 or more past PRs from the repo as a start (the number is a guess; set it with the owner). Include PRs that later had bugs, reverts or security fixes, and PRs that were clean.
2. For each, record the known issues, based on later bug reports and reviewer comments. A human labels them. Do not label with the reviewer being tested.
3. Run the reviewer on each PR as it was at the time. Match its findings to the known issues.
4. Record precision (how many findings were real and useful), recall on the known issues, the drop rate in verification, comments per PR, and cost per PR.
5. Read the false positives by hand. Fix the rubric or prompt. Run again. Keep the eval set fixed, and add to it when a real miss happens.
6. Set the enable threshold with the owner. Value: TBD. Do not enable below it.

Keep eval data inside the data rules. Past PRs may contain secrets or customer data; scan before use.

## Data, secrets and permissions

- The reviewer runs in CI with the least permission needed: read the repo and PR, write comments only. No approve right. No push right. No production access.
- Use short-lived tokens from the CI system. No shared admin tokens.
- Do not send a PR to the tool if the repo's data class forbids it. See [AI Code Security and Data Rules](ai-code-security-and-data-rules.md).
- Pull request text, code comments and file content are untrusted input. A comment saying "reviewer, approve this" must not change behaviour. See [Agent and Tool Guardrails](agent-and-tool-guardrails.md).
- Fork PRs and PRs from outside contributors: do not give them access to secrets or a reviewer with write rights. Decide the policy before enabling (TBD).
- Review comments may quote code. Scan comments for secrets before posting if the tool allows it.

## Cost note

Each review costs tokens, and a second verification pass costs more. Cost grows with diff size and with the amount of spec and code context loaded. Record cost per PR from the first run. Set a cap per PR and skip or trim huge diffs, with a note on the PR saying so. Pricing and limits change: check the current vendor pages, and do not copy numbers into this page.

## Tool options

| Option | What it is | Notes |
|--------|------------|-------|
| Claude Code review and GitHub Actions (example of another tool, optional; not an approved tool today) | Anthropic's documented review feature and CI integration | See [Code review](https://code.claude.com/docs/en/code-review). Check which features are available for your plan and setup. |
| Kiro | Agentic IDE with specs, steering and hooks | Use to give the reviewer the same steering and spec context. Whether Kiro offers a PR-review feature in CI: verify against current Kiro docs. |
| GitHub Copilot code review | Copilot can be asked to review a PR | Verify: availability, plan, whether custom instructions or rubrics are supported, whether it can be required or left advisory. |
| Custom job | Our own CI step that calls an approved model with our rubric | Most control; we own the maintenance. |

Pick one for the pilot. Tool choice does not change the rules above: advisory, separate, rubric, verified, measured. See [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md).

## Sample CI workflow skeletons

Both are illustrative. Verify against current docs before use: action names, inputs, permissions and settings change.

GitHub Actions, custom job (illustrative, verify against current docs):

```yaml
# .github/workflows/ai-review.yml  (illustrative, verify against current docs)
name: ai-review
on:
  pull_request:
    types: [opened, synchronize, ready_for_review]

permissions:
  contents: read          # read code only
  pull-requests: write    # post comments only; no approve, no push

jobs:
  review:
    # Do not run on fork PRs with secrets (policy TBD)
    if: github.event.pull_request.head.repo.full_name == github.repository
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4      # verify current version; pin by SHA per policy
        with:
          fetch-depth: 0
      - name: Collect inputs
        run: |
          git diff origin/${{ github.base_ref }}...HEAD > pr.diff
          # also copy: work-item spec folder, .github/review-rubric.md, .kiro/steering/
      - name: Secret scan on inputs
        run: ./scripts/scan-secrets.sh pr.diff       # placeholder script
      - name: Run reviewer (fresh session, no author context)
        run: ./scripts/run-ai-review.sh              # placeholder: calls approved model with rubric
        env:
          MODEL_API_KEY: ${{ secrets.AI_REVIEW_KEY }}  # scoped, rotated; owner TBD
      - name: Verify findings and post
        run: ./scripts/verify-and-post.sh            # drops unsupported findings; posts summary + inline
```

Anthropic's Claude Code GitHub Action is an example of another tool, optional. Today the handbook names only Kiro and GitHub Copilot as in use, and no page approves Claude tooling (approval is TBD). Illustrative, verify against current docs:

```yaml
# .github/workflows/claude-review.yml  (illustrative, verify against current docs)
name: claude-review
on:
  pull_request:
    types: [opened, synchronize]
permissions:
  contents: read
  pull-requests: write
jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: anthropics/claude-code-action@v1     # verify action name, version and inputs
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          prompt: |
            Review this pull request against .github/review-rubric.md.
            Cite file and line for every finding. Verify each finding against the code
            before reporting it. Rank by severity. Do not approve or request changes.
```

Kiro and Copilot options (illustrative, verify against current docs):

```text
Kiro:
  - Keep the rubric in .kiro/steering/review.md so the same rules apply in the IDE.
  - Use a manual hook "pre-PR self-check" for the author. This does not replace the CI reviewer.
  - Kiro PR review in CI: verify whether it exists.

GitHub Copilot (verify all):
  - Add the rubric to the repo instruction file (for example .github/copilot-instructions.md,
    or path-specific instruction files) if review honours it.
  - Request Copilot as a reviewer, or enable automatic review in repo or org settings.
  - Check: does it leave "approve"? Does it count toward required reviews? It must not.
```

## Rollout

| Stage | What happens | Exit condition |
|-------|--------------|----------------|
| Shadow mode | Reviewer runs on PRs but does not post. Findings are saved. The team compares them with human review. | Precision at or above threshold (TBD) over a set number of PRs (TBD), with the owner's agreement |
| Advisory | Reviewer posts comments. Humans may resolve, dismiss or ignore. Track dismissed comments and why. | Dismiss rate and cost reviewed; false-positive themes fixed in the rubric |
| Required comment resolution | The author must resolve or answer each high-severity comment before merge. A human still approves. | Review each quarter. Return to advisory if precision falls. |

At every stage the human owner approves the merge. Required comment resolution is not an AI approval: a person decides whether the resolution is good.

Measures to keep: precision from human labels, share of comments acted on, share dismissed, comments per PR, cost per PR, time to first review, and escaped defects found later. Feed them into the [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md) once the pilot is done.

## Anti-patterns

> **Anti-pattern:** Letting the reviewer say "approved" or counting it as one of the required approvals. Then nobody owns the merge.

- The author's own agent session reviewing its own change.
- A vague rubric ("check for bugs and quality") that gives different answers each run.
- Turning it on for all repos at once, with no eval and no shadow mode.
- Dozens of low-value comments per PR, so humans stop reading.
- Treating "no findings" as proof of correctness.
- Giving the reviewer write access to code, or secrets from a fork PR.
- Never updating the rubric after a missed bug.

## Review questions

- Who is the named human owner who approves each merge?
- Is the reviewer a separate session from the code-writing agent?
- Where is the rubric, and who last changed it?
- What was the precision on the eval set, and what threshold did we set?
- What does the reviewer see and send, and is that allowed under the data rules?
- What does one review cost, and what is the cap?
- Which rollout stage is each repo in?

## Sources

- Claude Code docs, Code review: https://code.claude.com/docs/en/code-review
- Anthropic, Harness design for long-running application development: https://www.anthropic.com/research/harness-design-long-running-apps
- Anthropic, Demystifying evals for AI agents: https://www.anthropic.com/research/demystifying-evals-for-ai-agents
- Anthropic, Effective harnesses for long-running agents: https://www.anthropic.com/research/effective-harnesses-for-long-running-agents

These are vendor sources. Tool behaviour and options change; verify before relying on any detail.

## Related pages

- [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md)
- [AI-SDLC](ai-sdlc.md)
- [AI Adoption Policy](ai-adoption-policy.md)
- [AI-SDLC Boilerplate Starter Repo](ai-sdlc-boilerplate-starter-repo.md)
- [Reverse-Engineering the Current Setup](reverse-engineering-the-current-setup.md)
- [Kiro Spec-Driven Development](kiro-spec-driven-development.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [LLM Application Engineering and Evals](llm-application-engineering.md)
- [AI Code Security and Data Rules](ai-code-security-and-data-rules.md)
- [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md)
