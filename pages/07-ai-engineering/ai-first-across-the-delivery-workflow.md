---
title: AI-First Across the Delivery Workflow
labels: ai, workflow, delivery, kiro
status: draft
owner: TBD
---

Our work follows a clear path. PI planning sets the quarter. The Program team sends EWRs. Each becomes an EWP, where SAs and SEs decompose the work, write the design and give ROM estimates. Engineering then builds work items under a capability such as UMB. The next quarter validates and launches it. This page shows where AI helps at each step, where a person decides, and what evidence we keep.

> **Tenet:** AI-first means AI drafts first at every stage. It does not mean AI decides. Each stage still ends with a named person and a record.

## In 60 seconds

- **Why it matters:** A hand-drafted EWP (the engineering work plan) can miss edge cases. Each miss found late costs a sprint.
- **What you do:**
    1. Start each stage with an AI draft, then edit it as a person.
    2. Name one human gate at every stage.
    3. Keep a person as owner of every ROM estimate (the rough cost and time range).
    4. Disclose AI use in the EWP, design or estimate, and verify every fact.
    5. Link the spec trail from the work item so validators can follow it.
- **Try it:** Take one recent EWR. Ask Kiro to list failure cases before you write the design, then prune the list by hand.
- **Start with:** [Kiro Spec-Driven Development](kiro-spec-driven-development.md), to carry work from EWP into build.

## Why this matters

An EWR says "improve the rider error message". A busy SE drafts the EWP by hand and misses two edge cases. The design review finds one. Validation next quarter finds the other. Each miss costs a sprint.

With an AI-first flow, the SE asks Kiro to list failure cases from the EWR before writing the design. The list is imperfect but cheap. A person prunes it. Two misses become zero or one, and the one is caught earlier. The gain is not speed alone. It is earlier discovery.

This page builds on the generic stages in [AI-SDLC](ai-sdlc.md) and ties them to our workflow.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each stage of the delivery workflow has a named human gate; AI output never moves an item to the next stage on its own | Work item workflow rules; approval audit |
| Must | AI-drafted content in an EWP, design document or ROM estimate is disclosed, and the author verifies every fact and number | Disclosure line in the document; design review checklist |
| Must | ROM estimates are made by a person; AI may suggest ranges and comparisons but the estimate states its basis and uncertainty | Estimate template fields; EWP review |
| Should | The spec trail (EWR criteria, EWP, spec files, PR, validation notes) is linked from the work item so validation can follow it | Work item links; validation sample check |
| Should | AI use at each stage is recorded in the work item or PR in one line, not in a separate report | PR and work item templates; quarterly sample |

## The flow at a glance

```diagram
title: AI-first path from EWR to operate
caption: Program team | SA and SE | SA and SE | Engineers | Engineers | Reviewers | Validation | Release owner
stages: EWR intake ~ AI summarizes and checks gaps | EWP ~ AI drafts breakdown | Design and ROM ~ AI drafts options | Work items ~ Kiro spec and tasks | Build ~ Kiro builds, human reads | Review and test ~ AI pre-review | Validate ~ AI drafts test notes | Launch and operate ~ AI summarizes alarms
band: Gate at every step: a named person approves. Evidence: the artifact already produced, with one line on AI use.
cols: PI planning sets the quarter | Work for next quarter built now | Last quarter's work validated now
```

## Stage by stage

### 1. EWR intake and triage

See [EWR Intake and Triage](../00-delivery-workflow/ewr-intake-and-triage.md).

- AI helps: summarize the EWR, find duplicates, list missing information, restate it in plain words.
- Human gate: the intake owner decides if the EWR is clear enough to plan.
- Evidence: the EWR with questions raised and answers recorded.
- Watch for: AI filling gaps with guesses. Ask the Program team instead.

### 2. EWP: engineering work plan

See [EWP Engineering Work Plan](../00-delivery-workflow/ewp-engineering-work-plan.md).

- AI helps: draft the breakdown into slices, list dependencies, suggest risks, check the plan against past EWPs.
- Human gate: the SA or SE owns the plan and signs it.
- Evidence: the EWP with an AI-use line and named owner.

### 3. Design document and ROM estimate

