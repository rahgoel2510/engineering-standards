---
title: "Delivery Workflow: From PI to Production"
labels: delivery-workflow, overview, pi-planning
order: 1
status: draft
owner: TBD
---

This section explains how a piece of work travels from a request to a live release at Cubic CTS, and which engineering standard applies at each step. Work arrives as an EWR, becomes an EWP with a design and an estimate, is built under a capability such as UMB, and is validated one quarter later before it goes live. The rest of the handbook says how to do each step well. This section says where each step sits in the flow.

> **Tenet:** Build in one quarter, prove it in the next, then launch. Nothing goes live on hope.

## In 60 seconds

- **Why it matters:** Without one shared flow, each person guesses what "ready" means. Launch day arrives and nobody can say what was proven.
- **What you do:**
    1. Learn the flow: EWR, EWP, capability, work items, validate, launch.
    2. Read the glossary first; it takes five minutes.
    3. Remember each quarter runs three streams: validate, build, plan.
    4. Keep an exit check and its evidence for every stage.
- **Start with:** [Workflow Glossary](workflow-glossary.md) to learn the words before the steps.

## Why this matters

Picture a team in CY26 Q4. Two engineers are finishing code for CY27 Q1. Three others are testing what shipped to staging in CY26 Q3. A program manager is asking for a date on a new request. Without a shared flow, each person guesses what "ready" means. The request is half-understood, the estimate is a hunch, and the test evidence is a chat message. Launch day arrives and nobody can say what was proven.

A shared flow fixes this. Everyone uses the same words. Every handoff has a short checklist. A launch decision can be traced back to the request that started it.

This section is a draft. Details marked TBD are not yet confirmed. See the [workflow glossary](workflow-glossary.md) for the list.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every unit of engineering work is traceable from its EWR to its EWP, its capability, its work items, its pull requests and its release. | Traceability check in the launch checklist; sampled each quarter |
| Must | Every quarter plan names three streams: validation of last quarter's build, build of next quarter's scope, and the PI planning for the quarter. | PI planning output template has all three sections |
| Must | Each stage in this section has an entry check and an exit check, and work does not move on until the exit check is recorded. | Stage checklist fields in the work tracker (tool TBD) |
| Should | Each stage has a named role who owns its exit check. | Roles table in [Roles and Responsibilities](roles-and-responsibilities.md); reviewed at PI planning |
| Should | Teams review the workflow metrics in [Workflow Metrics](workflow-metrics.md) at least once per quarter. | Metrics slide in the PI planning pack |

## The flow end to end

PI (program increment) planning opens every quarter, and each later stage hands work to the next, from the Program team through solution architects (SA), engineering, and site reliability engineering (SRE) to launch. The flow below shows the whole path with its owners, artifacts and gates; click a stage for details.

