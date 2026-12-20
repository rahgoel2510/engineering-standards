---
title: Validation and Launch Readiness
labels: delivery-workflow, validation, launch
order: 8
status: draft
owner: TBD
---

Work built in one quarter is proven in the next. This page describes that second step. In CY26 Q4, the build from CY26 Q3 is validated and made ready for launch. Validation collects test evidence, runs a production readiness review, plans a staged rollout with a rollback, and ends in a go-live decision. After launch, the team looks back and learns.

> **Tenet:** Launch is a decision backed by evidence, not a date on a calendar.

## In 60 seconds

- **Why it matters:** A defect found in validation costs a conversation. Found live, it costs an incident and a rollback at the busiest hour.
- **What you do:**
    1. Write a validation plan listing the work items and evidence needed.
    2. Collect test, scan and performance evidence from build.
    3. Hold a production readiness review before launch.
    4. Plan a staged rollout with stop conditions, and try the rollback.
    5. Record who made the go-live decision, then hold a post-launch review.
- **Start with:** [ORR Template](../09-templates/orr-template.md) to run the production readiness review.

## Why this matters

A team builds a change in CY26 Q3. It passes tests on a quiet test system. In CY26 Q4, validation puts it under production-like load. A slow query appears. The team fixes it in a week, before any customer sees it. The same defect, found live, would have meant an incident and a rollback at the busiest hour.

This is why the safe agile way separates building from proving. The gap is a feature, not a delay.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every build from the previous quarter has a validation plan with an owner, listing the work items and the evidence needed. | Validation plan section of the PI plan |
| Must | Validation evidence includes test results that map to acceptance criteria, security scan results and performance results where the change affects load. | Evidence links on the launch checklist |
| Must | A production readiness review is held and recorded before launch, using the [ORR Template](../09-templates/orr-template.md) or a lighter form approved by SRE. | ORR record linked on the launch checklist |
| Must | Every launch has a staged rollout plan with stages, bake times and stop conditions. | Rollout plan field; pipeline stage configuration |
| Must | Every launch has a rollback plan that has been tried in a non-production environment. | Rollback test record on the launch checklist |
| Must | Every launch has a launch checklist, completed and linked before the go-live decision. | Launch checklist record |
| Must | The go-live decision is recorded: who decided, when, with which evidence and which open risks. The deciding role is TBD: confirm with the Program team and the engineering leads. | Decision record on the launch checklist |
| Must | A post-launch review is held after each launch, with actions owned and dated. | Review record; action items in the tracker |
| Should | Defects found in validation are recorded with their cause so planning can improve. | Defect cause field; quarterly roll-up |

## What validation proves

Validation answers four questions.

1. Does it do what the EWR asked for? Check acceptance criteria.
2. Is it safe? Check security results and failure behaviour.
3. Can we run it? Check monitoring, runbooks and on-call readiness.
4. Can we undo it? Check the rollback.

Validation runs through six stages, from collecting the build evidence to a go-live decision and a review after launch. Click a stage for its details.

```flow
title: Validation to launch
caption: Any failed check sends the work back to its owner with a reason.
lanes: Engineering | DevOps and SRE
stage: Collect
  lane: Engineering
  icon: doc
  purpose: Gather the evidence saved during build.
  owner: Validation owner
  artifact: Evidence links
  gate: Missing evidence sends the work item back to its owner
  link: 00-delivery-workflow/build-and-quality-gates.md
stage: Prove
  lane: Engineering
  icon: test
  purpose: Test in a production-like place and check the four questions: does it do the job, is it safe, can we run it, can we undo it.
  owner: Validation owner
  artifact: Test, scan and performance results
  gate: Results map to acceptance criteria
stage: Review
  lane: DevOps and SRE
  icon: review
  purpose: Hold the production readiness review.
  owner: SRE
  artifact: ORR record
  gate: Review recorded before launch
stage: Rollout
  lane: DevOps and SRE
  icon: cloud
  purpose: Plan a staged release with bake times and stop conditions, and try the rollback outside production.
  owner: SRE and engineers
  artifact: Rollout plan and rollback test record
  gate: Rollback tried and timed
stage: Decide
  lane: DevOps and SRE
  icon: flag
  purpose: Make a yes, a no or a yes with conditions, on evidence.
  owner: Deciding role is TBD
  artifact: Completed launch checklist and decision record
  gate: Decision recorded with who, when, evidence and open risks
stage: Learn
  lane: Engineering
  icon: learn
  purpose: Hold a blameless post-launch review with owned, dated actions.
  owner: Engineering manager is accountable
  artifact: Review record and actions
  gate: Actions owned and dated
  link: 00-delivery-workflow/workflow-metrics.md
```

