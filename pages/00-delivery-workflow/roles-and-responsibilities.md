---
title: Roles and Responsibilities in the Delivery Workflow
labels: delivery-workflow, roles, responsibilities
order: 9
status: draft
owner: TBD
---

A workflow only works when everyone knows their part. This page lists the roles in the delivery flow, what each one does at each stage, and who decides what. It uses the role names as given by Cubic CTS. Where the exact decision rights are not yet confirmed, the page says TBD. These are drafts to be confirmed, not approved rules.

> **Tenet:** Every stage has one accountable person. Many people may help, but one person answers.

## In 60 seconds

- **Why it matters:** When everyone assumes someone else books the readiness review, nobody does. The gap shows up in production.
- **What you do:**
    1. Find your role in the roles table.
    2. Check who is accountable at each stage in the responsibilities table.
    3. Write named people for each role on every EWR, EWP and launch.
    4. Record who made each decision, with their name.
    5. Ask before assuming anything marked TBD.
- **Start with:** [Workflow Glossary](workflow-glossary.md) to decode SA, SE, TPM and other role names.

## Why this matters

A team finishes a plan. Everyone assumes the TPM will book the readiness review. The TPM assumes the SRE will. The SRE assumes the engineering manager will. Nobody does. The review is skipped, and the gap shows up in production.

A table of who is accountable at each stage prevents this. It also tells newcomers whom to ask.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each stage of the flow has one named accountable role, shown in the responsibilities table below. Open exception: the go-live accountable role is TBD (see the "Decision needed" row). | Roles table reviewed at PI planning |
| Must | Each EWR, EWP and launch has named people for each role that applies, recorded on the item. | Owner fields on EWR, EWP and the launch checklist |
| Must | Decisions listed in the decision table are recorded with the name of the person who made them. | Decision records on the EWP and the launch checklist |
| Should | Role changes mid-quarter are handed over in writing, with the open items listed. | Handover note linked on the item |
| Should | The roles table is reviewed once a year, or when the process changes. The owner of this review is TBD. | Review date in the page history |

## The roles

| Role | Plain-language job |
|------|--------------------|
| Program team | Sends EWRs. Explains the need. Accepts the outcome. |
| SA | Decomposes the requirement. Shapes the design. Flags one-way doors. |
| SE | Works with the SA on decomposition, design and estimates. Makes sure it can be built. |
| Engineering manager (EM) | Owns team capacity, people and commitments. |
| TPM | Keeps the plan, dates, dependencies and risks visible. |
| SRE | Owns operational readiness and rollout safety. |
| Engineers | Build, test, review and run the change. |

The expansions of SA, SE and TPM beyond these short names are TBD in some cases. See the [glossary](workflow-glossary.md). Do not add your own.

## Responsibilities across the stages

The letters mean A accountable, R does the work, C consulted, I informed. Draft assignments, to be confirmed with the Program team and leads.

| Stage | Program team | SA | SE | EM | TPM | SRE | Engineers |
|-------|--------------|----|----|----|-----|-----|-----------|
| PI planning | C | R | R | A | R | C | C |
| EWR intake | A | R | C | I | R | I | I |
| EWP and design | C | A | R | C | I | C | C |
| ROM estimate | I | R | A | C | I | I | C |
| Capability work items | I | C | C | A | I | I | R |
| Build gates | I | C | C | A | I | C | R |
| Validation | C | C | C | R | R | A | R |
| Launch decision | C | C | C | R | R | R | I |
| **Decision needed: who is accountable for go-live** | TBD | TBD | TBD | TBD | TBD | TBD | TBD |
| Post-launch review | C | C | C | A | R | R | R |

The launch decision row shows no single A, so the Must above is not yet met for go-live. The "Decision needed" row marks this gap: no role is assigned, and none is invented here. Who is accountable for the go-live decision is TBD. Confirm with the Program team and engineering leads before this page leaves draft.

## Who decides what

| Decision | Proposed decider | Standard |
|----------|------------------|----------|
| Is an EWR ready? | SA, with Program team owner | [EWR Intake and Triage](ewr-intake-and-triage.md) |
| Priority of an EWR | Program team. Final tie-break is TBD. | [EWR Intake and Triage](ewr-intake-and-triage.md) |
| Is a part a one-way door? | SA, confirmed at design review | [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md) |
| Design approach | SA and SE, with Bar Raiser or ARC when required | [Design Review Process](../06-architecture-governance/design-review-process.md) |
| Quarter commitments | EM, with the TPM | [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) |
| A gate exception | See the process below | [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md) |
| Readiness | SRE | [Validation and Launch Readiness](validation-and-launch-readiness.md) |
| Go-live | TBD | [Validation and Launch Readiness](validation-and-launch-readiness.md) |

## Role details

### Program team

Writes clear EWRs. Answers questions quickly. Joins demos. Accepts or rejects the outcome using the outcome written in the EWR.

### SA

Leads decomposition and design. Names the door type. Brings in a Bar Raiser when needed. Keeps the design in line with the wider architecture, including the move to AWS. Reads AI-drafted design text with care.

### SE

Co-owns the EWP. Checks buildability. Produces the boilerplate and ROM estimates with the SA. Updates the estimate when a trigger fires.

