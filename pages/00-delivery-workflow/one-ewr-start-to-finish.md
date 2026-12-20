---
title: One EWR, Start to Finish
labels: delivery-workflow, worked-example, onboarding
status: draft
owner: TBD
---

The other pages in this section explain each stage on its own. This page follows one request through all of them, so you can see how the pieces connect. Everything here is **a made-up example**. The names, numbers and dates are invented to show the shape of the work. Mechanics marked "to confirm" are not settled yet.

> **Tenet:** If you can tell the story of one request from first ask to launch, you understand the flow.

## In 60 seconds

- **Why it matters:** Stages learned one by one leave gaps between them. A gap found at validation reaches the team long after the code was written.
- **What you do:**
    1. Read the made-up request and the one-picture view first.
    2. Follow the 11 stages and note who acts and what gets written.
    3. Compare each stage with the EWR you are working on now.
    4. Keep the cheat sheet beside you when you plan.
- **Start with:** [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) - the calendar this story runs on.

## The story at a glance

```diagram
title: One EWR through the flow (a made-up example)
caption: Plan | Intake | Plan | Design | Build | Build | Prove | Launch
stages: PI planning ~ CY26 Q4 | EWR and triage ~ ready or returned | EWP ~ SA and SE decompose | Design and ROM ~ range, not a date | Work items ~ under the capability | Build with specs ~ Kiro and gates | Validate ~ next quarter, to confirm | Launch ~ staged, with rollback
band: Each stage has one gate. Evidence is saved at every gate.
cols: Program team asks | Engineering plans | Engineering builds | Engineering proves
```

## The made-up request

The Program team wants riders to see a fare estimate on the phone before they tap in at a gate. Today riders learn the fare only after the trip. We follow this request through CY26 Q4 and into CY27 Q1.

## Stage 1: PI planning

- **Who:** The TPM runs the session. The engineering manager states capacity. The Program team brings its ranked requests.
- **Artifact:** The PI plan with three streams. In CY26 Q4, engineering does the engineering work for CY27 Q1 and validates the CY26 Q3 work that engineering already built, making it ready for launch. This is the safe agile way. How the quarters overlap in detail is **to confirm**.
- **Gate:** Committed work does not exceed stated capacity.
- **Where AI helps:** Summarising last quarter's carry-over and drafting the risk list. A person edits both.
- **Standard:** [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md).

## Stage 2: The EWR arrives and is triaged

The Program team sends the EWR. It says: "Riders cannot see what a trip will cost before they tap in. Outcome: an estimate shown on the trip screen. Out of scope: payments, new fare rules." An SA reads it against the definition of ready. One question comes back: "Is the estimate allowed to be wrong, and by how much?" The Program team answers in writing. Triage marks the EWR accepted and "Ready to size". The SA also flags a door: the estimate format will be read by other teams later, so that part is a one-way door.

- **Who:** Program team owner writes. SA triages.
- **Artifact:** The EWR with a triage record, a priority and a door flag.
- **Gate:** Definition of ready, seven ticks.
- **Where AI helps:** Kiro or Copilot can list missing questions. It cannot decide "ready".
- **Standard:** [EWR Intake and Triage](ewr-intake-and-triage.md).

## Stage 3: The EWP

Each accepted EWR gets one EWP. The SA owns it and an SE co-owns it. The EWP holds scope, the decomposition, links to the design and ROM, dependencies, risks and the capability mapping.

- **Who:** SA and SE. The engineering manager joins the plan review.
- **Artifact:** The EWP with a recorded plan review.
- **Gate:** Plan review held and recorded before any work item exists.
- **Where AI helps:** Drafting the first dependency list from the codebase. People confirm each one with the other team.
- **Standard:** [EWP: Engineering Work Plan](ewp-engineering-work-plan.md).

## Stage 4: SE and SA decomposition

The SA and SE split the request into three parts: a fare lookup, an estimate endpoint and a rider screen. They add review, test and handoff as a fourth line. They spot a dependency: the rider app team must ship a new screen slot. That dependency names the team, the need, the date (to be agreed) and who confirmed it.

## Stage 5: The design document

The SA writes a short design using the [Design Document Template](../09-templates/design-document-template.md). Door classification: two-way, with one one-way part, which is the estimate format. A Bar Raiser reviews only that part and asks for a version field. Alternatives include computing the estimate on the phone, which lost because fare rules would be copied into the app.

- **Who:** SA writes. SE contributes. Bar Raiser reviews the one-way part.
- **Artifact:** The design document, linked from the EWP.
- **Gate:** Minimum sections present. One-way door reviewed before build.
- **Where AI helps:** Drafting alternatives and spotting missing sections. The SA checks every line.
- **Standard:** [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md).

## Stage 6: The ROM estimate

All numbers below are illustrative.

| Part | Low (weeks) | Expected | High |
|------|-------------|----------|------|
| Fare lookup | 1 | 2 | 4 |
| Estimate endpoint | 0.5 | 1 | 2 |
| Rider screen | 0.5 | 1 | 2 |
| Review, test, handoff | 1 | 1.5 | 3 |
| **Total** | 3 | 5.5 | 11 |

