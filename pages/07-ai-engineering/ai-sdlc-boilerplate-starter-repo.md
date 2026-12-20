---
title: AI-SDLC Boilerplate Starter Repo
labels: ai, kiro, copilot, templates, specs
status: draft
owner: TBD
---

This page is a copy-ready starting layout for a repo that does AI-first work. It gives every work item the same four files: `intent.md`, `requirements.md`, `design.md` and `tasks.md`. It also gives the steering files, hooks and definition of done that go with them. The layout is Kiro first, with the GitHub Copilot equivalent beside it.

> **Tenet:** Start every AI-built change from the same files. If the intent, the requirements, the design and the tasks are in the repo, a reviewer can check the work without asking anyone what the prompt was.

## In 60 seconds

- **Why it matters:** Without a shared starting layout, the reason for a change lives in chat. Weeks later nobody can say why a choice was made.
- **What you do:**
    1. Give each work item a folder with intent, requirements, design and tasks files.
    2. Write each acceptance criterion so a test can check it, with an id.
    3. Get a named human to approve the first three files before tasks run.
    4. Keep steering files, hooks and a definition of done in the repo.
    5. Keep specs in one home only, never two copies.
- **Try it:** Copy the layout into a sandbox repo and fill the four files for one small item. Ask Kiro to read them before it writes code.
- **Start with:** [Kiro Spec-Driven Development](kiro-spec-driven-development.md), for how the three spec files work in Kiro.

## Why this matters

Two teams start work from the same EWR. One keeps the reason in a chat window and the acceptance criteria in a ticket. The other keeps both in the repo next to the code. Six weeks later the first team cannot say why a choice was made, and a new engineer asks the same questions again. The second team answers from the files.

A starter layout removes the "what do we write first" question. Teams copy it, fill it in, and spend their effort on the thinking.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each EWR or EWP work item that AI helps build has a work-item folder in the repo holding `intent.md`, and `requirements.md`, `design.md` and `tasks.md` either in that folder or, in Kiro, in the linked `.kiro/specs/<name>/` folder (see below) | PR check that the folder exists for PRs labelled AI-assisted; PR template link |
| Must | `intent.md` states the problem, who it is for, the EWR or EWP id, the non-goals and a named owner, and is one page or less | Reviewer read; template field check |
| Must | Every acceptance criterion in `requirements.md` is testable, written in the EARS style (see below) or an equally clear form, and has an id that a task and a test can cite | Traceability check by reviewer or script; [Kiro Spec-Driven Development](kiro-spec-driven-development.md) |
| Must | A named human approves `intent.md`, `requirements.md` and `design.md` before tasks run, and the approval is recorded in the PR or work item | Approval comment; work item field "spec approved by" |
| Must | The repo carries steering files, a hooks folder and a definition of done from the org baseline; teams may add rules but not weaken the baseline | Repo audit script; CODEOWNERS on the baseline files |
| Should | The same four files are used with Copilot; Copilot repo instructions point to the steering files so both tools follow one set of rules | Repo audit; tool owner check (Copilot specifics: verify) |
| Should | The starter layout has one owner (TBD), is versioned as a template repo or package, and is revisited each quarter after pilot feedback | Template repo history; quarterly review record |

## How the four files map to the delivery workflow

The files do not add a new process. They hold what the delivery workflow already produces.

| File | Holds | Workflow step it comes from |
|------|-------|-----------------------------|
| `intent.md` | Why this work exists, who it is for, non-goals, owner | The EWR: [EWR Intake and Triage](../00-delivery-workflow/ewr-intake-and-triage.md) |
| `requirements.md` | Stories and acceptance criteria with ids | EWR acceptance criteria, refined in the EWP: [EWP](../00-delivery-workflow/ewp-engineering-work-plan.md) |
| `design.md` | Approach, interfaces, data flow, failure cases, ROM notes | The design document and ROM: [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md) |
| `tasks.md` | Ordered tasks, each linked to requirement ids | Work items under the capability: [Capabilities and Work Items](../00-delivery-workflow/capabilities-and-work-items.md) |

The path is EWR to EWP, then design and ROM, then work items. `intent.md` and `requirements.md` start at the EWR. `design.md` is written during the EWP. `tasks.md` becomes the work items. One EWP can have several work-item folders, one per slice small enough to review in one sitting.

## Starter repo layout

