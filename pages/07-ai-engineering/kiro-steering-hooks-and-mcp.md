---
title: Kiro Steering, Hooks and MCP
labels: ai, kiro, steering, hooks, mcp
status: draft
owner: TBD
---

Specs say what to build. Steering, hooks and MCP say how Kiro should behave while building it. Steering files carry our standards. Hooks run small automations. MCP connects outside tools. Together they turn this handbook from a document people read into rules the tool follows.

> **Tenet:** Write the standard once, in a file the tool reads. A rule that lives only in a wiki will not be followed by an AI.

## In 60 seconds

- **Why it matters:** One team gave Kiro the logging rule and another did not. The second team's incident took three hours longer to solve.
- **What you do:**
    1. Put the org baseline rules in `.kiro/steering/` for each repo.
    2. Write short, specific, testable rules.
    3. Keep hooks narrow; they never deploy or write to production.
    4. Use Model Context Protocol (MCP) servers only from the approved list, read-only first.
    5. Keep secrets and customer data out of steering, specs and hooks.
- **Try it:** Write three steering rules from one handbook page, each under 18 words. Run Kiro on a small task with and without them (verify against current Kiro docs).
- **Start with:** [Kiro Spec-Driven Development](kiro-spec-driven-development.md), to pair these rules with an approved spec.

## Why this matters

Two teams use Kiro on the same platform. One tells the AI "use our logging standard". The other does not. Team A's code logs request IDs. Team B's code logs nothing useful, and an incident takes three hours longer. Both teams "followed the handbook". Only one gave the tool the handbook.

Steering fixes this. The baseline is shared, reviewed and versioned. Every Kiro session in the repo starts with the same rules.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each repo using Kiro has steering files under `.kiro/steering/` that encode the org baseline: coding, testing, security, logging and naming rules | Repo audit script; Team Scorecard |
| Must | The org steering baseline has one named owner (TBD) and changes by pull request with review from the owner and one security reviewer | CODEOWNERS entry for the baseline; PR history |
| Must | Steering, specs and hooks contain no secrets, credentials, customer data or personal data | Secret scanning on `.kiro/`; PR review |
| Must | Hooks are stored in `.kiro/hooks/`, reviewed like code, and never perform deploys, deletes outside the workspace, or production writes | Hook review checklist; CODEOWNERS on `.kiro/hooks/` |
| Must | MCP servers are used only from an approved allow-list; each entry records owner, data classes allowed, read or write scope and version | MCP allow-list register (owner TBD); [Agent and Tool Guardrails](agent-and-tool-guardrails.md) review |
| Should | Steering changes are announced to teams and revisited each quarter; stale rules are removed | Quarterly review record; steering change log |

## Steering: turning the handbook into files

Steering is how we say "here is how we work" to the AI. Each handbook standard that an AI can act on becomes a short steering rule.

| Handbook page | Steering file (example) | What the rule says |
|---------------|-------------------------|--------------------|
| [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md) | `code-quality.md` | Keep pull requests small. Follow the team style guide. No dead code. |
| [Testing Strategy](../01-engineering-practices/testing-strategy.md) | `testing.md` | Every requirement gets a test. Tests name the requirement they prove. |
| [Security Engineering](../01-engineering-practices/security-engineering.md) | `security.md` | Never hard-code secrets. Validate all input. Use the approved crypto library. |
| [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) | `observability.md` | Log with a request ID. Emit the golden signals for each service. |
| [AI Adoption Policy](ai-adoption-policy.md) | `ai-working-agreement.md` | Label AI-assisted work. List what you verified. |
| AWS standards (see [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md)) | `aws.md` | Use approved services and tags. No wide IAM policies. |

Write rules the AI can follow. Short, specific, testable.

- Good: "Every new endpoint has an integration test that checks the 401 case."
- Weak: "Write secure code."

Steering is guidance, not enforcement. The AI can still get it wrong. The pipeline checks (CI, scanners, review) stay in place. Steering reduces the number of problems the pipeline has to catch.

### Suggested repository layout

```text
.kiro/
  steering/    org baseline files plus team-specific files
  specs/       one folder per feature or bug, with the three spec files
  hooks/       *.kiro.hook files, reviewed like code
```

Two layers keep this manageable.

| Layer | Owner | Changes by |
|-------|-------|------------|
| Org baseline | Baseline owner (TBD) | Pull request to the baseline source, then synced to repos |
| Team files | The team | Normal pull request in the repo, with code-owner review |

A team file may add rules. It may not weaken a baseline rule. If a team needs an exception, it follows [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md).

