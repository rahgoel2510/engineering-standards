---
title: Leaders in 5 Minutes
labels: leaders, overview, decisions
status: draft
owner: TBD
---

This page is for leaders who have five minutes. It says why we are changing how we work, what we need from you, what could go wrong, and how we will know it is working. Nothing here invents a budget, a date or a headcount. Where a decision is open, it says **Decision needed**.

> **Tenet:** Leaders set direction and remove blockers. The handbook makes the path clear enough to follow.

## In 60 seconds

- **Why it matters:** Two big changes land on a quarterly flow. While decisions have no owner or date, teams wait.
- **What you do:**
    1. Read the quarter in one picture.
    2. Take each open "Decision needed" row and name an owner and a date.
    3. Review the risks and who owns each mitigation.
    4. Pick the success measures you will watch.
- **Start with:** [Delivery Workflow overview](00-delivery-workflow/_index.md) - the flow these decisions sit on.

## Why we are doing this

Two shifts are happening together.

1. **Azure to AWS.** The organisation is moving workloads from Azure to AWS. Each move needs a landing zone, a plan and a safe cutover.
2. **AI-first engineering.** We are adopting Kiro, a spec-driven AI tool, alongside GitHub Copilot, which is already in use. People still decide. AI drafts.

Both land on a delivery flow that already runs by quarter. This handbook makes that flow explicit, so the changes do not add confusion.

## The quarter in one picture

Mechanics are **to confirm**. The wording below is as stated by the organisation.

The timeline below shows the three quarters that overlap for engineering in CY26 Q4, as stated by the organisation, where PI means program increment.

```timeline
title: What engineering does in CY26 Q4
caption: In CY26 Q4, engineering validates CY26 Q3 work, builds CY27 Q1 work and plans the quarter after. Safe agile: build in one quarter, prove in the next. Details to confirm.
now: CY26 Q4
quarter: CY26 Q3 | Validate | Built by engineering and made ready for launch, which is the validation done in CY26 Q4.
quarter: CY26 Q4 | Now | Engineering validates CY26 Q3 work, builds CY27 Q1 work and takes part in PI planning.
quarter: CY27 Q1 | Build | The engineering work for the next quarter is built now.
marker: CY26 Q4 | PI planning | Agree scope for the quarter after.
```

The mechanics are still to confirm with the organisation.

## The ask: decisions needed

| Decision | Why it matters | Owner | Date |
|----------|----------------|-------|------|
| **Decision needed:** Who decides go-live for a launch | The deciding role is open in [Validation and Launch Readiness](00-delivery-workflow/validation-and-launch-readiness.md) | TBD | TBD |
| **Decision needed:** The real name and owner of the capability (UMB or another) | Work items hang off it | TBD | TBD |
| **Decision needed:** Fast lane limits per team | Stops small work becoming a loophole; see [Fast Lane](00-delivery-workflow/fast-lane-hotfix-and-small-changes.md) | TBD | TBD |
| **Decision needed:** Which teams pilot Kiro specs first | Pilots need a bounded scope; see [AI-First Adoption Roadmap](07-ai-engineering/ai-first-adoption-roadmap.md) | TBD | TBD |
| **Decision needed:** Which workloads move to AWS first | Sets the migration waves; see [Migration Strategy and Waves](11-azure-to-aws-migration/migration-strategy-and-waves.md) | TBD | TBD |
| **Decision needed:** Validation timing and capacity share | The quarter overlap is to confirm | TBD | TBD |

Budget and headcount are not part of this page. They are TBD and belong to the owners above.

## Risks and mitigations

| Risk | Mitigation |
|------|------------|
| Teams carry three streams at once and overload | Capacity is stated at PI planning, after validation work; see [Quarterly Cadence](00-delivery-workflow/quarterly-cadence-and-pi-planning.md) |
| The flow feels slow, so people bypass it | A defined [fast lane](00-delivery-workflow/fast-lane-hotfix-and-small-changes.md) with counts and a review |
| AI-written code ships without enough checks | Same gates for all code; a person approves specs; see [AI Adoption Policy](07-ai-engineering/ai-adoption-policy.md) |
| Migration and feature work compete for people | Migration shows up in the EWP as a dependency; see [Migration Governance and Reporting](11-azure-to-aws-migration/migration-governance-and-reporting.md) |
| Estimates are read as promises | Ranges with assumptions; see [Design Documents and ROM Estimates](00-delivery-workflow/design-documents-and-rom-estimates.md) |
| Standards are written but not used | Each standard names its check; adoption is tracked |

## What success looks like

All measures below are illustrative. Targets are TBD until a baseline exists. Reported by team, never by person.

| Measure | What it shows | Where defined |
|---------|---------------|---------------|
| Carry-over rate | Do we finish what we plan | [Workflow Metrics](00-delivery-workflow/workflow-metrics.md) |
| ROM accuracy | Are estimates honest | [Workflow Metrics](00-delivery-workflow/workflow-metrics.md) |
| Validation first-pass rate | Is build quality good | [Workflow Metrics](00-delivery-workflow/workflow-metrics.md) |
| Change failure rate and lead time | Is delivery fast and safe | [DORA Metrics Explained](08-operating-rhythm-and-metrics/dora-metrics-explained.md) |
| Teams using spec-driven work | Is AI adoption real | [Standards Adoption Tracking](08-operating-rhythm-and-metrics/standards-adoption-tracking.md) |

A good sign: every engineer, from a new graduate to a veteran, can say what stage a request is in and who owns it. See [Team Scorecard](08-operating-rhythm-and-metrics/team-scorecard.md).

## Five pages to read

1. [Delivery Workflow: From PI to Production](00-delivery-workflow/_index.md)
2. [One EWR, Start to Finish](00-delivery-workflow/one-ewr-start-to-finish.md)
3. [Azure to AWS Migration](11-azure-to-aws-migration/_index.md)
4. [AI-First Across the Delivery Workflow](07-ai-engineering/ai-first-across-the-delivery-workflow.md)
5. [Workflow Metrics](00-delivery-workflow/workflow-metrics.md)

## Anti-patterns

> **Anti-pattern:** Asking for a single date from a ROM range.

- Using the metrics to rank people.
- Approving AI adoption with no named owner.

## Related pages

- [Engineering Handbook](_index.md)
- [Engineering Tenets](engineering-tenets.md)
- [Roles and Responsibilities](00-delivery-workflow/roles-and-responsibilities.md)