### Engineering manager

Owns team capacity and the commitment. Protects the validation stream. Raises conflicts early. Makes sure the team has the access and tools, including AWS Kiro and GitHub Copilot where approved, to do the work.

### TPM

Keeps one visible plan. Tracks dependencies, risks and dates. Runs the cadence meetings. Reports status. See [Weekly Status Report](../08-operating-rhythm-and-metrics/weekly-status-report.md).

### SRE

Reviews operational readiness. Owns the readiness review. Helps design rollout and rollback. Stops a rollout when stop conditions appear.

### Engineers

Slice and build the work. Write tests. Review each other's code. Keep evidence. Operate what they build.

## Working across roles

The solution architect (SA), the systems engineer (SE), the engineering manager, the site reliability engineer (SRE) and the Program team each hold the accountable seat at different stages, and the flow below shows who holds it where.

```flow
title: Who is accountable at each stage
caption: Each stage sits in the lane of its accountable role; the go-live lane is TBD because no role is assigned yet.
lanes: Program team | SA | SE | Engineering manager | SRE | Go-live decider (TBD)
stage: PI planning
  lane: Engineering manager
  icon: flag
  purpose: Agree scope, capacity and risks for the quarter.
  owner: Engineering manager is accountable; SA, SE and TPM do the work
  artifact: PI plan
  link: 00-delivery-workflow/quarterly-cadence-and-pi-planning.md
stage: EWR intake
  lane: Program team
  icon: inbox
  purpose: Send a clear EWR and answer questions about it.
  owner: Program team is accountable; SA and TPM do the work
  artifact: Triaged EWR
  gate: The SA receives a ready EWR with the door flag
  link: 00-delivery-workflow/ewr-intake-and-triage.md
stage: EWP and design
  lane: SA
  icon: plan
  purpose: Decompose the requirement, shape the design and name the door type.
  owner: SA is accountable; SE does the work
  artifact: EWP and design document
  gate: The engineering manager receives a reviewed EWP with named dependencies
  link: 00-delivery-workflow/ewp-engineering-work-plan.md
stage: ROM estimate
  lane: SE
  icon: estimate
  purpose: Produce the estimate with the SA and update it when a trigger fires.
  owner: SE is accountable; SA does the work
  artifact: ROM estimate
  link: 00-delivery-workflow/design-documents-and-rom-estimates.md
stage: Capability work items and build gates
  lane: Engineering manager
  icon: build
  purpose: Own team capacity and the commitment while engineers slice, build and test.
  owner: Engineering manager is accountable; engineers do the work
  artifact: Work items and linked evidence
  link: 00-delivery-workflow/build-and-quality-gates.md
stage: Validation
  lane: SRE
  icon: test
  purpose: Review operational readiness and own the readiness review.
  owner: SRE is accountable; engineering manager, TPM and engineers do the work
  artifact: Linked evidence and readiness review
  gate: The SRE receives linked evidence from build
  link: 00-delivery-workflow/validation-and-launch-readiness.md
stage: Launch decision
  lane: Go-live decider (TBD)
  icon: launch
  purpose: Decide on evidence whether to go live.
  owner: TBD: confirm with the Program team and engineering leads
  artifact: Decision record on the launch checklist
  gate: The decider receives the launch checklist
  link: 00-delivery-workflow/validation-and-launch-readiness.md
stage: Post-launch review
  lane: Engineering manager
  icon: learn
  purpose: Learn from the launch and write actions with owners and dates.
  owner: Engineering manager is accountable; TPM, SRE and engineers do the work
  artifact: Review record
  link: 00-delivery-workflow/workflow-metrics.md
```

Each handoff is a record, not a conversation, so put the link in the tracker.

## Worked example

A new EWR needs a change to data that other teams read. The SA marks a one-way door and brings in a Bar Raiser. The SE builds the ROM with the SA. The EM sees that the quarter is full and asks the TPM to move another item to next quarter. The TPM logs the move as a risk with a note. The SRE joins the plan review and asks for rollback steps in the design. When validation comes, the SRE already knows the change and the review takes a day, not a week.

## Try it

1. Choose one EWR in flight.
2. Write the name of each role-holder next to each applicable stage.
3. Mark every blank. Ask the TPM to fill them in this week.

## Anti-patterns

> **Anti-pattern:** Everyone is consulted, nobody is accountable, and the decision is made in a corridor.

- Role names used as job titles with no clear duties.
- SA and SE working in separate rooms and merging at the end.
- SRE brought in on the day before launch.
- An EM committing the team without asking the engineers.
- The Program team accepting the outcome without seeing a demo.

## Review questions

- Who is accountable at this stage, and do they know it?
- Which decision on this table is still TBD, and who will settle it?
- Who covers when the owner is away?
- Which handoff most often loses information?
- Does anyone hold two accountable roles that conflict?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [EWP: Engineering Work Plan](ewp-engineering-work-plan.md)
- [Validation and Launch Readiness](validation-and-launch-readiness.md)
- [Workflow Glossary](workflow-glossary.md)
- [Bar Raising](../06-architecture-governance/bar-raising.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