```flow
title: From request to live release
caption: Follow one piece of work from PI planning to launch; each stage names its owner, artifact and gate.
lanes: Program team | Systems engineers and solution architects | Engineering | DevOps and SRE | Architecture Committee
stage: PI planning
  lane: Program team
  icon: flag
  purpose: Each quarter starts with PI planning, where scope, capacity and risks are agreed.
  owner: TPM runs it; engineering manager states capacity; Program team brings ranked requests
  artifact: PI plan with three streams
  gate: Committed work does not exceed stated capacity
  link: 00-delivery-workflow/quarterly-cadence-and-pi-planning.md
  detail: In a quarter the team validates last quarter's build, builds next quarter's scope and holds PI planning.
stage: EWR intake
  lane: Program team
  icon: inbox
  purpose: The Program team sends an EWR and an SA checks it against the definition of ready.
  owner: Program team owner writes; SA triages
  artifact: Triaged EWR with a priority and a door flag
  gate: Definition of ready, seven checks
  link: 00-delivery-workflow/ewr-intake-and-triage.md
  detail: Triage records one outcome: accept, return with questions, defer or decline.
stage: EWP
  lane: Systems engineers and solution architects
  icon: plan
  purpose: Each accepted EWR is broken into one engineering work plan.
  owner: SA owns the plan; SE co-owns it
  artifact: The EWP with a recorded plan review
  gate: Plan review held and recorded before any work item exists
  link: 00-delivery-workflow/ewp-engineering-work-plan.md
stage: Decomposition and design
  lane: Systems engineers and solution architects
  icon: design
  purpose: Split the work into parts a team can build in a quarter and write the design document.
  owner: SA writes; SE contributes
  artifact: Design document linked from the EWP
  gate: Minimum sections present, door classification stated
  link: 00-delivery-workflow/design-documents-and-rom-estimates.md
stage: Architecture review
  lane: Architecture Committee
  icon: review
  purpose: A design with a one-way door goes to the Architecture Committee before build starts.
  owner: Architecture Committee
  artifact: ARC review record
  gate: One-way door reviewed before build
  link: 08-operating-rhythm-and-metrics/architecture-committee.md
  detail: Designs without a one-way door skip this stage. A Bar Raiser or a peer review covers them instead.
stage: ROM estimate
  lane: Systems engineers and solution architects
  icon: estimate
  purpose: Give a rough-order-of-magnitude range with low, expected and high values, never a single date.
  owner: SE sizes; SA reviews; TPM records
  artifact: Range with assumptions, confidence and re-estimate triggers
  gate: A range, not a date
  link: 00-delivery-workflow/design-documents-and-rom-estimates.md
stage: Work items under a capability
  lane: Engineering
  icon: tasks
  purpose: Work starts under a capability, cut into small work items with acceptance criteria written first.
  owner: SE and engineers create the items; TPM checks traceability
  artifact: Work items linked to the capability and the EWP
  gate: Acceptance criteria before work starts
  link: 00-delivery-workflow/capabilities-and-work-items.md
stage: Build with AI tools
  lane: Engineering
  icon: ai
  purpose: Engineers build next quarter's scope, using AWS Kiro and GitHub Copilot under the AI rules.
  owner: Engineers
  artifact: Approved spec and pull request
  gate: A named person approves requirements and design before tasks run
  link: 07-ai-engineering/ai-first-across-the-delivery-workflow.md
stage: Quality gates
  lane: Engineering
  icon: shield
  purpose: Every change passes review, tests, security scans and the deployment pipeline.
  owner: Engineers; engineering manager is accountable
  artifact: Evidence links on the work item and the release
  gate: All gates pass and the evidence is saved
  link: 00-delivery-workflow/build-and-quality-gates.md
stage: Validation of last quarter's work
  lane: DevOps and SRE
  icon: test
  purpose: Prove the previous quarter's build with test, scan and performance evidence and a readiness review.
  owner: SRE is accountable; engineers and the validation owner collect evidence
  artifact: Validation evidence and a completed launch checklist
  gate: Production readiness review recorded
  link: 00-delivery-workflow/validation-and-launch-readiness.md
stage: Launch and operate
  lane: DevOps and SRE
  icon: launch
  purpose: Roll out in stages with a rollback that was tried, record the go-live decision, then review after launch.
  owner: SRE; the deciding role is TBD
  artifact: Go-live decision record and post-launch review
  gate: Rollback tried and decision recorded
  link: 00-delivery-workflow/validation-and-launch-readiness.md
```

The calendar that holds all of this is in [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md).

## What happens in one quarter

Take CY26 Q4 as the example. The quarter name means calendar year 26, quarter 4.

```diagram
title: Three streams in CY26 Q4
caption: Prove | Build | Plan
stages: Validate CY26 Q3 build ~ test evidence, readiness, launch | Build CY27 Q1 scope ~ design, code, review | PI planning ~ scope, capacity, risks
band: Same teams, three streams, one capacity budget
```

This is the safe agile way. Work is built in one quarter and proven in the next. A defect found in validation costs a conversation. A defect found in production costs a customer.

## The roles

| Role | In plain words |
|------|----------------|
| Program team | Sends EWRs and owns the priority of requests |
| SA | Decomposes the requirement and shapes the design |
| SE | Works with the SA on the design and the estimate |
| Engineering manager | Owns capacity and commitments |
| TPM | Keeps the plan, the dates and the dependencies visible |
| SRE | Owns production readiness and rollout safety |
| Engineers | Build, test and operate the change |

The long expansions of SA, SE, EWR and TPM are TBD in some cases. See the [glossary](workflow-glossary.md). Full duties are in [Roles and Responsibilities](roles-and-responsibilities.md).

## Reading order

