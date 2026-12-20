---
title: Architecture Committee (ARC)
labels: governance, architecture, operating-rhythm
status: draft
owner: TBD
---

The Architecture Committee (ARC) is the standing forum where engineering decides on cross-team architecture, adopts or retires standards, reviews AI pilots and shares ideas. It exists to make one-way door decisions well and to keep two-way door decisions fast by leaving them with teams. It does not design systems for teams and it is not a gate for routine work. Its authority comes from clear rules, written decisions and a bias for teaching.

> **Tenet:** The ARC raises the bar and shortens the path. A team should leave an ARC review with a better design and a decision, not with a longer queue.

## In 60 seconds

- **Why it matters:** Without a forum, the loudest voice decides. Teams end up with three queues, four auth libraries and five ways to deploy.
- **What you do:**
    1. Bring one-way door and cross-team architecture decisions to the committee before you commit.
    2. Submit a design document or request for comments (RFC) through the intake process.
    3. Write a narrative, not slides, and send it 5 business days ahead.
    4. Expect an initial reply in 3 business days and a decision or date in 10.
    5. Find the recorded decision as an architecture decision record (ADR) in the log.
- **Start with:** [How to Propose a Change](../how-to-propose-a-change.md), the first step to get on the agenda.

## Why this matters

Without a forum, architecture decisions are made by whoever is loudest or fastest, and the organization accumulates incompatible patterns: three queues, four auth libraries, five ways to deploy. With a heavy committee the opposite happens: every decision waits weeks and teams route around it. The ARC charter below tries to hit the middle: narrow scope (decisions that are hard to reverse or span teams), fixed cadence, short turnaround, and recorded rationale that others can reuse.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | One-way door decisions and cross-team architecture changes go to the ARC before commitment | Design review gate; ADR log |
| Must | The ARC meets on a fixed cadence with a published agenda at least 2 business days ahead | Calendar; agenda archive |
| Must | Every decision is recorded as an ADR with options, rationale, dissent and follow-ups within 5 business days | [ADR Log](../06-architecture-governance/adr-log.md) |
| Must | Quorum is met before a decision is made; otherwise the item is deferred or decided asynchronously under the stated rule | Meeting notes |
| Should | Intake requests receive an initial response within 3 business days and a decision or schedule within 10 | Intake tracker |
| Should | Each meeting includes an idea showcase slot and an AI corner | Agenda |

## How it works

### Charter

| Element | Standard |
|---------|----------|
| Mission | Make high-quality, reversible-where-possible architecture decisions and raise the bar across teams |
| Scope (in) | One-way door decisions; new shared platforms or patterns; technology radar changes; standards proposals; cross-team dependencies; AI pilots moving to adoption; exceptions to Must standards that last more than 90 days |
| Scope (out) | Team-internal two-way door decisions; staffing; product prioritization; line-level code review |
| Authority | Approve, approve with conditions, request changes, reject, or defer. Decisions bind unless a successor ADR supersedes them |
| Principles | Customer first; mechanism over intention; disagree and commit; written narrative; record dissent |

### Membership

| Role | Count | Responsibility |
|------|-------|----------------|
| Chair | 1, rotates every 6 months (TBD) | Runs meeting, owns agenda, ensures decisions are recorded |
| Voting members | 5 to 9 principal or senior engineers and architects, covering product, platform, data, security and operations | Review documents beforehand, vote, uphold decisions |
| Security partner | 1 | Raises security and data concerns; may block on a Must standard |
| Operations or SRE partner | 1 | Raises operability and cost concerns |
| Secretary | 1, rotates | Agenda, notes, ADR and action tracking |
| Presenters and guests | As needed | Present, answer questions, no vote |

Members serve 12 months, staggered. Members recuse themselves when they own the proposal.

### Quorum and decision rule

- Quorum is more than half of voting members, and must include the chair (or delegate), security partner or delegate, and at least one member from outside the proposing area.
- Decisions by consensus where possible. Otherwise a simple majority of members present votes, with the chair breaking ties. Any dissent is written into the ADR. After the decision, members commit (disagree and commit).
- Urgent items can be decided asynchronously: a 2-business-day review window and approval from a majority of voting members with no unresolved block from the security partner.

### Cadence and agenda

Cadence: every 2 weeks, 60 minutes (TBD), plus an ad hoc slot for urgent decisions.

EXAMPLE agenda:

| Time | Item | Owner |
|------|------|-------|
| 0:00 | Action and ADR follow-ups | Secretary |
| 0:05 | Decision item 1 (design review, 15 minutes: 5 present, 10 discuss) | Presenter |
| 0:20 | Decision item 2 (15 minutes) | Presenter |
| 0:35 | Standards and exceptions: proposals, expiring exceptions | Governance lead |
| 0:45 | AI corner (10 minutes): pilot results or emerging practice | AI lead |
| 0:55 | Idea showcase (5 to 10 minutes): one demo or lightning talk | Volunteer |
| 1:00 | Close: decisions read back | Chair |

### Intake

The flow below follows a request from the team's submission to the committee's decision, using the intake process in [How to Propose a Change](../how-to-propose-a-change.md).

