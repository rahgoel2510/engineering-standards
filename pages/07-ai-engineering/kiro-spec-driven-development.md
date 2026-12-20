---
title: Kiro Spec-Driven Development
labels: ai, kiro, specs, delivery
status: draft
owner: TBD
---

Kiro is an agentic IDE. Kiro's spec docs list CLI, web and mobile surfaces too. The feature claims on this page (Quick Spec, Requirements-First and Design-First, bugfix specs, parallel tasks) matched the Kiro specs documentation when checked in December 2026; the `.kiro/specs/<name>/` folder path was not stated there, so check it (verify against current Kiro docs). Its core idea is the spec: three markdown files that sit in the project next to the code. We use specs as the bridge between our delivery workflow and AI-built code. The spec is where the EWR's acceptance criteria, the design document and the work items meet.

> **Tenet:** The spec is the contract. AI builds from an approved spec, and a person approves the spec before any code is generated.

## In 60 seconds

- **Why it matters:** With only a chat prompt, the intent disappears. The reviewer cannot tell what the code should do, and tests match the code, not the need.
- **What you do:**
    1. Create a spec folder with requirements, design and tasks files.
    2. Have a named human approve requirements and design before tasks run.
    3. Link every acceptance criterion to at least one task.
    4. Use a Feature spec, not Quick Spec, for customer-facing or one-way-door work.
    5. Update the spec in the same pull request as the code.
- **Try it:** Pick one small EWP item and write three plain acceptance criteria. Create a Feature spec in Kiro and edit all three files (verify against current Kiro docs).
- **Start with:** [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md), because specs say what to build and steering says how.

## Why this matters

A team gets an EWR for a new fare-validation rule. An engineer types a long prompt into a chat and accepts the output. Two weeks later, the reviewer cannot tell what the code was meant to do. The prompt is gone. The design doc says something different. The tests match the code, not the requirement.

With a spec, the intent is a file in the repo. The reviewer reads three short documents first, then the code. When the code drifts, the diff shows it. This is the same discipline as [AI-SDLC](ai-sdlc.md), made concrete.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every AI-built feature under an EWP has a Kiro spec in the repo (`.kiro/specs/<name>/`) with requirements, design and tasks files before generated code is merged | PR check that the spec folder exists for PRs labelled AI-assisted; spec link in the PR template |
| Must | A named human approves `requirements.md` and `design.md` before tasks are executed; approval is recorded in the pull request or work item | Spec review comment or approval on the PR; work item field "spec approved by" |
| Must | Quick Spec is not used for one-way-door changes or customer-facing behaviour; those use a Feature spec (Requirements-First or Design-First) | Review checklist; PR template question "spec type" |
| Must | Each acceptance criterion in the EWR or EWP appears in `requirements.md`, and each requirement is linked from at least one task in `tasks.md` | Reviewer traceability check; optional CI script that lists unlinked requirements |
| Should | Bugs are fixed through a Bugfix spec that records the failing behaviour, the expected behaviour and the regression test | Bug work item links to a `bugfix.md`; reviewer check |
| Must | When code changes behaviour, the spec is updated in the same pull request, and stale specs are fixed or deleted | PR review checklist; quarterly spec freshness sample |

## Where specs live

In Kiro, a spec lives in `.kiro/specs/<name>/` with its three files. This page owns that rule for Kiro. The [AI-SDLC Boilerplate Starter Repo](ai-sdlc-boilerplate-starter-repo.md) shows a generic layout with a `work-items/` folder per EWR. It maps like this: `work-items/EWR-0000-name/intent.md` stays in the work-item folder and links to the Kiro spec at `.kiro/specs/<name>/`, which holds `requirements.md`, `design.md` and `tasks.md`. Do not keep two copies. For Copilot, which has no Kiro spec folder, the four files live in `work-items/`; the exact Copilot-side layout is (verify against current Copilot docs).

## How a spec maps to our workflow

The spec files are not new paperwork. They hold things we already create.

