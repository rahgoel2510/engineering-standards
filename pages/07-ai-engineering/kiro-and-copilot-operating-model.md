---
title: Kiro and Copilot Operating Model
labels: ai, kiro, copilot, operating-model
status: draft
owner: TBD
---

We use AWS Kiro and GitHub Copilot today. We want an AI-first way of working with Kiro as the main tool. This page says which tool does which job, how we keep one set of rules for both, and how habits move from one to the other without a messy overlap.

> **Tenet:** One set of rules, two tools. The tool may change; the standard and the human gates do not.

## In 60 seconds

- **Why it matters:** A rule given to one tool and not the other lets a feature ship without audit logs. Two rule sets drift apart.
- **What you do:**
    1. Use only tools on the approved AI tool list.
    2. Write AI rules once, then copy them into each tool's own file.
    3. Start planned EWP work as a Kiro spec; keep Copilot for inline help.
    4. Apply the same gates to the output of either tool.
    5. Review licences and seat removals every quarter.
- **Try it:** Find where your team's AI rules live and count the copies. Put one rule in both `.kiro/steering/` and `.github/copilot-instructions.md` from one source (verify against current Kiro docs and GitHub documentation).
- **Start with:** [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md), to write the rules Kiro reads.

## Why this matters

A team uses Copilot chat for one feature and Kiro for another. Copilot gets a rule that "all endpoints need audit logging". Kiro never hears it. The Kiro-built endpoint ships without audit logs. Nobody was careless. There were simply two sets of instructions, and only one was kept up to date.

A clear operating model prevents this drift. It also stops two tools from fighting over the same job.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Only tools on the approved AI tool list are used; Kiro and GitHub Copilot are listed with permitted data classes | Approved tool list ([AI Adoption Policy](ai-adoption-policy.md)); quarterly review |
| Must | Rules for AI behaviour have one source (the org baseline); tool-specific files are derived from it and not edited separately | Repo audit comparing derived files with the baseline; PR review |
| Must | Every AI-assisted change follows the same gates whichever tool produced it: spec approval where required, human review, tests, scans | Branch protection; PR template; CI results |
| Should | Planned feature work under an EWP starts in a Kiro spec; Copilot is used for inline assistance and quick questions | Spec link on PRs; tool usage review by team lead |
| Must | Licence assignment and access removal for each tool are owned, recorded and reviewed at least quarterly (owner TBD, process TBD) | Licence register; access review record |

## Which tool for which job

This is guidance for today. Revisit it each quarter as the tools change.

The cards below compare AWS Kiro and GitHub Copilot by the jobs each is preferred for today, and the table after them lists every job.

```compare
title: Kiro or GitHub Copilot, by job
caption: Kiro is the main tool for planned work; Copilot is kept for inline help. One set of rules and the same gates apply to both.
option: Kiro | The main tool for planned EWP work, built around specs. | Turns an EWP slice into requirements, design and tasks; builds multi-file features from approved tasks; records bugfix specs with a regression test; encodes team standards in steering files and hooks | Run only one tool for autocomplete to avoid noise; apply the same gates to its output
option: GitHub Copilot | Inline help and quick questions. | Autocomplete while typing; quick questions about a line of code; pre-review of a pull request, advisory only (verify) | Items marked verify rest on GitHub features and need checking against current documentation; humans still approve every merge
```

| Job | Prefer | Why |
|-----|--------|-----|
| Turn an EWP slice into requirements, design and tasks | Kiro | Spec-driven development is its core feature. See [Kiro Spec-Driven Development](kiro-spec-driven-development.md) |
| Build a multi-file feature from approved tasks | Kiro | Agentic chat with file, URL and docs context; tasks track progress |
| Fix a bug with a regression test | Kiro | Bugfix specs record the failing and expected behaviour |
| Encode team standards for the AI | Kiro | Steering files and hooks |
| Autocomplete while typing | Copilot or Kiro | Either is fine; keep one active to avoid noise |
| Quick question about a line of code | Either | Low risk, short-lived |
| Pre-review a pull request | Copilot code review (verify) | Advisory only; humans approve |
| Hand a well-defined issue to an agent that opens a PR | Copilot coding agent (verify) or Kiro | Only inside agent guardrails; see [Agent and Tool Guardrails](agent-and-tool-guardrails.md) |

Items marked "verify" rest on GitHub features. Verify against current GitHub documentation before relying on them. Licensing and availability may differ for our plan.

## One source of rules for both tools

Each tool reads its own file.