1. [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md)
2. [EWR Intake and Triage](ewr-intake-and-triage.md)
3. [EWP: Engineering Work Plan](ewp-engineering-work-plan.md)
4. [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md)
5. [Capabilities and Work Items](capabilities-and-work-items.md)
6. [Build and Quality Gates](build-and-quality-gates.md)
7. [Validation and Launch Readiness](validation-and-launch-readiness.md)
8. [Roles and Responsibilities](roles-and-responsibilities.md)
9. [Workflow Metrics](workflow-metrics.md)
10. [Workflow Glossary](workflow-glossary.md)
11. [One EWR, Start to Finish](one-ewr-start-to-finish.md): a worked story of one made-up request
12. [Fast Lane for Hotfixes and Small Changes](fast-lane-hotfix-and-small-changes.md): when the full flow is too heavy

New to the handbook? Read the glossary first. It takes five minutes.

## Where each stage's standards live

| Stage | This section | Existing handbook pages that hold the standards |
|-------|--------------|--------------------------------------------------|
| Quarter planning | [Quarterly Cadence](quarterly-cadence-and-pi-planning.md) | [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md), [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md) |
| EWR intake | [EWR Intake](ewr-intake-and-triage.md) | [Requirements and Estimation](../02-system-design/requirements-and-estimation.md), [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md) |
| EWP | [EWP](ewp-engineering-work-plan.md) | [Design Review Process](../06-architecture-governance/design-review-process.md), [Service Boundaries](../02-system-design/service-boundaries-and-domain-design.md) |
| Design and ROM | [Design and ROM](design-documents-and-rom-estimates.md) | [Design Document Template](../09-templates/design-document-template.md), [Bar Raising](../06-architecture-governance/bar-raising.md), [ADR Log](../06-architecture-governance/adr-log.md) |
| Capability and work items | [Capabilities](capabilities-and-work-items.md) | [Documentation Standards](../01-engineering-practices/documentation-standards.md), [Technical Debt Management](../01-engineering-practices/technical-debt-management.md) |
| Build | [Build Gates](build-and-quality-gates.md) | [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md), [Testing Strategy](../01-engineering-practices/testing-strategy.md), [CI/CD](../01-engineering-practices/ci-cd-and-deployment-safety.md), [Security Engineering](../01-engineering-practices/security-engineering.md), [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) |
| Validate and launch | [Validation and Launch](validation-and-launch-readiness.md) | [Production Readiness Review](../01-engineering-practices/production-readiness-review.md), [ORR Template](../09-templates/orr-template.md), [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md) |
| Review and learn | [Workflow Metrics](workflow-metrics.md) | [DORA Metrics Explained](../08-operating-rhythm-and-metrics/dora-metrics-explained.md), [Metric Definitions](../08-operating-rhythm-and-metrics/metric-definitions.md) |

## AI and cloud direction

Two company goals shape this flow. The first is the move from Azure to AWS. The second is an AI-first way of working with AWS Kiro, alongside GitHub Copilot, which is also in use today.

- Plan new work for AWS. Use the [Migration Playbook](../06-architecture-governance/migration-playbook.md) when an EWR touches an Azure workload.
- Use AI inside each stage, under the rules in [AI-SDLC](../07-ai-engineering/ai-sdlc.md) and the [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md).
- A person still owns every decision and every exit check. AI drafts. People sign.

## Try it

1. Pick one request your team finished last quarter.
2. Write its path: EWR, EWP, capability, work items, pull requests, release.
3. Mark every link in the path that you could not find in five minutes. Those are your gaps.

## Anti-patterns

> **Anti-pattern:** Starting to build before the EWP exists, then writing the design afterwards to match the code.

- Treating the quarter name as a label only, with no three-stream plan behind it.
- Skipping validation because the build "looked fine".
- Using different words for the same stage in different teams.
- Recording exit checks in chat instead of the tracker.

## Review questions

- Which of the three streams is under-staffed this quarter?
- Can we trace last quarter's launch back to its EWR?
- Which stage has no named owner?
- What evidence would convince a stranger that this release is safe?

## Related pages

- [Engineering Tenets](../engineering-tenets.md)
- [Engineering Practices](../01-engineering-practices/_index.md)
- [AI Engineering](../07-ai-engineering/_index.md)
- [Architecture Governance and Bar Raising](../06-architecture-governance/_index.md)
- [Operating Rhythm and Team Metrics](../08-operating-rhythm-and-metrics/_index.md)