```flow
title: From intake request to decision
caption: A request gets a first reply in 3 business days and a decision or a date in 10. Click a stage for details.
lanes: Requesting team | Secretary | Committee
stage: Submit the request
  lane: Requesting team
  icon: inbox
  purpose: Submit the request with the design document or request for comments (RFC) attached.
  owner: Requesting team
  artifact: Design document or RFC
  link: how-to-propose-a-change.md
stage: Triage
  lane: Secretary
  icon: tasks
  purpose: Within 3 business days, mark the request ready, needs work, or not in scope and returned to the team with guidance.
  owner: Secretary
  gate: Ready, needs work, or not committee scope
stage: Circulate the reading
  lane: Secretary
  icon: doc
  purpose: For one-way doors, send the required reading at least 5 business days before the review.
  owner: Secretary
  artifact: Narrative document
stage: Present and discuss
  lane: Committee
  icon: people
  purpose: Presenters write a narrative, not slides; members read it silently for the first 10 minutes if not pre-read.
  owner: Presenter and voting members
stage: Decide
  lane: Committee
  icon: check
  purpose: Decide in the meeting, or give clear conditions and a deadline, then record an ADR within 5 business days.
  owner: Chair
  artifact: Architecture decision record
  link: 06-architecture-governance/adr-log.md
```

Intake criteria: Is this a one-way door? Does it affect 2 or more teams? Does it introduce a new technology or deviate from a Must standard? Does it carry data, security or cost risk above team thresholds (TBD)? If none, the team decides and records an ADR.

### Decision recording

Each decision is an ADR in the [ADR Log](../06-architecture-governance/adr-log.md) using the [ADR template](../09-templates/adr-template.md). It records context, options considered, decision, consequences, dissent, owner and review date. Decisions that change standards flow to the [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md) process; technology choices update the [Technology Radar](../06-architecture-governance/technology-radar.md).

EXAMPLE decision record summary:

```text
ADR-0132 (example number): Adopt Amazon SQS plus EventBridge for cross-service domain events
Date: 2026-10-14   Status: Accepted   Owner: TBD
Options: self-managed Kafka; MSK; SQS+EventBridge
Decision: SQS+EventBridge for volumes under 5k events/s per domain; MSK by exception
Dissent: one member preferred MSK for ordering guarantees; mitigation is per-key FIFO queues
Review: 2027-04-14
```

### Idea showcase and AI corner

The idea showcase is a short, protected slot for engineers to share an experiment, a prototype, a postmortem lesson or a "what if". No decision is required. The aim is cross-pollination and early feedback. Rules: 5 to 10 minutes, one page or one demo, one ask (for feedback, a partner or a pilot).

The AI corner is a 10-minute slot for emerging AI practice: pilot results (see [AI Pilots and Innovation Process](../07-ai-engineering/ai-pilots-and-innovation.md)), incidents or near misses, policy changes, and radar updates. It is where pilots seek adoption, and where the committee watches the risk side (see [Agent and Tool Guardrails](../07-ai-engineering/agent-and-tool-guardrails.md)).

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Synchronous review meeting | One-way doors, contested proposals | Simple approvals | Calendar time; high-quality debate |
| Asynchronous review | Low-controversy, time-zone spread | Complex trade-offs | Cheap; slow convergence |
| Delegated review to a domain group | High volume in one area | Cross-cutting concerns | Faster; risk of divergence |
| Rotating chair | Spread ownership | Short-lived committee | Context lost at handoff |

## Anti-patterns

> **Anti-pattern:** The architecture police. The ARC reviews everything, rewrites designs in the meeting and becomes the bottleneck. Keep scope narrow and delegate two-way doors.

- Decisions without written rationale, so the same debate returns in six months.
- Reviews where seniors critique on taste with no reference to requirements or tenets.
- Surprise reviews: no pre-read, no time to think.
- Committee as approval theater after the team has already built it.
- No follow-up on conditions and review dates.
- Excluding the people who will operate the system.

## Worked example

EXAMPLE: A team proposes adopting a new vector database for a customer-facing search feature.

- Intake: triaged as in scope (new technology, one-way door because of data model lock-in). The team supplies a design document and cost model. Circulated 6 business days ahead.
- Review: members ask about authorization filtering at query time, backup and restore, cost at 10x volume and exit options. Security partner raises data classification.
- Decision: approve with conditions: a 6-week pilot against the managed service already in the radar, an exit plan and an authorization test in the eval suite. Review at pilot end.
- Record: ADR created with dissent from one member who preferred extending the existing search service; the conditions have owners and dates.
- Follow-up: pilot results return to the AI corner after week 6.

## Review questions a Bar Raiser will ask

- Which decisions of the last quarter would have been different without the ARC?
- How long does intake take, and what is the median time to decision?
- Where is the dissent recorded, and did anyone revisit it?
- Which items did we send back as out of scope, and was that the right call?
- Are the operators of the proposed system in the room?

## Related pages

- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [ADR Log](../06-architecture-governance/adr-log.md)
- [Technology Radar](../06-architecture-governance/technology-radar.md)
- [How to Propose a Change](../how-to-propose-a-change.md)
- [AI Pilots and Innovation Process](../07-ai-engineering/ai-pilots-and-innovation.md)
- [Standards Adoption Tracking](standards-adoption-tracking.md)
