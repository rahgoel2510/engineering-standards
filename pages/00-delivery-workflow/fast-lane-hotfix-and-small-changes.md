---
title: Fast Lane for Hotfixes and Small Changes
labels: delivery-workflow, hotfix, fast-lane
status: draft
owner: TBD
---

Some reviewers said the full flow reads as slow for a seasoned engineer. They are right for small work. A one-line fix does not need a quarter of planning. This page defines a fast lane that keeps the safety gates and drops the heavy paperwork. All limits are drafts, marked TBD or illustrative, until the owners confirm them.

> **Tenet:** Small work moves fast. Safety checks never move out of the way.

## In 60 seconds

- **Why it matters:** A flow that is too slow gets bypassed. Small fixes then go in with no record and no review.
- **What you do:**
    1. Check that the work is a hotfix, bug, incident follow-up, tiny change or small tech debt.
    2. Keep the pull request review, tests, scans and pipeline.
    3. Skip the EWP and the full design only for work that qualifies.
    4. Book the after-the-fact review for every hotfix.
    5. Raise an EWR for new customer behaviour, one-way doors or work over the size limit.
- **Start with:** [Build and Quality Gates](build-and-quality-gates.md) - the gates the fast lane never skips.

## Why this matters

A fare display shows the wrong rounding on a Friday afternoon. The fix is three lines. Under the full flow the engineer would wait for triage and an EWP. So the fix goes in quietly, off the books. A flow that is too slow gets bypassed, and then there is no trail. A visible fast lane gives speed and a record.

## What qualifies

| Type | Fast lane? | Why |
|------|-----------|-----|
| Hotfix for a live defect | Yes | Customers are affected now |
| Bug fix with a known cause and a small change | Yes | The expected behaviour already exists |
| Incident follow-up with a clear action | Yes | The action came from a review |
| Tiny change (copy, config, a label) | Yes, if reversible | Low risk |
| Tech debt that fits in the size limit | Yes | See [Technical Debt Management](../01-engineering-practices/technical-debt-management.md) |
| New customer-visible behaviour | No: full EWR | The Program team must own the outcome |
| Change to a shared contract or API | No: full EWR and EWP | Other teams depend on it |
| Anything with a one-way door | No: full EWR and EWP | See [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md) |
| Data migration or schema change | No: full EWR and EWP | Hard to undo |
| Work above the size limit | No: full EWR and EWP | Size limit is TBD; an illustrative start is 3 engineer-days |

## Decision tree

```diagram
title: Fast lane or full flow
caption: Ask | Ask | Ask | Ask | Go
stages: Is a customer hurt now ~ yes means hotfix path | Is it a one-way door ~ yes means full EWR | Is it new behaviour ~ yes means full EWR | Is it under the size limit ~ no means full EWR | Fast lane ~ work item, review, gates, evidence
band: When unsure, ask your SA. Doubt moves work to the full flow.
cols: Hotfix path adds after-the-fact review | Fast lane keeps every pipeline gate
```

## The gates a fast lane change still passes

A fast lane change drops the heavy paperwork but still walks through these gates, so the speed comes with a record.

```gates
title: A fast lane change on its way to production
caption: A sample hotfix: every gate stays, and the review after the fact is the one still pending.
gate: Work item | pass | A work item exists, even if it is created after the fix.
gate: Review | pass | A reviewer who is not the author approves, and the approver is never the author.
gate: Tests and scans | pass | The same automated tests and security scans as any other change.
gate: Rollback stated | pass | A hotfix states how to roll it back before it is deployed.
gate: Pipeline deploy | pass | The change goes out through the deployment pipeline.
gate: Review after the fact | pending | Every hotfix gets a short review within a time limit that is TBD.
outcome: The fix is live with a record, and the review after the fact closes the loop.
```

The next block compares the two routes, so you can see what the fast lane gives up.

```compare
title: Full flow or fast lane
caption: The fast lane buys speed for small work, and doubt always moves work back to the full flow.
option: Full flow | Triage, EWP, design and estimate, then build under a capability. | The Program team owns the outcome; Covers new behaviour, shared contracts, one-way doors and data migrations; Leaves a full trace from EWR to release | Reads as slow for small work; A flow that is too slow gets bypassed
option: Fast lane | Keeps the safety gates and drops the heavy paperwork. | Speed with a record; Every pipeline gate still applies; Hotfixes get a review afterwards | Not for one-way doors, shared contracts, data migrations or new customer-visible behaviour; Size limit is TBD, an illustrative start is 3 engineer-days; Cap per team per quarter is TBD
```

