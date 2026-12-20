---
title: Design Review Process
labels: governance, design-review, arc
status: draft
owner: TBD
---

Design review is where a written narrative meets people who will challenge it before the organization commits time, money and customer trust. At Cubic the Architecture Committee (ARC) meets bi-weekly, reads each design silently at the start of the meeting, and then discusses it. This page defines when a review is required, who plays which role, the timeline from submission to decision, how feedback is recorded, the possible outcomes, ARC service levels and how disagreements escalate.

> **Tenet:** Writing is thinking. A design that cannot be explained in a clear narrative is not ready to be built, and a meeting that starts with a slide deck is a meeting that starts with a performance.

## In 60 seconds

- **Why it matters:** A slide deck hides missing failure modes. The team builds for a quarter, then finds nobody can say how it fails.
- **What you do:**
    1. Set the review level; R1 and R2 changes need review before build starts.
    2. Submit a written narrative of at most 6 pages, 5 business days ahead.
    3. Open the meeting with at least 15 minutes of silent reading.
    4. Record one outcome, with an owner for each condition.
    5. Link your ADRs (Architecture Decision Records) within 5 business days.
- **Start with:** [Template: Design Document (Narrative)](../09-templates/design-document-template.md), to draft your submission.

## Why this matters

A team spends a quarter building a cross-region replication layer. In the launch readiness review, a senior engineer asks how it behaves when the primary region is partially degraded rather than down. Nobody has an answer, because the design was shared as a 30-slide deck, presented in 20 minutes, and approved by the people who liked the presenter. A written narrative forces the failure-mode section to exist, and silent reading forces every reviewer to engage with it before anyone is influenced by the author's delivery.

Review is also a cost. A process that adds three weeks to every change is worse than none. The review level model below puts review effort where the cost of error is high.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | A design review is required for every R1 and R2 change as defined in the review level table below, before implementation of the affected component begins. | Review gate in project intake; ARC register compared with delivery tracker quarterly |
| Must | Designs are submitted as a written narrative using the [Design Document template](../09-templates/design-document-template.md), at most 6 pages excluding appendices. | Intake checklist; ARC secretary rejects slide-only submissions |
| Must | Designs are submitted at least 5 business days before the ARC meeting at which they will be reviewed. | Submission timestamp in review register |
| Must | Every review meeting begins with a silent read of at least 15 minutes; no presentation precedes it. | Meeting agenda template; Bar Raiser attendance note |
| Must | Every review ends with one recorded outcome (approved, approved with conditions, deferred, rejected) and an owner for each condition. | Review register field; outcome note published within 2 business days |
| Must | The ARC gives written feedback within 3 business days of a complete submission (TBD, to confirm). An R1 decision is made at the first ARC meeting that is at least 5 business days after the complete submission; an R2 decision is made asynchronously within 5 business days. Because the ARC meets about every two weeks, an R1 submission that misses the deadline waits for the following meeting, so elapsed time is 5 to 15 business days. | ARC SLA dashboard |
| Must | A Bar Raiser who is independent of the owning team participates in every R1 review (the rule is owned by [Bar Raising](bar-raising.md)). | Review register "Bar Raiser" field |
| Should | All feedback is written into the design document's comment thread or the review record, and each item is resolved, accepted or declined with a reason. | Comment-resolution count at decision time |
| Must | Approved designs link their ADR(s) from the [ADR Log](adr-log.md) within 5 business days of decision. | ADR log completeness check, monthly |
| Should | Approved designs are re-reviewed if the scope, key assumptions or one-way decisions change materially (see "When a design must return"). | Change-control note in the design; Bar Raiser audit |

## How it works

### When a review is required, by review level

This page owns the **review level**: how deep a design review goes, written R0 to R3. Older pages and other sections call the same scale "Tier 0 to 3". It is not the **service tier** (how critical a running service is, scale 0 to 3), which is owned by [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md). Other scales in this handbook have their own labels: maturity stages M1 to M3 and autonomy levels A1 to A3 (see [AI SDLC](../07-ai-engineering/ai-sdlc.md) and [AI Agent Operating Model](../07-ai-engineering/ai-agent-operating-model.md)), and approval paths P0 to P3 (see [Agent and Tool Guardrails](../07-ai-engineering/agent-and-tool-guardrails.md)).

The review level is set by the author using the rubric in [One-Way and Two-Way Doors](one-way-and-two-way-doors.md), confirmed by the ARC secretary at intake.

