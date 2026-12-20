---
title: How to Propose a Change
labels: governance, process
status: draft
owner: TBD
---
Anyone can propose a change to a standard, a pattern, or the handbook itself. This page explains the route, so good ideas do not stall and weak ones are caught early. The route depends on the kind of change and how hard it is to undo.

> **Tenet:** Make two-way-door changes fast and one-way-door changes carefully.

## In 60 seconds

- **Why it matters:** A good idea with no clear route stalls. A weak Must standard with no enforcement becomes a poster nobody follows.
- **What you do:**
    1. Pick your route from the table by kind of change.
    2. For a Must standard, write an RFC (request for comments) first.
    3. Check if the change is a one-way or two-way door.
    4. Share the draft with three team leads and one Bar Raiser.
    5. Run the comment period, then submit at least five business days before the committee meets.
- **Start with:** [RFC template](09-templates/rfc-template.md) to write your proposal in the expected shape.

## Choose the route

| Kind of change | Example | Route | Decision by | Target time |
|---|---|---|---|---|
| Typo, clarification, example, broken link | Fix a wrong default timeout in an example | Pull request to the handbook repository | Page owner | 2 business days |
| Change to a Should or May | Adjust a recommended PR size | Pull request with a short rationale | Page owner and one Bar Raiser | 5 business days |
| New or changed Must standard | Require canary deploys for service tier 1 services (the criticality scale in [Availability and Disaster Recovery](03-scaling-and-reliability/availability-and-disaster-recovery.md)) | RFC, then Architecture Committee review | Architecture Committee | Next ARC (up to 2 weeks) |
| New architecture pattern or technology | Adopt a new datastore | Design document or RFC, tech radar entry | Architecture Committee | 2 to 4 weeks |
| Major migration | Move a platform to another runtime | Migration proposal and design review | Architecture Committee | 2 to 4 weeks |
| Exception to a Must | Delay encryption on a legacy bucket | Exception request | Standard owner and security | 5 business days |

**Who decides.** Where the table says "Page owner" and a page's owner is still TBD, the decider is the Architecture Committee (ARC) member responsible for that section. Who that member is: owner TBD, to confirm.

## Timings (this page owns them)

The [RFC template](09-templates/rfc-template.md) and the [Design Document template](09-templates/design-document-template.md) follow these numbers. The numbers are starting values, not measured.

| Step | Timing |
|---|---|
| RFC comment period (before you submit to the committee) | At least 10 business days for a standards change; at least 5 business days for other proposals |
| Submit the RFC or design narrative to the committee | At least 5 business days before the meeting. The committee meets about every two weeks. |
| Decision note after the meeting | Within 2 business days |
| ADR filed and indexed | Within 5 business days of the decision |

## Steps for a Must-level change

A Must-level change follows eight steps, from writing the RFC (request for comments) to reviewing adoption, and each step has a record. Click a stage for its details.

```flow
title: Steps for a Must-level change
caption: A Must-level change moves from a written RFC to a recorded decision and an enforced standard.
stage: Write it down
  icon: doc
  purpose: Write the RFC using the template.
  owner: Proposer
  artifact: RFC
  link: 09-templates/rfc-template.md
  detail: State the problem, the customer or risk it addresses, the proposed standard, the tenet it serves, the mechanism that will enforce it, and the cost of adopting it.
stage: Check reversibility
  icon: flag
  purpose: Classify the change as one-way or two-way.
  owner: Proposer
  artifact: Door classification
  link: 06-architecture-governance/one-way-and-two-way-doors.md
  detail: One-way changes need broader review.
stage: Socialize early
  icon: people
  purpose: Share the draft with three affected team leads and one Bar Raiser.
  owner: Proposer
  artifact: Objections captured in the document
  gate: Comment period of at least 10 business days for a standards change
  detail: Capture objections in the document, not in side chats.
stage: Submit to the committee
  icon: inbox
  purpose: Submit at least five business days before the meeting.
  owner: Proposer
  artifact: Submitted RFC
  link: 08-operating-rhythm-and-metrics/architecture-committee.md
stage: Silent read and discussion
  icon: review
  purpose: The committee reads silently, then discusses.
  owner: Architecture Committee
  artifact: Outcome with reasons
  detail: The outcome is approved, approved with conditions, deferred for information, or rejected.
stage: Record the decision
  icon: check
  purpose: Write an ADR and index it.
  owner: Architecture Committee
  artifact: ADR
  gate: Filed and indexed within 5 business days of the decision
  link: 06-architecture-governance/adr-log.md
stage: Publish and enforce
  icon: shield
  purpose: Update the handbook page and build the enforcement mechanism.
  owner: Standard owner
  artifact: Pull request, pipeline rule, SCP or Config rule, rollout date and adoption target
stage: Review adoption
  icon: chart
  purpose: Track adoption and review it at the quarterly standards review.
  owner: Standard owner
  artifact: Adoption dashboard
  link: 08-operating-rhythm-and-metrics/standards-adoption-tracking.md
```

The timings table above owns the numbers, so check it before you submit.

## What makes a proposal strong

| Strong | Weak |
|---|---|
| Starts from a customer or operational problem with evidence (incidents, metrics) | Starts from a preferred tool |
| States the mechanism that enforces it and who builds it | Says "teams should" |
| Shows alternatives considered and why they lost | Presents one option |
| Quantifies adoption cost and benefit | Says "it will be better" |
| Includes a rollout and exit plan | Assumes immediate full adoption |

## Anti-patterns

- Proposing a Must with no enforcement mechanism.
- Bringing a decision to the committee that the team could safely make itself (a two-way door).
- Lobbying members individually instead of putting disagreement in the document.
- Re-opening an approved decision without new information.

## Editing the handbook (for contributors)

The handbook is maintained as Markdown in a repository and published to Confluence by a script. Edit the source file, run the validator, and open a pull request. Changes made directly in Confluence are overwritten on the next publish. The authoring rules are in the repository's authoring guide.

## Related pages

- [Standards Lifecycle and Exceptions](06-architecture-governance/standards-lifecycle-and-exceptions.md)
- [Design Review Process](06-architecture-governance/design-review-process.md)
- [Engineering Tenets](engineering-tenets.md)
