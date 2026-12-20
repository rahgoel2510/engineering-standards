---
title: Capabilities and Work Items
labels: delivery-workflow, capability, work-items
order: 6
status: draft
owner: TBD
---

Once an EWP is approved, engineering work starts under a capability. UMB is one capability. Any other capability works the same way. Inside a capability, the work is cut into work items and tasks. This page explains how to slice work, what ready and done mean, and how to keep a clear line from the original request to the release.

> **Tenet:** Small slices that deliver value are easier to build, easier to test and easier to undo.

## In 60 seconds

- **Why it matters:** One huge work item sits at 80% for weeks and nobody knows what is left. A huge pull request gets a slow, shallow review.
- **What you do:**
    1. Link every work item to its capability and its EWP (the engineering work plan).
    2. Write acceptance criteria before work starts.
    3. Slice work so each piece can be shown and tested alone.
    4. Put the work item ID in each pull request.
    5. Close an item only when it meets the definition of done.
- **Start with:** [Build and Quality Gates](build-and-quality-gates.md) to see the checks every change must pass.

## Why this matters

A team has one large work item called "Build export feature". It sits at 80% for six weeks. Nobody can say what is left. A reviewer receives a pull request with four thousand changed lines. The review takes two weeks and finds little, because nobody can hold that much code in their head.

Smaller items show progress honestly. They fail early. They are reviewed in minutes.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every work item links to its capability and to the EWP it came from. | Required link fields on the work item (tool TBD) |
| Must | Every work item has acceptance criteria written before work starts. | Definition of ready check on the item |
| Must | Every pull request references one or more work item IDs. | Pull request template field; pipeline gate on missing reference |
| Must | A work item is closed only when it meets the definition of done below. | Done checklist on the item; sampled in validation |
| Should | A work item is sized to finish within a short period. An illustrative default is no more than 5 working days. The team may set its own limit. | Work item age report |
| Should | The release notes for each release list the work items and the EWRs they came from. | Release notes template; launch checklist item |
| Should | A release can be traced back to its EWR in under 10 minutes by someone who was not involved. The 10-minute figure is illustrative. | Quarterly trace drill, sampled by the TPM |

## Capabilities

A capability is a stable area of product or platform ability. Examples might include a payment feature set or a reporting service. UMB is a capability at Cubic CTS. What UMB stands for is TBD: confirm with the Program team. See the [glossary](workflow-glossary.md).

How capabilities work in this flow:

- One EWP may touch one or several capabilities.
- Each part of the EWP is mapped to one capability.
- Each capability has an owning team.
- Work in a capability follows that capability's own standards as well as this handbook.

If work does not fit a capability, say so in the EWP and ask the TPM. Do not invent a new capability for one piece of work. Whether new capabilities are allowed is a TBD decision.

## Work items and tasks

A **work item** is a piece of work with a clear result that a user or another system can see. A **task** is a step inside a work item, usually done by one person.

| Level | Example | Owner |
|-------|---------|-------|
| EWR | Daily fare totals by route | Program team |
| EWP | Plan for the export | SA and SE |
| Capability | A reporting capability, for example UMB | Capability team |
| Work item | Extraction job reads source data | Engineer |
| Task | Write the unit tests for the extraction job | Engineer |

## Slicing

Slicing is cutting work into thin pieces that each deliver something. Aim for vertical slices. A vertical slice goes through every layer: data, logic, interface. A horizontal slice does only one layer and delivers nothing alone.

```diagram
title: Slice by value, not by layer
caption: Each slice goes through data, logic and interface
stages: Slice 1 ~ read one route, end to end | Slice 2 ~ read all routes | Slice 3 ~ add the export file
band: Every slice can be shown and tested alone
```

Ways to slice:

1. By user step. Handle one step of the flow first.
2. By data. One route first, then all routes.
3. By rule. The simple rule first, then the exceptions.
4. By quality. A basic version first, then speed and polish.
5. By risk. Do the riskiest part first, so you learn early.

A good slice can be demonstrated and tested on its own. If it cannot, cut it differently.

## Definition of ready

A work item is ready when:

- It links to its EWP and capability.
- The goal is stated in one sentence.
- Acceptance criteria are written and testable.
- Dependencies are named and available.
- The team believes it fits in the size limit.
- Test approach is stated in one line.

