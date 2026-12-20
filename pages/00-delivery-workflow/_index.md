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

```diagram
title: From request to live release
caption: Plan | Plan | Design | Build | Build | Prove | Launch
stages: EWR ~ request from the Program team | Triage ~ is it ready and clear | EWP ~ plan, design, ROM by SA and SE | Capability ~ for example UMB | Work items ~ build, review, test | Validate ~ next quarter | Go live ~ staged, with rollback
band: Standards apply at every stage. Evidence is kept for every exit check.
cols: PI planning sets the quarter | Validation proves last quarter | Launch decision closes the loop
```

Read the flow left to right. Each box has one page in this section.

1. **EWR.** The Program team sends an engineering work item. See [EWR Intake and Triage](ewr-intake-and-triage.md).
2. **EWP.** The EWR is broken into an engineering work plan. SAs and SEs decompose it, write the design document and give a rough estimate. See [EWP: Engineering Work Plan](ewp-engineering-work-plan.md) and [Design Documents and ROM Estimates](design-documents-and-rom-estimates.md).
3. **Capability and work items.** Engineering work starts under a capability. UMB is one. Others work the same way. See [Capabilities and Work Items](capabilities-and-work-items.md).
4. **Build.** Code passes quality gates. See [Build and Quality Gates](build-and-quality-gates.md).
5. **Validate and launch.** A quarter later, the build is proven and released. See [Validation and Launch Readiness](validation-and-launch-readiness.md).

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