```text
repo-root/
  README.md                      what this repo is, owner, how to run it
  AGENTS.md                      short pointer for any agent: read steering, read the work item
  docs/
    definition-of-done.md        the checklist (copy below)
    architecture-notes.md        living notes; see reverse-engineering page
  work-items/
    EWR-0000-example/            one folder per EWR or EWP slice
      intent.md
      requirements.md
      design.md
      tasks.md
  .kiro/
    steering/                    org baseline plus team files
      product.md                 what the product is, in 10 lines
      structure.md               folder layout and naming
      tech.md                    languages, frameworks, approved libraries
      code-quality.md
      testing.md
      security.md
      ai-working-agreement.md
    hooks/                       *.kiro.hook files, reviewed like code
    specs/                       Kiro-generated specs, one folder per spec (<name>/); home of the three spec files in Kiro
  .github/
    pull_request_template.md     includes the definition of done
    copilot-instructions.md      Copilot equivalent: points to .kiro/steering (verify name and behaviour)
    CODEOWNERS                   owners for steering, hooks, work-items
```

Pick one home for the three spec files. In Kiro, specs live in `.kiro/specs/<name>/` (the rule owned by [Kiro Spec-Driven Development](kiro-spec-driven-development.md)); `work-items/EWR-.../` then holds `intent.md` and a link to that folder. Without Kiro, for example with Copilot, `work-items/` holds all four files; the Copilot-side layout is (verify). Whether the first pilot keeps this split is still to confirm. Write the choice in the README. Do not keep two copies that drift apart.

## Kiro and Copilot side by side

| Need | Kiro | GitHub Copilot (verify each) |
|------|------|------------------------------|
| Shared rules for the repo | Steering files in `.kiro/steering/` | Repo instruction file such as `.github/copilot-instructions.md`; possibly path-specific files |
| Spec before code | Native spec flow: requirements, design, tasks | No native spec flow; ask the agent to read the four files in the work-item folder first |
| Small automations | Agent hooks in `.kiro/hooks/` | No direct equivalent; use CI checks and pull request templates |
| Connect outside tools | MCP from the approved allow-list | MCP support exists in some Copilot surfaces; same allow-list rules apply |
| Review of the pull request | Human review plus the AI reviewer in [Agentic PR Review](agentic-pr-review.md) | Copilot code review is one option; verify features and settings |

Rule for both: one set of standards, written once, read by both tools. See [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md).

## Templates

Copy these into each new work-item folder. Replace the text in angle brackets. Anything you cannot answer yet is marked TBD, not guessed.

### intent.md

```markdown
# Intent: <short title>

- Work item: EWR-<id> / EWP-<id>   (capability: <name>)
- Owner: <person, accountable for the outcome>
- Date: <date>   Status: draft | approved
- Approved by: <name, date>

## Problem
<Two to five sentences. Who has the problem, what happens today, why it matters.>

## Who it is for
<Riders, operators, support staff, another team. One line each.>

## Outcome we want
<One or two sentences a person outside the team can check later.>

## Non-goals
- <What this work will not do.>

## Constraints and risks
- <Deadlines, dependencies, data classes involved, one-way doors: yes or no>

## Open questions
- <Question> (owner: <name>)  TBD
```

### requirements.md (EARS-style acceptance criteria)

EARS (Easy Approach to Requirements Syntax) writes each requirement as one plain sentence in a fixed pattern. The patterns used here:

- Ubiquitous: `The <system> shall <response>.`
- Event-driven: `When <event>, the <system> shall <response>.`
- State-driven: `While <state>, the <system> shall <response>.`
- Unwanted behaviour: `If <condition>, then the <system> shall <response>.`
- Optional feature: `Where <feature is present>, the <system> shall <response>.`

```markdown
# Requirements: <short title>

Source: EWR-<id> acceptance criteria. Every EWR criterion appears below.

## R1: <short name>
**Story:** As a <role>, I want <goal>, so that <benefit>.

Acceptance criteria
- R1.1 When <event>, the <system> shall <observable response>.
- R1.2 If <error condition>, then the <system> shall <safe response>.
- R1.3 While <state>, the <system> shall <behaviour>.

## R2: <short name>
...

## Not in scope
- <Linked to non-goals in intent.md>

## Numbers and limits
- <Any number the EWR did not give is written as "TBD, confirm with <owner>".>
```

### design.md

```markdown
# Design: <short title>

- Design document: <link to approved EWP design, or "this file">
- Approved by: <name, date>
- One-way doors: <none | list, with Architecture Committee link>

## Approach
<Short description. Why this and not the main alternative.>

## Components and interfaces
- <Component>: <what it does, inputs, outputs>

## Data flow
<Steps in plain words, or a diagram.>

## Failure cases
| Case | Behaviour | Requirement |
|------|-----------|-------------|
| <dependency down> | <what the user sees, what we log> | R1.2 |

## Security and data
- Data classes touched: <list>   Secrets: none in repo
- Authn/authz changes: <none | list>

## Observability
- Logs, metrics, alerts added: <list>

## Test approach
- <Unit, integration, contract; which requirement each covers>

## ROM and rollout
- ROM: <TBD, from EWP>   Rollout and rollback: <plan>
```