## Definition of done

A work item is done when:

- Code is merged through the pipeline with all gates green. See [Build and Quality Gates](build-and-quality-gates.md).
- Tests for the acceptance criteria exist and pass.
- Documentation and runbooks that changed are updated.
- Monitoring for the change is in place, or the item says why not.
- The reviewer has approved.
- The item is linked to the pull request and the release.

For work that is validated one quarter later, "done" means ready for validation. "Live" is a separate state. See [Validation and Launch Readiness](validation-and-launch-readiness.md).

## Traceability

A request can be traced from the Program team's EWR to a release in six links, and each link is a field in a tool.

```flow
title: The trace from request to release
caption: Start at any stage and you can walk both ways, because every link is a field or an ID.
lanes: Program team | Systems engineers and solution architects | Engineering
stage: EWR
  lane: Program team
  icon: inbox
  purpose: The request, with its ID.
  owner: Program team
  artifact: EWR ID
  link: 00-delivery-workflow/ewr-intake-and-triage.md
stage: EWP
  lane: Systems engineers and solution architects
  icon: plan
  purpose: The plan for the request, linked both ways to the EWR.
  owner: SA and SE
  artifact: EWP ID
  link: 00-delivery-workflow/ewp-engineering-work-plan.md
stage: Capability
  lane: Engineering
  icon: cloud
  purpose: The stable area of ability the work lands under, such as UMB.
  owner: Capability team
  artifact: Capability name
stage: Work item
  lane: Engineering
  icon: tasks
  purpose: A piece of work with a clear result, linked to its capability and EWP.
  owner: Engineer
  artifact: Work item ID
  gate: Acceptance criteria written before work starts
stage: Pull request
  lane: Engineering
  icon: code
  purpose: The change, with the work item ID in its title.
  owner: Engineer
  artifact: Pull request link
  gate: References one or more work item IDs
  link: 00-delivery-workflow/build-and-quality-gates.md
stage: Release
  lane: Engineering
  icon: launch
  purpose: The release notes list the work items and the EWRs they came from.
  owner: Engineering team
  artifact: Release version
  link: 00-delivery-workflow/validation-and-launch-readiness.md
  detail: Where tools do not support links, put the work item ID at the start of the branch name and the pull request title.
```

Each stage is a field or a link in a tool, not a memory.

Traceability pays off at three moments. When a defect appears in production, you find the change and its reason. When a launch is questioned, you show what was asked and what was proven. When an auditor asks who approved a change, you have the record.

## Using AI inside work items

AWS Kiro and GitHub Copilot can help write code, tests and acceptance criteria. Mark AI-assisted pull requests as the [AI-SDLC](../07-ai-engineering/ai-sdlc.md) page requires. The human author still owns the change and answers the reviewer.

## Worked example

The EWP for the export has three parts. The SE slices them under the reporting capability into work items. Item one reads one route and writes a test file. Item two extends it to all routes. Item three adds the export file. Each has acceptance criteria. Item one is done on day three and is demonstrated to the Program team. They notice a column missing. It costs one hour to fix instead of three weeks. Each pull request has the item ID in its title. The release notes list the three items and the EWR ID.

## Try it

1. Choose one large work item in your capability.
2. Cut it into three vertical slices. Write acceptance criteria for each.
3. Check that each slice could be demonstrated alone.

## Anti-patterns

> **Anti-pattern:** One work item called "Phase 1" that holds the entire quarter.

- Work items with no acceptance criteria.
- Pull requests with no item reference.
- Slicing by layer, then integrating at the end.
- Closing an item as done when only the code exists.
- Tasks that nobody owns.

## Review questions

- Can you demonstrate this slice by itself?
- Where does the trace break between the EWR and the release?
- What does done mean for this item, and who checks it?
- Which item has been open longest, and why?
- Does this item belong in this capability?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [EWP: Engineering Work Plan](ewp-engineering-work-plan.md)
- [Build and Quality Gates](build-and-quality-gates.md)
- [Documentation Standards](../01-engineering-practices/documentation-standards.md)
- [Technical Debt Management](../01-engineering-practices/technical-debt-management.md)
- [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md)