| Kiro file | Holds | Comes from | Our document |
|-----------|-------|------------|--------------|
| `requirements.md` | User stories and acceptance criteria. For bugs, `bugfix.md` instead | EWR acceptance criteria, refined in the EWP | [EWR Intake and Triage](../00-delivery-workflow/ewr-intake-and-triage.md) and [EWP](../00-delivery-workflow/ewp-engineering-work-plan.md) |
| `design.md` | Architecture, interfaces, data flow | The SA or SE design document | [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md) |
| `tasks.md` | Sequenced tasks and sub-tasks, linked to requirements | Work items under the capability | [Capabilities and Work Items](../00-delivery-workflow/capabilities-and-work-items.md) |

The flow below follows one EWR through the engineering work plan (EWP), three spec files and a pull request, with a solution architect (SA) or SE and a reviewer approving at the gates.

```flow
title: One EWR, three spec files, one pull request
caption: Gates sit before tasks run and before merge. AI drafts inside the gates, people decide at them.
lanes: Program team | SA or SE | Engineer with Kiro | Reviewer | Validation team
stage: EWR with acceptance criteria
  lane: Program team
  icon: inbox
  purpose: The EWR arrives with acceptance criteria that later appear in the requirements file.
  artifact: The EWR
  link: 00-delivery-workflow/ewr-intake-and-triage.md
stage: EWP with scope and ROM
  lane: SA or SE
  icon: plan
  purpose: The EWP sets the scope and the rough order of magnitude estimate; it is the planning unit.
  artifact: EWP and design document
  link: 00-delivery-workflow/ewp-engineering-work-plan.md
stage: requirements.md
  lane: Engineer with Kiro
  icon: doc
  purpose: Kiro drafts user stories and acceptance criteria and the engineer edits all of them.
  artifact: requirements.md
  gate: A named human approves it before tasks run
stage: design.md
  lane: SA or SE
  icon: design
  purpose: Architecture, interfaces and data flow, matching the approved design document.
  artifact: design.md
  gate: A named human approves it before tasks run
stage: tasks.md
  lane: Engineer with Kiro
  icon: tasks
  purpose: Sequenced tasks, each linked to a requirement and including tests; Kiro executes them and the engineer reads each result.
  artifact: tasks.md and the code
stage: Pull request
  lane: Reviewer
  icon: review
  purpose: The pull request carries the spec link, the AI label and a note on what was verified, and a human merges.
  gate: Human review before merge
  link: 07-ai-engineering/ai-adoption-policy.md
stage: Validation
  lane: Validation team
  icon: test
  purpose: Next quarter the validation team uses the spec in the repo as living documentation.
  artifact: Spec in repo, linked work items, tests mapped to requirements
```

The EWP is the planning unit. The spec is the build unit. One EWP can hold several specs, usually one per capability slice, for example one for UMB. Keep each spec small enough to review in one sitting.

## Requirements-First or Design-First

Kiro feature specs can start from either end.

| Start | Use when | Example |
|-------|----------|---------|
| Requirements-First | The need is clear but the solution is open | "Riders see a clear error when a tap fails" |
| Design-First | The architecture is already decided in the EWP design document | "Add a queue between the reader service and the ledger, as in the approved design" |

Rules of thumb:

- If the design document is approved, start Design-First and import it. Do not let the AI invent a second design.
- If the EWR is vague, start Requirements-First. Let the AI draft stories, then edit them hard.
- In both cases, a person reads and edits all three files. A draft is not an approval.

## Bugfix specs

A bug spec uses `bugfix.md` in place of `requirements.md`. Write three things: what happens now, what should happen, and what must not change. The last part protects the working behaviour around the bug. The regression test comes from this file, and a human checks it fails before the fix and passes after.

## When Quick Spec is not allowed

Quick Spec generates all three files in one pass, without approval gates. That is fast. It is also the easiest way to skip thinking. We allow it only for small, reversible, internal work.