Arithmetic: lows 1 + 0.5 + 0.5 + 1 = 3. Expected 2 + 1 + 1 + 1.5 = 5.5. Highs 4 + 2 + 2 + 3 = 11. Confidence is Medium. Assumptions: fare rules are readable through an existing interface; the rider app slot is ready. Triggers: the interface changes; the slot slips by more than one week; any part passes its high value. The ranges follow the sample in [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md), which owns the method and the example numbers. Use the [ROM Estimate Template](../09-templates/rom-estimate-template.md).

- **Who:** SE sizes. SA reviews. TPM records.
- **Gate:** A range with assumptions, confidence and triggers. No single date.
- **Where AI helps:** Sanity-checking that no part was forgotten. AI output is never the estimate.

## Stage 7: Work items under a capability

Engineering work starts under a capability. UMB is the example name; the real name is to confirm. Work items are cut small, each with acceptance criteria written first and a link to the EWP.

- **Who:** SE and engineers create items. The TPM checks traceability.
- **Artifact:** Work items such as "Add fare lookup", each linked to capability and EWP.
- **Gate:** Acceptance criteria before work starts.
- **Standard:** [Capabilities and Work Items](capabilities-and-work-items.md).

## Stage 8: Build with Kiro specs

The engineer opens a Design-First spec, since the design is approved. Short fragments:

```markdown
# requirements.md
- As a rider, I see an estimated fare before I tap in.
- Acceptance: the estimate is shown within 2 seconds (illustrative).

# design.md
- Estimate endpoint reads fare rules, returns amount and version field.

# tasks.md
- [ ] 1. Add fare lookup (requirement 1)
- [ ] 2. Add estimate endpoint with tests (requirement 1)
```

A named person approves requirements and design before tasks run. Kiro executes the tasks. A person reviews the pull request. See [Kiro Spec-Driven Development](../07-ai-engineering/kiro-spec-driven-development.md).

## Stage 9: Quality gates

Every pull request needs a non-author reviewer, passing tests, security scans, a pipeline-only deploy and a note on how failure will be seen. Kiro-written code passes the same gates. Evidence is saved and linked from the work item. See [Build and Quality Gates](build-and-quality-gates.md).

## Stage 10: Validation

This work was built in CY26 Q4 as CY27 Q1 scope. Validation, per the stated flow, is the work of the following quarter. The exact timing is **to confirm**. The validation owner collects test results mapped to acceptance criteria, scan results and performance results. Defects get a recorded cause.

## Stage 11: Launch decision

SRE runs the readiness review using the [ORR Template](../09-templates/orr-template.md) or a lighter form. There must be a staged rollout plan, a rollback that was tried outside production, and a completed launch checklist. The go-live decision is recorded with who decided, when, which evidence and which open risks. The deciding role is TBD. A post-launch review follows. See [Validation and Launch Readiness](validation-and-launch-readiness.md).

## What the Azure-to-AWS move changes

- The design document names the cloud target. AWS is the default.
- If the fare lookup reads an Azure workload, the EWP adds a dependency and the [Migration Playbook](../06-architecture-governance/migration-playbook.md) applies.
- Add rollback checks for both clouds during the move. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- AI use across stages follows [AI-First Across the Delivery Workflow](../07-ai-engineering/ai-first-across-the-delivery-workflow.md).

## Cheat sheet

| Stage | Who | Artifact | Gate |
|-------|-----|----------|------|
| PI planning | TPM, EM, Program team | PI plan, three streams | Within capacity |
| EWR triage | Program owner, SA | Triaged EWR | Definition of ready |
| EWP | SA, SE | EWP | Plan review recorded |
| Design | SA | Design document | One-way door reviewed |
| ROM | SE, SA | Range with assumptions | Range, not a date |
| Work items | SE, engineers | Linked items | Criteria first |
| Build | Engineers, Kiro | Spec, pull request | Spec approved, gates pass |
| Validate | Validation owner | Evidence | Criteria mapped to tests |
| Launch | SRE, deciding role TBD | Checklist, decision record | Rollback tried |

Five questions to ask at any stage: Is the outcome clear? Who owns this? What is the gate? Where is the evidence? What would change the plan?

## Try it

1. Take a small real request your team handled.
2. Fill in the cheat sheet row by row.
3. Mark each gap where nobody could name the artifact.

## Anti-patterns

> **Anti-pattern:** Reading this made-up story as the real plan for a real request.

- Copying the example numbers into a real estimate.
- Skipping stages because the example looks long. Small work has a [fast lane](fast-lane-hotfix-and-small-changes.md).

## Review questions

- Which stage would your team skip first, and what would it cost?
- Where would the evidence for your last launch be found?
- Which one-way door hides in your current work?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [Roles and Responsibilities](roles-and-responsibilities.md)
- [Workflow Metrics](workflow-metrics.md)
- [Workflow Glossary](workflow-glossary.md)