How the baseline reaches repos (template repo, sync job, package) is TBD. Pick one mechanism in the first pilot and write it down.

### How steering changes are reviewed

1. Anyone proposes a change by pull request, stating the problem it solves.
2. The baseline owner and one security reviewer review it.
3. The change is tested in one pilot repo for at least one sprint. Compare AI output before and after.
4. The change is merged and announced in the engineering channel.
5. Each quarter, the owner removes rules nobody can explain.

Treat steering like code: version it, review it, and delete dead rules.

## Agent hooks: small, safe automations

Agent hooks are event-driven automations. They run an agent task when you save, create or delete files, or when you trigger them by hand. Each is a `.kiro/hooks/*.kiro.hook` file.

| Hook idea | Event | What it does | Risk and control |
|-----------|-------|--------------|------------------|
| Update tests | Save a source file | Asks Kiro to check the matching test file and suggest updates | The engineer reads the change. Tests still map to requirements. |
| Update docs | Save an API or interface file | Asks Kiro to refresh the related doc or README | Reviewer sees the doc diff in the PR |
| Spec drift check | Manual | Asks Kiro to compare `design.md` with the code and list differences | Output is a report, not an edit |
| New file starter | Create a file | Adds the standard header and test stub | Template comes from the baseline |
| Secret check | Save | Asks Kiro to flag likely secrets in the saved file | Does not replace the secret scanner in CI |

Hook rules:

- Keep hooks narrow. One event, one job.
- Hooks suggest or edit inside the workspace. They do not deploy, delete outside the workspace, or write to production.
- A hook never approves anything. People approve.
- Review a hook like code. A bad hook runs on every save.

Exact hook file fields: verify against the current Kiro documentation before writing the first one.

## MCP: connecting tools with care

MCP lets Kiro reach outside the editor: a ticket system, a docs search, a cloud API. That is useful and risky. A connected tool can read data and sometimes change it.

Rules for MCP:

1. Use only servers on the allow-list. Review and pin them like any dependency, as in [Agent and Tool Guardrails](agent-and-tool-guardrails.md).
2. Start read-only. Add write access only with a written reason.
3. Record which data classes each server may see. If it can see customer data, it needs a security review first.
4. Use per-person or per-agent credentials with least privilege. No shared admin tokens.
5. Never point an MCP server at production data in development sessions.
6. Treat tool output as untrusted text. It cannot give instructions to the agent ([Agent and Tool Guardrails](agent-and-tool-guardrails.md)).

Candidate servers (ticketing, docs, AWS read-only) are TBD until the allow-list owner reviews them.

## Worked example

EXAMPLE: The platform team sets up steering for UMB repos.

1. The baseline owner creates `.kiro/steering/testing.md` from the testing standard. It has five rules, each one sentence.
2. One pilot repo adopts it for a sprint. The team notices Kiro now writes a 401 test for each endpoint. It also writes brittle snapshot tests, so a sixth rule says "avoid snapshot tests for logic".
3. The security reviewer asks for `security.md` to forbid logging full request bodies. It is merged.
4. The team adds a save hook that asks Kiro to check the paired test file. The first week it makes noisy suggestions. They narrow the hook to files under `src/`.
5. A developer asks to connect a docs-search MCP server. It is not on the list. The owner reviews it, allows read-only, and records the data classes.

## Try it

1. Choose one handbook page you know well. Write three steering rules from it, each under 18 words.
2. Run Kiro on a small task with and without the rules. Note one difference.
3. Open a pull request that adds the file to `.kiro/steering/` and ask the baseline owner to review it.

## Anti-patterns

> **Anti-pattern:** Copying the whole handbook into one steering file. The AI follows short, specific rules far better than long prose.

- Teams writing private rules that contradict the baseline.
- Hooks that auto-fix and auto-commit with no human reading the change.
- Installing MCP servers from the internet because "it was a popular repo".
- Putting API keys or customer examples in steering to "give context".
- Never revisiting steering, so old rules fight new standards.

## Review questions

- Who owns the baseline, and who reviewed the last change?
- Which handbook standards have no steering rule yet?
- What can each hook do if it goes wrong?
- Is each MCP server on the allow-list, with data classes recorded?
- How do we know teams are using the current baseline?

## Related pages

- [Kiro Spec-Driven Development](kiro-spec-driven-development.md)
- [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md)
- [AI Code Security and Data Rules](ai-code-security-and-data-rules.md)
- [AI Adoption Policy](ai-adoption-policy.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
