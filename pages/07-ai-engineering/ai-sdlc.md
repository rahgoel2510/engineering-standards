---
title: AI-SDLC
labels: ai, sdlc, governance
status: draft
owner: TBD
---

The AI-SDLC describes how AI assistants and agents participate in each stage of the software lifecycle: plan, design, build, test, review, secure, release, operate and learn. For each stage it names what AI may do, the human gate that must remain, and the evidence we keep. The point is not to slow AI use down. It is to make the speed-up durable by ensuring that a faster producer of code does not become a faster producer of incidents.

> **Tenet:** AI may draft; a named human decides. Every stage has a gate a person owns and evidence a reviewer can inspect later.

## In 60 seconds

- **Why it matters:** More AI code means more review load. Without gates, a generated bug and a matching generated test ship together.
- **What you do:**
    1. Name one human author of record for every AI-assisted change.
    2. Keep humans on the design, merge, release and risk-acceptance gates.
    3. Add at least one human-checked test per requirement.
    4. Disclose AI use in designs, and verify every claim and number.
    5. Record your team's maturity stage, M1 to M3, each quarter.
- **Try it:** Take one recent AI-written change. Ask Kiro what happens when each dependency is slow, then add one human-written test.
- **Start with:** [AI Adoption Policy](ai-adoption-policy.md), for the working agreements that apply these gates.

## Why this matters

A team adopts an assistant and pull request volume doubles in a month. Reviewers, already at capacity, start approving larger diffs faster. A generated retry loop with no backoff and no jitter ships, passes unit tests (which the same assistant wrote to match the code), and amplifies a downstream brownout into a four-hour outage. Nothing was wrong with the assistant in isolation. The system lacked a gate where a human asked "what happens when the dependency is slow?" and lacked evidence the test was independent of the code.

Throughput without gates moves the bottleneck to review and operations, and moves risk to production. The AI-SDLC puts the gates back in explicit places.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every AI-assisted change has a named human author of record who is accountable for its behavior in production | Pull request template field; review gate |
| Must | Humans own the gates for design approval, merge approval, production release and risk acceptance; AI never self-approves | Branch protection requires a human reviewer; deployment approvals audited |
| Must | AI-generated tests do not count as the only evidence for AI-generated code; at least one test or check is human-reviewed against the requirement | Review checklist; coverage plus mutation report on changed code |
| Should | Teams record their maturity stage (M1 to M3) and revisit it each quarter | Team Scorecard AI adoption section |
| Should | AI use in design and planning is disclosed in the document and the author verifies every factual claim and number | Design review checklist |
| Must | Learnings from AI-related defects and incidents feed the COE and this standard | COE template field; quarterly review |

## How it works

### Stage by stage

| Stage | AI may | Human gate (must remain) | Evidence kept |
|-------|--------|--------------------------|---------------|
| Plan | Summarize tickets, draft acceptance criteria, find duplicates, estimate ranges | Product owner and tech lead confirm scope and priority | Ticket with criteria a person edited and approved |
| Design | Draft options, enumerate failure modes, produce first-pass diagrams | Author verifies every claim; design review approves; one-way doors go to the Architecture Committee | Design doc with AI disclosure line; review sign-off; ADR |
| Build | Generate code, refactors, boilerplate, migrations, scripts | Author reads every line before opening the PR; owns the result | PR with AI attribution; local test run output |
| Test | Propose cases, generate fixtures, suggest edge cases, draft property tests | Human maps tests to requirements; reviews assertions for tautologies | Coverage on changed lines, mutation score, reviewer note |
| Review | Pre-review for style, obvious bugs, missing tests, risky patterns | Human reviewer approves; AI review is advisory only | Review comments; reviewer identity on merge |
| Secure | Flag vulnerable patterns, suggest fixes, triage scanner findings | Security owner accepts or rejects findings; no auto-suppression | SAST/SCA results, suppressions with owner and expiry |
| Release | Draft release notes, generate runbook updates, summarize diffs | Release owner approves production promotion; rollback plan confirmed | Deployment record, approval log, release notes |
| Operate | Summarize alarms, correlate logs, propose mitigations | On-call decides and executes; destructive actions need human approval | Incident timeline noting which suggestions were used |
| Learn | Draft COE timeline, cluster incidents, suggest action items | COE owner verifies facts and signs off on root cause | COE with a human-verified timeline |

### Maturity stages

This page owns the maturity scale, M1 to M3 (how far a team has adopted AI). It is separate from autonomy levels A1 to A3 (what an agent may do alone; see [AI Agent Operating Model](ai-agent-operating-model.md)) and approval paths P0 to P3 (what a tool call needs; see [Agent and Tool Guardrails](agent-and-tool-guardrails.md)). For example, M3 (agentic) teams still run each agent at an A1 to A3 level and each tool at a P0 to P3 path.

Maturity is per team, per workflow, not per person. A team can be M3 in test generation and M1 in design.