### tasks.md

```markdown
# Tasks: <short title>

Rule: each task links to at least one requirement id. At least one task writes or updates a test.

- [ ] 1. <Task name>   (R1.1)
  - Done when: <observable check>
- [ ] 2. Write test for <case>   (R1.2)   owner: human
  - Done when: test fails without the change and passes with it
- [ ] 3. <Task name>   (R2.1)
- [ ] 4. Update docs and runbook   (all)
- [ ] 5. Spec sync: confirm requirements.md and design.md match the final code

Evidence to attach to the PR: test results, scan results, link to approvals.
```

## Steering files

Start with the seven files in the layout. Keep each short. Rules the AI can follow and a check can test, as in [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md). Example opening lines for two files:

```markdown
# testing.md (steering)
- Every requirement id in requirements.md has at least one test that names the id.
- Every new endpoint has a test for the 401 and 403 cases.
- Do not delete or weaken an existing test to make a change pass.
```

```markdown
# ai-working-agreement.md (steering)
- Read intent.md, requirements.md, design.md and tasks.md in the work-item folder before writing code.
- Do not change files outside the tasks listed. Ask when a task needs it.
- Never write secrets, customer data or personal data into any file.
- State what you could not verify.
```

## Hooks

Keep hooks narrow and safe, as in [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md). A good first set:

| Hook | Event | Job |
|------|-------|-----|
| Requirement trace | Manual | List requirement ids that have no task or no test. Report only. |
| Spec drift | Manual | Compare `design.md` with the code and list differences. Report only. |
| Test pairing | Save a source file | Suggest updates to the matching test file. |

Exact hook file fields: verify against current Kiro docs. Copilot has no equivalent; run the same checks as a CI script.

## Definition of done

Put this in `docs/definition-of-done.md` and in the pull request template. Edit it to fit the team, but do not drop items.

```markdown
## Definition of done
- [ ] intent.md, requirements.md, design.md approved by a named person (link)
- [ ] Every acceptance criterion has a test; tests name the requirement id
- [ ] Spec files updated to match the final behaviour
- [ ] CI passes: build, tests, lint, secret scan, dependency scan
- [ ] AI-assisted: label added, "what I verified" note written
- [ ] AI review comments read; each resolved or answered
- [ ] Human owner approved the pull request
- [ ] Docs and runbook updated; observability added where design.md says so
- [ ] No secrets, customer data or personal data in code, specs or prompts
```

This sits on top of the gates in [Build and Quality Gates](../00-delivery-workflow/build-and-quality-gates.md). It does not replace them.

## Worked example

EXAMPLE: The team gets EWR "Show a retry hint when a validator tap fails".

1. The owner copies the starter folder to `work-items/EWR-0000-retry-hint/` and fills `intent.md`. The non-goals say "no change to fare logic".
2. The SE refines `requirements.md` with the EWR criteria. "Within 1 second" is written as TBD, confirm with the Program team.
3. The engineer drafts `design.md` in Kiro, Design-First, from the approved EWP design. A reviewer approves the three files in the PR.
4. Kiro drafts `tasks.md`. Each task cites a requirement id. The offline-display test is written by a person.
5. Tasks run one at a time. The pull request carries the definition of done with every box checked or explained.

## Try it

1. Create a template repo from this layout in a sandbox.
2. Fill the four files for one small item from this quarter.
3. Ask a teammate who did not write them to find one requirement with no task. Fix it.

## Anti-patterns

> **Anti-pattern:** Treating the four files as paperwork to satisfy a checker. If nobody reads them, they are worse than nothing.

- Letting the AI write all four files and approving without reading.
- Writing acceptance criteria that cannot be tested, such as "the hint is user friendly".
- Keeping two copies of specs in different folders.
- Copying the starter once and never taking in baseline changes.
- A definition of done with boxes ticked and no evidence behind them.
- Putting secrets or customer examples into the files "for context".

## Review questions

- Which EWR or EWP does each folder come from, and who approved it?
- Does every criterion have an id, a task and a test?
- Which steering files does this repo carry, and are they current?
- Where is the definition of done, and where is the evidence for it?
- Who owns the starter template, and when did it last change?

## Related pages

- [Kiro Spec-Driven Development](kiro-spec-driven-development.md)
- [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md)
- [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md)
- [Reverse-Engineering the Current Setup](reverse-engineering-the-current-setup.md)
- [Agentic PR Review](agentic-pr-review.md)
- [AI-SDLC](ai-sdlc.md)
- [Delivery Workflow overview](../00-delivery-workflow/_index.md)