| Tool | Where the rules go |
|------|--------------------|
| Kiro | `.kiro/steering/*.md` (see [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md)) |
| GitHub Copilot | `.github/copilot-instructions.md` (repository custom instructions; verify against current GitHub documentation) |
| Any other agent | `AGENTS.md` ([AI Adoption Policy](ai-adoption-policy.md)) |

Keep one source and derive the rest.

1. The org baseline lives in one place. Its owner is TBD.
2. A small script or template copies the shared rules into each tool file. The exact mechanism is TBD.
3. Teams add team rules to the baseline source or to their steering folder, not to a single tool file by hand.
4. A CI check compares the derived files with the baseline and fails when they differ.
5. When a rule changes, one pull request updates the source, and the derived files follow.

The derived files carry a header line: "Generated from the org baseline. Do not edit here." That line tells people where to go.

## Moving habits from Copilot toward Kiro

Do not force a switch in one sprint. Move habits in steps.

| Step | What changes | Signal that you are ready |
|------|--------------|---------------------------|
| 1. Add steering | Put team rules in `.kiro/steering/` while Copilot stays on | Rules reviewed and merged |
| 2. Spec one small item | Use a Feature spec for one low-risk EWP slice | The reviewer reads the spec before code |
| 3. Spec all new EWP work | Every new feature starts as a spec | Specs linked on all feature PRs |
| 4. Add hooks | Save-time test and doc checks | Hooks reviewed; noise is low |
| 5. Reduce overlap | Copilot kept for inline help only, if at all | Team agrees by retro |

At each step, keep the same gates. A faster tool is not a reason for faster approval.

## Licence and access governance

These are placeholders. Fill them in with the team that owns tool procurement.

| Item | Value |
|------|-------|
| Kiro licence owner | TBD |
| Copilot licence owner | TBD |
| Who may request a seat | TBD |
| Approval for a new seat | TBD |
| Seat removal when someone leaves or changes team | TBD, must be part of offboarding |
| Quarterly seat and usage review | TBD |
| Plan, data-retention and training terms | TBD, record from the vendor agreement |
| Contractors and third parties | TBD |

Do not assume what each plan does with our code. Read the agreement and record it in [AI Adoption Policy](ai-adoption-policy.md) terms before widening use.

## What not to do

- Do not run two tools to do the same job on the same change. Output clashes and reviewers cannot tell which tool wrote what.
- Do not keep separate rule files that people edit by hand in each tool.
- Do not use a personal account or personal licence for company code.
- Do not let a tool's "auto-approve" setting replace human review.
- Do not compare teams by how many suggestions were accepted. Compare outcomes: defects, review time, lead time.
- Do not turn on a new agent feature before it passes a pilot ([AI Pilots and Innovation Process](ai-pilots-and-innovation.md)).

## Worked example

EXAMPLE: A team of eight uses Copilot for everything and has no steering.

1. Week 1: the tech lead adds three steering rules and the same three to the Copilot instructions file, from one source.
2. Week 2: one engineer builds a small EWP slice with a Kiro spec. The reviewer notes the PR was easier to read.
3. Week 4: all new EWP features start as specs. Copilot stays on for autocomplete.
4. Week 8: the team reviews. Two hooks are kept, one is removed as noisy. The team records its maturity level.
5. Licence check: the lead finds two seats belong to people who left. Seats are removed. Process gap is raised with the owner (TBD).

## Try it

1. List the AI tools your team uses. Check each against the approved tool list.
2. Find where your team's AI rules live today. Count the copies.
3. Pick one rule. Make it appear in both tool files from one source.

## Anti-patterns

> **Anti-pattern:** Rules copied by hand into every tool. Within a month the copies disagree and nobody knows which one is true.

- Treating Kiro adoption as a tool install, with no change to review or planning.
- Letting each engineer choose their own tool for the same feature.
- Skipping licence reviews because "it is just a developer tool".
- Declaring Copilot "retired" before the team has working specs and steering.

## Review questions

- Where is the single source of our AI rules?
- Which tool built this change, and which gates did it pass?
- Who owns licences, and when did we last review them?
- What would we need before we stop using the second tool?
- Which "verify" items have we confirmed against vendor documentation?

## Related pages

- [AI Adoption Policy](ai-adoption-policy.md)
- [Kiro Spec-Driven Development](kiro-spec-driven-development.md)
- [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md)
- [AI-First Adoption Roadmap](ai-first-adoption-roadmap.md)
- [AI Pilots and Innovation Process](ai-pilots-and-innovation.md)
- [Technology Radar](../06-architecture-governance/technology-radar.md)