The sections below cover the evidence, the readiness review, the rollout and the decision in turn.

## Test evidence

Start from the evidence saved during build. See [Build and Quality Gates](build-and-quality-gates.md).

| Evidence | What it shows |
|----------|---------------|
| Test report mapped to acceptance criteria | The change meets its goal |
| Scan reports | No critical known flaws |
| Performance test results | The change holds under expected load. See [Performance and Load Testing](../03-scaling-and-reliability/performance-and-load-testing.md). |
| Failure test or game day notes | The system behaves under faults |
| Demo notes from the Program team | The requester agrees the outcome is right |

If evidence is missing, the work item goes back to its owner. Do not rebuild evidence from memory.

## Production readiness review

A production readiness review checks that the team can run what it built. Use the [Production Readiness Review](../01-engineering-practices/production-readiness-review.md) page and the [ORR Template](../09-templates/orr-template.md). It looks at monitoring, alarms, on-call, runbooks, capacity and dependencies.

Small changes may use a lighter form. SRE decides what counts as small. The cut-off is TBD. See [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md) for the support side.

## Staged rollout and rollback

Release to a small share of users first. Watch. Then widen. The stages and bake times are set in [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md). The rollout plan names:

- The stages, for example a small slice, then a region, then everyone.
- How long to watch at each stage.
- The stop conditions: which signals make you pause or roll back.
- Who watches and who can stop.

The rollback plan says how to return to the previous version, how long it takes and what data is affected. Try it before launch. A rollback never tried is a hope.

For features that cannot be rolled back, such as a data format change, treat them as one-way doors. They need the deeper review in [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Launch checklist

| Item | Done when |
|------|-----------|
| Trace | EWR to release is complete |
| Evidence | Links for tests, scans and performance |
| Readiness | ORR recorded |
| Rollout | Plan with stages and stop conditions |
| Rollback | Tried and timed |
| Monitoring | Alarms and dashboards live |
| On-call | Team knows the change and the runbook |
| Communication | Program team and affected teams told |
| Open risks | Listed with owners |
| Decision | Recorded with name and date |

## Go-live decision

The decision is a yes, a no or a yes with conditions. It is made on evidence. Record who made it. Anyone who sees a stop condition can call a pause. The exact approval chain is TBD.

If the answer is no, record why and what must change. Work moves to the next quarter's validation or back to build. See [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md) for how carry-over is handled.

## Post-launch review

Hold it within a short time after launch. A week or two is an illustrative default. Ask:

- Did it meet the outcome in the EWR?
- What did the rollout show us?
- What defects escaped, and where could we have caught them?
- What will we change in planning, design or gates?

Keep it blameless. Write actions with owners and dates. For incidents, use the [COE Template](../09-templates/coe-template.md). Feed the results into [Workflow Metrics](workflow-metrics.md).

## Worked example

The export built in CY26 Q3 enters validation in CY26 Q4. The team collects test reports and scans. A performance test shows the nightly job takes twice as long as planned. The team fixes an index and reruns it. The ORR notes a missing alarm for job failure. It is added. The rollout plan is two stages: internal users first, all users after a week. Rollback was tried in pre-production and took ten minutes. The go-live decision is recorded with two open risks and their owners. After launch, the post-launch review notes that the slow query would have been caught earlier with production-like data in build. That action goes into the next planning cycle.

## Try it

1. Choose one change that shipped recently.
2. Fill in the launch checklist above from memory, then from records.
3. Mark every item that you could only fill in from memory.

## Anti-patterns

> **Anti-pattern:** Treating validation as a rubber stamp, because the code was "already tested".

- Launching on a date because it was announced.
- A rollback plan that was never run.
- Skipping the readiness review for "small" changes without a rule.
- Recording the go-live decision in a chat message.
- No post-launch review when launch went well.

## Review questions

- What evidence would make you say no to this launch?
- How long does the rollback take, and who tried it?
- Which stop condition would we see first?
- Who decided, and what did they know?
- What did the last post-launch review change?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [Build and Quality Gates](build-and-quality-gates.md)
- [Quarterly Cadence and PI Planning](quarterly-cadence-and-pi-planning.md)
- [Production Readiness Review](../01-engineering-practices/production-readiness-review.md)
- [ORR Template](../09-templates/orr-template.md)
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