See [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

- AI helps: draft options, list failure modes, sketch data flow, compare with approved patterns, tag AWS service choices.
- Human gate: design review. One-way doors go to the Architecture Committee. ROM is human-owned (see The standard above).
- Evidence: design document, ADR for key choices, ROM with basis and confidence.
- Watch for: invented numbers and invented service limits. Verify every figure against vendor documentation.

### 4. Capability and work items

See [Capabilities and Work Items](../00-delivery-workflow/capabilities-and-work-items.md).

- AI helps: Kiro turns approved requirements and design into `tasks.md`; work items link to tasks. See [Kiro Spec-Driven Development](kiro-spec-driven-development.md).
- Human gate: spec approval before tasks run.
- Evidence: spec folder, approval record, linked work items under the capability (for example UMB).

### 5. Build and quality gates

See [Build and Quality Gates](../00-delivery-workflow/build-and-quality-gates.md).

- AI helps: generate code, tests and docs from tasks; hooks check tests and docs on save.
- Human gate: the author reads every line before the PR. CI gates stay on. No self-approval.
- Evidence: PR with AI label and "what I verified"; CI, scan and test results. See [AI Adoption Policy](ai-adoption-policy.md).

### 6. Review

- AI helps: advisory pre-review for style, obvious bugs and missing tests.
- Human gate: a human reviewer approves. Risky areas get a second reviewer.
- Evidence: review comments and reviewer identity.

### 7. Validation and launch readiness

See [Validation and Launch Readiness](../00-delivery-workflow/validation-and-launch-readiness.md). Work built last quarter is validated this quarter.

- AI helps: draft validation test cases from the requirements, compare behaviour with the spec, summarize defects, draft release notes.
- Human gate: validation lead signs readiness; release owner approves production.
- Evidence: validation results mapped to requirements, readiness checklist, release approval.
- Why the spec trail matters: validators were not in the build. The spec tells them what was intended.

### 8. Launch and operate

- AI helps: summarize alarms, correlate logs, draft runbook updates and incident timelines.
- Human gate: the on-call person decides and acts. Destructive steps need human approval.
- Evidence: deployment record, incident timeline, COE with human-verified facts. See [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md).

## Worked example

EXAMPLE: EWR "Support a new fare cap rule" in CY26 Q4, built for launch after CY27 Q1 validation.

1. Intake: AI lists four missing details. The intake owner gets answers from the Program team.
2. EWP: the SE accepts a three-slice breakdown, rejects a fourth, and marks the AI-use line.
3. Design and ROM: AI proposes two options. The SA picks one, notes it as a two-way door, and gives a ROM range with basis and "TBD" for the unknown dependency.
4. Work items: the engineer builds a Design-First Kiro spec under capability UMB. The SE approves it.
5. Build: Kiro works through tasks. The engineer reads each change. A hook asks for test updates on save.
6. Review: AI pre-review flags a missing null case. Two human reviewers approve because fare logic is risky.
7. Validation: next quarter, the validator uses the spec to write cases. One case fails. The defect goes back with the spec link.
8. Operate: on-call uses AI to summarize alarms. A person decides to roll back once. The COE records it.

## Try it

1. Take one recent EWR. Write down, for each stage above, one place AI could have helped.
2. Mark the one gate at each stage and who owned it.
3. Choose the stage with the weakest evidence. Add one line to its template.

## Anti-patterns

> **Anti-pattern:** AI-written EWPs and designs with no named author. When something is wrong, nobody owns the fix.

- Using AI at build but skipping it at planning, where early errors are cheapest to fix.
- Letting AI produce ROM numbers that the SE then repeats as fact.
- Separate AI paperwork that nobody reads. Use the existing artifacts.
- Validation teams who never see the spec, so they test from guesses.
- Treating "AI-first" as "human-last".

## Review questions

- At each stage, who is the named approver?
- Which artifact proves AI use and human verification?
- Can a validator trace a test to a requirement to an EWR criterion?
- Which numbers in the design came from a person and which from AI?
- Where did AI help find an error earlier than before?

## Related pages

- [AI-SDLC](ai-sdlc.md)
- [Kiro Spec-Driven Development](kiro-spec-driven-development.md)
- [AI-First Adoption Roadmap](ai-first-adoption-roadmap.md)
- [Delivery Workflow overview](../00-delivery-workflow/_index.md)
- [Production Readiness Review](../01-engineering-practices/production-readiness-review.md)
- [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)
