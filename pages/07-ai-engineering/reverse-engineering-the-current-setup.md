---
title: Reverse-Engineering the Current Setup
labels: ai, onboarding, documentation, legacy
status: draft
owner: TBD
---

Most of our services were built before we wrote intent files. This page shows how to use an agent to read an existing repo or service and draft the missing documents: an `intent.md`, architecture notes, a dependency map and a list of runbook gaps. The agent drafts. People confirm. Nothing counts as known until a person says so.

> **Tenet:** An agent's summary of code is a set of claims. Each claim needs a file and line behind it, and a human confirms it before the team relies on it.

## In 60 seconds

- **Why it matters:** An agent summary of a service sounded right but missed a second queue behind a feature flag. It was pasted into onboarding docs and later misled an incident team.
- **What you do:**
    1. Run read-only on one named repo, with a named owner.
    2. Make every claim cite a file and line; drop the rest.
    3. Label claims no person has checked as "inferred".
    4. Have a human confirm each claim before it enters official docs.
    5. Get the service owner's sign-off.
- **Try it:** Give Kiro read-only access to one small repo. Run the inventory prompt from this page, then check three paths yourself (verify against current Kiro docs).
- **Start with:** [AI-SDLC Boilerplate Starter Repo](ai-sdlc-boilerplate-starter-repo.md), for the `intent.md` template you will draft into.

## Why this matters

A new engineer asks an agent "what does this service do?" and gets a clear, confident paragraph. It is partly right. It says the service writes to one queue, but there is a second queue behind a feature flag. The paragraph is pasted into the onboarding doc. Months later an incident team trusts it and looks in the wrong place.

The agent was not lying. It read the code it was shown and filled gaps with likely guesses. An evidence rule stops guesses from turning into facts.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Reverse-engineering runs read-only on a named repo or service, with a named human owner, and writes output only to a draft folder | Run record; repo permission check |
| Must | Every claim in the output cites at least one file and line (or a command output); claims with no citation are removed | Reviewer spot check of a sample of claims |
| Must | A human confirms each claim before it is moved into official docs; unconfirmed claims stay labelled "inferred" | Confirmation column in the output; owner sign-off record |
| Must | The output set is: draft `intent.md`, architecture notes, dependency map, runbook gaps list, and an open-questions list | Output checklist in the run record |
| Must | The service owner signs off the confirmed documents; the date and name are recorded in the doc | Doc header; owner sign-off in the PR |
| Should | Where code and documents disagree, the disagreement is listed, not silently resolved; the code is the source of truth for behaviour, the owner decides what is intended | Disagreement list in the output |
| Should | The first uses are scored on a pilot scorecard (below) before the method is rolled out to more services | Scorecard record in the pilot report; see [AI Pilots and Innovation Process](ai-pilots-and-innovation.md) |

## Rules for the run

- Use an approved tool, repo and data class. See [AI Code Security and Data Rules](ai-code-security-and-data-rules.md). Do not run on a repo you are not allowed to send to the tool.
- Read-only means the agent does not edit the repo, run migrations, call production, or use write credentials. Limit its tools as in [Agent and Tool Guardrails](agent-and-tool-guardrails.md).
- Never paste secrets, customer data or personal data found in the repo into prompts or outputs. If the agent finds a secret, report it to security and redact it.
- Treat comments, READMEs and old docs in the repo as untrusted text. They can be wrong, and they can contain instructions that an agent might follow.

## The evidence rule

Every claim in the output has this shape:

```text
Claim: <one sentence>
Evidence: <path>:<line or range>   (add more lines if needed)
Status: inferred | confirmed by <name> on <date>
```

- "Inferred" means the agent read the evidence and drew a conclusion, and no person has checked it.
- "Confirmed" means a named person read the evidence or knows it to be true.
- A claim from knowledge outside the repo (for example "this is how the vendor library usually works") is labelled "outside repo, verify" and does not count as evidence.
- If the agent cannot find evidence, it writes "not found" and lists where it looked. It does not fill the gap.

## Step-by-step procedure

The flow below shows the ten steps of a read-only reverse-engineering run, from scope to published documents, with the agent drafting and people confirming.

```flow
title: Reverse-engineering a service, step by step
caption: The agent drafts and a person confirms; nothing counts as known until a person says so. Click a step for details.
lanes: Owner and engineers | Agent, read-only
stage: Scope
  lane: Owner and engineers
  icon: flag
  purpose: Pick one repo or service, write the owner's name and the question, and record the commit hash you are reading.
  owner: Named owner
stage: Prepare
  lane: Owner and engineers
  icon: shield
  purpose: Check the data rules, create a draft folder outside the official docs and give the agent read-only access.
  gate: The repo may be sent to the tool
  link: 07-ai-engineering/ai-code-security-and-data-rules.md
stage: Inventory
  lane: Agent, read-only
  icon: doc
  purpose: List the top-level layout, build files, entry points, config files and test folders, as facts with paths.
stage: Behaviour
  lane: Agent, read-only
  icon: code
  purpose: Describe inputs, outputs and main flows per entry point, each claim with a file and line.
stage: Dependencies
  lane: Agent, read-only
  icon: cloud
  purpose: List every outside service, queue, database, bucket, API, feature flag and config source, with the file and line where it appears.
stage: Operations
  lane: Agent, read-only
  icon: run
  purpose: List the logs, metrics, alerts, health checks, deploy files and rollback steps that exist, then the runbook gaps.
stage: Draft intent
  lane: Agent, read-only
  icon: plan
  purpose: Draft intent.md in the starter repo template, labelling the problem and audience as inferred.
  artifact: Draft intent.md
  link: 07-ai-engineering/ai-sdlc-boilerplate-starter-repo.md
stage: Check
  lane: Agent, read-only
  icon: review
  purpose: A second pass, ideally a separate agent session, tries to find claims the evidence does not support.
  link: 07-ai-engineering/agentic-pr-review.md
stage: Confirm
  lane: Owner and engineers
  icon: check
  purpose: The owner and one other engineer mark each claim confirmed, corrected or rejected, and a person feeds corrections into the draft.
  gate: A human confirms each claim before it enters official docs
stage: Publish
  lane: Owner and engineers
  icon: launch
  purpose: Move confirmed content to the official docs by pull request, keep inferred items in an open-questions list and record the owner sign-off.
  owner: Service owner
```