| Allowed | Not allowed |
|---------|-------------|
| Internal script or tool | Anything customer-facing |
| Test data helper | Public APIs and contracts |
| Small refactor behind existing tests | Schema changes, data migrations |
| Documentation or config tidy-up | Auth, payments, fare logic, IAM |
| Spike marked as throwaway | Any one-way door (see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)) |

Even for allowed work, a person reads the three files before merge. Quick Spec removes Kiro's pauses; it does not remove ours.

## Spec review as a human gate

Spec review is cheaper than code review. A wrong sentence in `requirements.md` costs seconds to fix. The same error in 40 files costs a day.

The reviewer checks:

1. Does every acceptance criterion from the EWR appear, in plain words?
2. Is anything in the spec that the EWR did not ask for? Remove it or raise it with the Program team.
3. Does `design.md` match the approved design document, including failure cases?
4. Do the tasks cover tests, not just code?
5. Are one-way-door choices flagged for the Architecture Committee?

Record approval where the team already looks: the pull request or the work item. Do not build a new tool for it.

## Keeping specs current

Kiro keeps specs in sync with code: you can ask it to update the spec after a change. Use that, but check the result.

- Change behaviour: update the spec in the same pull request.
- Change only internals: update `design.md` if an interface or data flow moved.
- Finished work: leave the spec in the repo. It becomes living documentation for the next quarter's validation.
- Abandoned work: delete the spec folder in a pull request that says why.

Tasks show in-progress and completed states, and Kiro can run tasks in parallel. Only run tasks in parallel when they touch different files. A human still reads each result.

## Worked example

EXAMPLE: EWR "Show a retry hint when a validator tap fails" arrives for capability UMB.

1. The SE writes the EWP and a short design document. A reviewer approves it.
2. The engineer opens Kiro and starts a Design-First feature spec. She imports the approved design.
3. Kiro drafts `requirements.md`. She cuts two stories the EWR did not ask for and rewrites one criterion: "the hint shows within 1 second" becomes "TBD, confirm with the Program team".
4. She asks the SE to approve `requirements.md` and `design.md` in the pull request. The SE asks for a failure case: what if the display is offline? It is added.
5. Kiro drafts `tasks.md`. Each task links to a requirement. Task 6 is a human-written test for the offline case.
6. Kiro runs tasks one at a time. The engineer reads each change before the next task.
7. The PR carries the spec link, the AI label and a "what I verified" note, as [AI Adoption Policy](ai-adoption-policy.md) requires.

Evidence kept: the spec folder, approval comments, the PR, CI results.

## Try it

1. Pick one small EWP item from this quarter. Write its three acceptance criteria in plain words.
2. Create a Feature spec in Kiro for it. Edit all three files until a teammate can read them in five minutes.
3. Ask the teammate to find one requirement with no linked task. Fix it, then run the first task.

## Anti-patterns

> **Anti-pattern:** Treating the generated spec as approved because it looks professional. A confident draft is still a draft.

- Using Quick Spec to skip the design conversation for customer-facing work.
- Letting `design.md` disagree with the approved design document.
- Writing a spec once and never updating it, so the next validation team trusts a lie.
- Giant specs that cover a whole capability. Review quality falls as size rises.
- Tasks with no tests. Code without a test mapped to a requirement fails [AI-SDLC](ai-sdlc.md).
- Pasting secrets or customer data into a spec file. See [AI Code Security and Data Rules](ai-code-security-and-data-rules.md).

## Review questions

- Which EWR criterion does each requirement come from?
- Who approved the spec, and where is that recorded?
- Why was this spec type chosen, and is Quick Spec allowed here?
- Which test proves each requirement, and who read it?
- When did the spec last change, compared with the code?

## Related pages

- [AI-SDLC](ai-sdlc.md)
- [AI Adoption Policy](ai-adoption-policy.md)
- [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md)
- [AI-First Across the Delivery Workflow](ai-first-across-the-delivery-workflow.md)
- [Delivery Workflow overview](../00-delivery-workflow/_index.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [Testing Strategy](../01-engineering-practices/testing-strategy.md)