| Review level | Typical trigger | Review type | Reviewers | Decision time |
|------|-----------------|-------------|-----------|---------------|
| R1 | One-way door; new system of record; public API or contract; new trust boundary or data class; spend above TBD; cross-organization impact; adoption of a "Hold" or unlisted technology | Full ARC review with silent read | ARC members, Bar Raiser, security, relevant domain owners | First ARC meeting 5 or more business days after submission |
| R2 | Two-way with one-way component; new service in an existing pattern; significant change to a system that had an R1 review; touches 2 to 3 teams | Asynchronous ARC review (written comments), meeting if unresolved | Two ARC members, Bar Raiser optional, security if data-related | 5 business days |
| R3 | Two-way, single team, no data or contract impact | Peer review inside the team; lightweight ADR | Team lead and one senior peer | 2 business days |
| R0 | Trivial, config, refactor within boundaries | Normal code review | Code reviewers | n/a |

Production Readiness Reviews and Correction of Errors reviews are separate and follow [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md) and [Bar Raising](bar-raising.md).

### Roles

| Role | Responsibility | Not responsible for |
|------|----------------|---------------------|
| Author / owner | Writes the narrative, classifies the review level, answers questions, owns follow-ups | Choosing reviewers |
| Sponsor | Senior engineer or manager accountable for the outcome; resolves conflicts inside the owning organization | Writing the document |
| ARC chair (TBD) | Runs the meeting, enforces silent read and time boxes, calls the decision | Having the deciding technical opinion |
| ARC member | Reads, comments, votes on outcome | Redesigning the solution in the meeting |
| Bar Raiser | Applies the bar independently, scores the rubric, may call for more evidence | Owning the design or being on the team |
| Domain reviewer (security, data, SRE, cost) | Reviews specific concerns and signs off in their area | General approval |
| ARC secretary (TBD) | Intake, scheduling, register, decision notes, SLA tracking | Technical judgment |

### Timeline from submission to decision

```text
T-10  Author drafts; early feedback from peers and sponsor (optional "pre-read")
T-5   Submission deadline (complete narrative + review level + door classification)
T-5   Secretary checks completeness within 1 business day; incomplete = returned
T-4   Reviewers assigned; Bar Raiser assigned for R1
T-4..T-1  Async comments permitted (reviewers may comment before the meeting)
T0    ARC meeting: silent read, discussion, outcome
T+2   Decision note published (outcome, conditions, owners, dissent)
T+5   ADR(s) filed; conditions tracked in the register
T+10  Next ARC meeting after T0: where a design that missed T-5, or was deferred, is heard
```

T0 is the next bi-weekly meeting at least 5 business days after submission. If it misses T-5, the design waits for the following meeting unless the chair grants an expedite (see SLA).

### The silent-read meeting format

The format is 60 minutes for up to two R1 designs, or 30 minutes per design when only one is on the agenda.

| Minutes | Activity | Rule |
|---------|----------|------|
| 0 to 2 | Chair opens; states classification, review level, and outcome options | No author summary |
| 2 to 22 | Silent read of the narrative | Cameras and chat off; reviewers write comments in the document as they read |
| 22 to 27 | Reviewers read each other's comments | Each reviewer picks their top two concerns |
| 27 to 50 | Discussion, taken concern by concern | Author answers; chair time-boxes each concern to 5 minutes |
| 50 to 57 | Bar Raiser summary against the rubric | Scores read aloud |
| 57 to 60 | Outcome called; conditions and owners named | Dissent recorded verbatim |

Rules of the room:

- Pre-reads do not substitute for the silent read; everyone reads in the room, so everyone has the same context.
- The author does not present slides. Short clarifying answers only.
- Discuss the document, not the person. Phrase concerns as questions or as written risks.
- If a concern needs more than 5 minutes, it becomes a condition or a deferral, not an extended debate.

### How feedback is recorded

1. All comments are made inline in the document (Confluence inline comments or the document tool of record, TBD).
2. Each comment gets a status: **Resolved** (changed), **Accepted** (will change, tracked as a condition), **Declined** (with a reason), or **Noted** (informational).
3. The secretary extracts a decision note with sections: outcome, conditions with owners and dates, declined feedback with reasons, dissent, revisit trigger, rubric scores.
4. The note is linked from the design and the ADR and posted in the ARC channel (TBD).

### Decision outcomes

| Outcome | Meaning | Next step |
|---------|---------|-----------|
| Approved | Proceed as written | File ADR; start build |
| Approved with conditions | Proceed; listed conditions must be met by dates | Owner tracks; Bar Raiser verifies before launch |
| Deferred | Not enough information to decide | Author returns with named evidence, usually within 2 to 4 weeks |
| Rejected | Design does not meet the bar or is the wrong approach | Author may resubmit with a materially different design; rationale recorded |
| Withdrawn | Author pulls the design | Reason recorded in register |

### SLA for the ARC