| Level | Name | Description | Typical controls | Move up when |
|-------|------|-------------|------------------|--------------|
| M1 | Assisted | Individuals use approved assistants for autocomplete, chat and drafting; no shared practices | Policy awareness, approved tool list, PR attribution | Usage is consistent and the team shares prompts and pitfalls |
| M2 | Integrated | AI is part of the team workflow: shared repo instruction files, AI pre-review in CI, generated tests reviewed against requirements | Repo instruction file, AI review bot, test and mutation gates, metrics on the Team Scorecard | Defect escape and review load are stable or improving for two quarters |
| M3 | Agentic | Scoped agents execute multi-step tasks (upgrade a dependency, fix a flaky test) in sandboxes and open PRs for human merge | Agent guardrails, least privilege, audit logs, kill switch, blast-radius limits | Do not move up without a security review and an Architecture Committee decision |

Moving to M3 for any workflow is a one-way door in practice, because teams reorganize around it. See [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md) and [Agent and Tool Guardrails](agent-and-tool-guardrails.md).

### Flow with gates

```diagram
caption: Gate: PO ok | Gate: design review | Gate: author read | Gate: human mapped | Gate: human approve
stages: Plan | Design | Build | Test | Review
caption: Gate: security owner | Gate: release owner | Gate: on-call decides | Gate: COE owner
stages: Secure | Release | Operate | Learn
band: AI drafts inside each stage. The gate is the human check. Evidence is stored with the artifact.
```

### Evidence, not ceremony

Evidence must be cheap to produce and easy to inspect. Prefer artifacts the pipeline already creates: PR metadata, CI results, deployment approvals, the ADR. Do not add a separate AI paperwork process. The PR template carries one field for attribution and one for what the author verified (see [AI Adoption Policy](ai-adoption-policy.md)).

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Allow AI everywhere at M1 | Early adoption, low-risk repos | Regulated or safety-relevant code paths | Cheap to start; inconsistent quality; hidden risk |
| Mandate M2 controls for all repos | Shared services, customer-facing systems | Prototypes and spikes | Setup effort per repo; review tooling cost |
| Restrict AI by data classification | Code or data with contractual limits | Open-source-safe work | Friction; shadow usage risk if too strict |
| AI pre-review only, no AI approval | Always | Never relax this | Humans still review; AI review adds minutes of latency |

Decision rule: apply the lightest control that keeps a human accountable and evidence inspectable. Tighten where blast radius is large (payments, auth, data deletion, infrastructure).

## Anti-patterns

> **Anti-pattern:** AI writes the code and the tests. Tests derived from the implementation assert what the code does, not what it should do. Require at least one human-authored or human-verified test per behavior.

- Approving large AI-generated diffs because they look tidy. Cap diff size or require splitting; reviewers cannot hold more than a few hundred changed lines in their head.
- Treating AI review comments as approval. Branch protection must count only human approvals.
- Pasting production data, secrets or customer content into a prompt to "debug faster". See the data rules in [AI Adoption Policy](ai-adoption-policy.md).
- Measuring AI success by lines generated or suggestions accepted. These reward volume, not outcomes.
- Auto-suppressing scanner findings with an assistant. Suppressions need an owner and an expiry.

## Worked example

EXAMPLE: A team upgrades a major version of a Java HTTP client across 14 services.

1. Plan: the tech lead asks an assistant to list breaking changes from release notes. The lead checks the list against the vendor changelog and rewrites two items.
2. Design: one-page plan reviewed in design review; classified as a two-way door per service (canary, revert).
3. Build: an agent in a sandbox proposes a codemod for the 14 repos and opens 14 PRs. It has read access to repos and write access to feature branches only. Each PR carries the attribution label.
4. Test: the existing integration suite runs. A human adds two timeout-behavior tests because the old client defaulted to infinite read timeouts and the new one defaults to 30 seconds.
5. Review and secure: owners of each service approve their PR. SCA confirms no new vulnerable transitive dependency.
6. Release: staged over three days, one service first, with alarms on p99 latency and error rate; rollback is a revert.
7. Operate and learn: one service shows elevated 5xx from a legacy integration that relied on the old timeout. The COE records it, and the codemod checklist gains a "review explicit timeouts" step.

Evidence retained: 14 PRs with reviewers, CI results, deployment records, the COE note.

## Review questions a Bar Raiser will ask

- Who is the human accountable for this change in production, and what did they verify personally?
- Which tests exist because of a requirement, as opposed to because the code exists?
- What is the blast radius if the AI-suggested approach is subtly wrong?
- What evidence would let someone audit this decision in six months?
- At what maturity stage is this team in this workflow, and what control would you add before moving up?

## Related pages

- [AI Adoption Policy](ai-adoption-policy.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md)
- [Testing Strategy](../01-engineering-practices/testing-strategy.md)
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md)