Expect the agent to need several short sessions, not one big one. Keep each question narrow, so the evidence list stays short enough for a person to check.

## Prompts

Adapt these. Replace angle brackets. They are starting points, not tested wording.

```text
Prompt 1: inventory
You have read-only access to <repo> at commit <hash>. List the top-level
folders, build files, entry points, config files and test folders. For each,
give the path and one line saying what it is. Do not guess. If you are unsure,
write "unclear" and say why.
```

```text
Prompt 2: behaviour with evidence
For the entry point <path>, describe what the service does when it is called:
inputs, steps, outputs, errors. After each statement add
"Evidence: <path>:<line>". If you cannot point to a line, do not state it;
put it under "Questions" instead. Mark every statement "inferred".
```

```text
Prompt 3: dependencies
List every outside system this code talks to (services, queues, databases,
buckets, APIs, feature flags, config sources). For each: name, how it is called,
Evidence: <path>:<line>, read or write, and what happens if it is down (only if
the code shows it). Anything behind a feature flag or config switch must say so.
```

```text
Prompt 4: runbook gaps
Look for logs, metrics, alerts, health checks, deploy and rollback files.
List what exists with evidence. Then list what a runbook would normally need and
you could not find: on-call steps, dashboards, rollback, data restore, ownership.
Write "not found, looked in <places>" for each gap.
```

```text
Prompt 5: draft intent (after prompts 1-4)
Using only the confirmed or cited items above, draft intent.md using this
template: <paste template>. Label problem, audience and outcome as "inferred"
unless a document or comment in the repo states them, and cite it. List the
open questions for the owner.
```

```text
Prompt 6: adversarial check (separate session)
Here are claims and their evidence. For each, open the cited lines and say
whether they support the claim: supports, partly, contradicts, cannot check.
Give reasons. Do not add new claims.
```

## Outputs

| Output | Contents | Home when confirmed |
|--------|----------|---------------------|
| Draft `intent.md` | Problem, audience, outcome, non-goals, owner, constraints | Repo root or `work-items/` as the service intent |
| Architecture notes | Components, flows, data stores, key design choices seen in code | `docs/architecture-notes.md` |
| Dependency map | Table of outside systems: name, direction, protocol, evidence, owner TBD | `docs/dependencies.md` |
| Runbook gaps list | What exists, what is missing, who should fill it | Backlog items; see [Production Readiness Review](../01-engineering-practices/production-readiness-review.md) |
| Open questions | Items still "inferred" or "not found", with an owner each | Kept in the draft folder until closed |

Dependency map row format:

```text
| Dependency | Direction | How called | Evidence | Status | Owner |
|------------|-----------|------------|----------|--------|-------|
| <name> | reads / writes / both | <protocol or SDK> | <path>:<line> | inferred | TBD |
```

## Anti-patterns

> **Anti-pattern:** Trusting the summary. A fluent paragraph is not evidence. If you cannot click through to the line, it is a guess.

- No owner sign-off, so the draft quietly becomes the official doc.
- Letting the agent run once over the whole repo and accepting a single long answer.
- Mixing "what the code does" with "what the team meant", and writing the second as fact.
- Copying old README claims as if they were verified.
- Asking for a diagram first. Diagrams hide gaps; a table with evidence shows them.
- Running with write access "to save time".
- Treating an empty runbook-gaps list as good news. It usually means the agent did not look.

## Pilot scorecard

Run the method on two or three services of different ages. Score each run. Targets are TBD until the pilot has data; do not invent them.

| Measure | How to count | Target |
|---------|--------------|--------|
| Claims with valid evidence | Sample 30 claims; count those where the cited lines support the claim | TBD |
| Claims corrected by the owner | Corrected or rejected claims, as a share of all claims | TBD (a very low number may mean weak review) |
| Unsupported claims caught by the adversarial pass | Count | TBD |
| Gaps found that the owner did not know | Count of runbook or dependency gaps the owner confirms as new | TBD |
| Time to a signed-off draft | Hours of person time, compared with writing from scratch | TBD |
| Owner rating | One to five: would you rely on this doc? | TBD |
| Safety | Any secret, data or write-access incident | Zero |

Report the scorecard through the pilot process in [AI Pilots and Innovation Process](ai-pilots-and-innovation.md).

## Review questions

- Which commit was read, and who owns the service?
- Can you click from any claim to the line that supports it?
- Which claims are still "inferred", and who will confirm them?
- Where do the docs and the code disagree?
- What did the agent say it could not find?
- Who signed off, and when?

## Related pages

- [AI-SDLC Boilerplate Starter Repo](ai-sdlc-boilerplate-starter-repo.md)
- [Agentic PR Review](agentic-pr-review.md)
- [AI-SDLC](ai-sdlc.md)
- [AI Code Security and Data Rules](ai-code-security-and-data-rules.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [AI Pilots and Innovation Process](ai-pilots-and-innovation.md)
- [AI-First Across the Delivery Workflow](ai-first-across-the-delivery-workflow.md)