Use the fast lane only for work that qualifies, and use the full flow when unsure.

## Minimum evidence for each type

| Type | Minimum evidence |
|------|------------------|
| Hotfix | Work item with the impact, the pull request, test or manual check result, rollback step, and the review record afterwards |
| Bug | Work item, a test that fails before and passes after, pull request review |
| Incident follow-up | Link to the incident review action, pull request, and test or alarm evidence |
| Tiny change | Work item or pull request note, reviewer approval, pipeline pass |
| Tech debt | Work item stating the debt, the outcome and the size, plus pull request and tests |

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every fast lane change has a work item, even when it is created after the fix. | Pull request reference check; see [Capabilities and Work Items](capabilities-and-work-items.md) |
| Must | Every fast lane change passes the same pipeline gates as any other change: reviewer who is not the author, automated tests and security scans. | Pipeline gate and branch protection; see [Build and Quality Gates](build-and-quality-gates.md) |
| Must | A change with a one-way door, a shared contract, a data migration or new customer-visible behaviour is not eligible for the fast lane. | Reviewer checklist item on the pull request |
| Must | Every hotfix has a review after the fact within a time limit. The limit is TBD; an illustrative start is 2 working days. | Hotfix review record in the tracker |
| Must | Every hotfix states how to roll it back before it is deployed. | Rollback field on the work item |
| Should | The approver of a fast lane change is the engineering manager or a named delegate, never the author. For hotfixes, the on-call lead may approve and the engineering manager confirms afterwards. | Approver field on the work item |
| Should | Each team has a cap on fast lane changes per quarter. The cap is TBD. Reaching it prompts a look at whether work is being split to dodge the full flow. | Fast lane count on the team scorecard |
| Should | Fast lane changes that touch a capability are listed in the next PI plan under their capability, so validation can see them. | PI plan section; see [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) |
| Should | Repeated fast lane fixes in one area lead to a proper EWR for the root cause. The repeat count is TBD. | Quarterly review of fast lane items |

## Who approves what

| Case | Approver | After the fact |
|------|----------|----------------|
| Hotfix in an incident | On-call lead, confirmed by the engineering manager | Review within the time limit, with actions |
| Bug, tiny change or tech debt | Engineering manager or named delegate | None beyond normal pull request review |
| Incident follow-up | Owner of the incident review action | Closed on the incident record |

## The after-the-fact review for hotfixes

Hold a short review. Thirty minutes is an illustrative target. Ask:

1. What was wrong and who was affected?
2. Did the fix hold? Was the rollback ready?
3. Why did the defect reach production? Should a gate change?
4. Does the fix need a proper EWR, an ADR or a test added later?

Record the answers on the work item. For serious incidents use the process in [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md).

## Stopping the fast lane becoming a loophole

- **Count it.** Show the fast lane count and the share of all changes on the team scorecard. Read it as a signal for a conversation, not as a target. See [Engineering Metrics Anti-Patterns](../08-operating-rhythm-and-metrics/engineering-metrics-anti-patterns.md).
- **Cap it.** The cap per team per quarter is TBD.
- **Sample it.** Each quarter, the TPM checks a few fast lane items to see whether they should have been full EWRs.
- **No splitting.** Cutting a large request into small pieces to stay under the limit is not allowed. The SA decides when two items are really one.
- **Doubt goes up.** When unsure, use the full flow.

## Where AI helps

Copilot can suggest a patch and a test. Kiro can draft a Bugfix spec (see [Kiro Spec-Driven Development](../07-ai-engineering/kiro-spec-driven-development.md)). Gates stay the same for AI-written code. See [AI-First Across the Delivery Workflow](../07-ai-engineering/ai-first-across-the-delivery-workflow.md).

## Anti-patterns

> **Anti-pattern:** Calling a feature a "small change" to skip the EWP.

- Merging a hotfix with no work item and no review afterwards.
- Never raising the root cause because the quick fix worked.
- Treating the cap as a target to hit.

## Review questions

- Which of our recent changes should have been full EWRs?
- Is anyone approving their own hotfix?
- What did our last hotfix review change?
- How many fast lane items hit the same area this quarter?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [One EWR, Start to Finish](one-ewr-start-to-finish.md)
- [EWR Intake and Triage](ewr-intake-and-triage.md)
- [Roles and Responsibilities](roles-and-responsibilities.md)