| Commitment | Target | Measure |
|------------|--------|---------|
| Completeness check | 1 business day | Intake timestamp to response |
| Written feedback on a complete submission | 3 business days (TBD, to confirm) | Register |
| R1 decision | First ARC meeting at least 5 business days after complete submission; 5 to 15 business days elapsed with a bi-weekly meeting | Register |
| R2 decision | 5 business days (asynchronous) | Register |
| Decision note publication | 2 business days after meeting | Register |
| Expedited review | 3 business days when the chair accepts a documented business reason | Chair log; limited to TBD per quarter |
| ARC SLA attainment | At least 90 percent within target | Quarterly report in the [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md) review |

If the ARC misses these targets, the design is treated as "approved with conditions" only if the chair explicitly confirms; silence is not approval. The miss is recorded and reviewed.

### When a design must return

- A one-way decision changes (for example a different datastore or partition key).
- Estimated cost rises more than 30 percent, or scale assumptions change by more than 3x.
- A new data class or trust boundary is introduced.
- A condition of approval cannot be met.
- Launch slips by more than two quarters and assumptions are likely stale.

### How disagreements escalate

```text
Author vs reviewer
   -> discuss in writing in the doc (1 business day)
   -> sponsor and Bar Raiser mediate (2 business days)
   -> ARC chair rules at the meeting
   -> Disagree and commit, dissent recorded in ADR
Standards violation or Bar Raiser block
   -> exception request (see Standards Lifecycle and Exceptions)
Cross-organization or strategic disagreement
   -> ARC chair escalates to engineering leadership (TBD) within 3 business days
   -> Leadership decision recorded; ADR updated
```

Escalation is for unresolved substance, not for impatience. Escalation outside this path (for example to a senior executive to get around a review) is a process violation noted in the register.

## Trade-offs and decisions

| Approach | Use when | Avoid when | Cost |
|----------|----------|------------|------|
| Full silent-read meeting | R1 and contested R2 | Simple, uncontroversial changes | 60 minutes times 8 to 12 people |
| Asynchronous written review | R2, distributed reviewers | Deep disagreement exists | Comment threads sprawl without a deadline |
| Pre-read before meeting | Very long documents (more than 10 pages) | Normal length; lets reviewers skim | Weaker shared context |
| Standing review board vs ad hoc panel | Many reviews per quarter | Few reviews, niche topics | Board gets generalist; panels need scheduling |
| Expedite lane | Real external deadline | Lack of planning | Dilutes bar; limit quarterly count |

## Anti-patterns

> **Anti-pattern:** Slide deck review. Persuasive presentation replaces written reasoning; failure modes and alternatives stay hidden.

- **Rubber-stamp approvals.** An ARC that never rejects or defers is not reviewing. Track outcome mix quarterly.
- **Review after build.** Reviewing a design that is already half implemented turns the review into a formality.
- **Design by committee in the meeting.** Reviewers rewrite the architecture live. The meeting finds problems; the author fixes them.
- **Unwritten feedback.** Comments only spoken cannot be verified, resolved or learned from.
- **Silent SLA misses.** Authors wait weeks with no decision and no communication.
- **Hiding a one-way door in an R3 label.** The ARC secretary and Bar Raiser sample R3 items for misclassification.

## Worked example

Team Beta (TBD) submits a design for a new tenant-isolation model on a Wednesday, 8 business days before the next ARC meeting.

1. **Intake (day 1).** The secretary classifies it R1 (new trust boundary) and assigns a Bar Raiser from a different organization. Complete.
2. **Async comments (days 2 to 7).** Security flags that cross-tenant cache keys are undefined. Author adds a section.
3. **Meeting (day 8).** 20-minute silent read. The Bar Raiser scores operability 2 of 5 because there is no runbook for key rotation. Discussion concentrates on two concerns: cache-key design and the migration plan.
4. **Outcome.** Approved with conditions: (a) cache-key threat model reviewed by security by day 18, (b) runbook drafted before ORR, (c) load test with 10x tenant count before launch. One dissent is recorded: a member preferred account-per-tenant. Revisit trigger: more than 500 tenants or any cross-tenant incident.
5. **Close-out.** The decision note is published on day 10, the ADR is filed on day 13, and the ARC targets are met (decision at the first meeting 5 or more business days after submission).

## Review questions a Bar Raiser will ask

- Did the narrative arrive on time and complete, with door classification and review level?
- Did every reviewer read in silence, and did anyone arrive having already formed a view from a hallway pitch?
- Were all comments resolved, accepted or declined with reasons?
- Is dissent recorded and does a revisit trigger exist?
- Did we hold the ARC SLA, and if not, why?
- Is the outcome mix over the quarter plausible for a review process that applies a real bar?

## Related pages

- [One-Way and Two-Way Doors](one-way-and-two-way-doors.md)
- [Bar Raising](bar-raising.md)
- [ADR Log](adr-log.md)
- [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md)
- [How to Propose a Change](../how-to-propose-a-change.md)
- [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md)
- [Template: Design Document (Narrative)](../09-templates/design-document-template.md)
- [Template: RFC](../09-templates/rfc-template.md)
