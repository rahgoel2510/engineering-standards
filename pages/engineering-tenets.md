---
title: Engineering Tenets
labels: tenets, governance
status: draft
owner: TBD
---
Tenets are the few principles we hold when everything else is in conflict. They break ties. When two teams disagree about a design, they argue from the tenets, not from seniority. Every standard in this handbook should trace back to at least one tenet; if it cannot, it should be removed.

> **Tenet:** We run what we build, we measure what we claim, and we write down what we decide.

## In 60 seconds

- **Why it matters:** Without shared principles, design arguments turn into rank contests. Decisions stall, or the loudest voice wins, and customers pay for it.
- **What you do:**
    1. Read the 13 tenets once, so you know what we hold.
    2. In a design review, name which tenet each choice serves or breaks.
    3. When proposing a new standard, state the tenet it serves.
    4. Under schedule pressure, change the scope or date, not the bar.
- **Start with:** [How to Propose a Change](how-to-propose-a-change.md) to turn a tenet into a real standard.

## The tenets

### 1. Customer first, working backwards
Start from the customer problem and the experience we want, then work back to the design. A design review opens with the customer, not the technology. If we cannot say in three sentences who benefits and how we will know, we are not ready to build.

**In practice:** design documents start with a short press-release style statement and an FAQ. Success is stated as a customer-visible metric (latency, availability, correctness), not as "shipped".

### 2. Ownership: you build it, you run it
The team that builds a service owns it end to end: design, code, deploy, operate, on-call, cost, and security. There is no throwing work over a wall. Owners fix root causes, not symptoms, and they do not say "that's not my job" about anything inside the service boundary.

### 3. Mechanisms over good intentions
Asking people to remember is not a control. A mechanism is a repeatable process with an input, an output, and an inspection step, ideally automated. "Please remember to tag resources" is an intention. A tag policy plus a Service Control Policy that denies untagged creation is a mechanism.

### 4. Simplicity is a feature
Prefer the simplest design that meets the requirements with room to grow. Every component is a liability: it must be built, secured, patched, monitored and paid for. New technology needs a reason, an owner, and an exit plan. Boring technology is a strength.

### 5. Know your doors: one-way and two-way
Most decisions are reversible (two-way doors) and should be made quickly by the people closest to the work. Decisions that are expensive or impossible to reverse (one-way doors: data model of record, public API contract, cloud region strategy, choice of a core datastore) get written narratives and senior review. Treat the two differently. Slowing down on two-way doors is a cost; speeding up on one-way doors is a risk. See [One-Way and Two-Way Doors](06-architecture-governance/one-way-and-two-way-doors.md).

### 6. Operational excellence is not optional
A feature is not done until it can be operated: it has SLOs, alarms that mean something, a runbook, a rollback, and a tested failure story. We hold a production readiness review before launch and a blameless correction of errors after incidents. See [Production Readiness Review (ORR)](01-engineering-practices/production-readiness-review.md).

### 7. Secure by default
Security is built in, not reviewed in at the end. Least privilege, encryption everywhere, no long-lived credentials, and secrets never in code. Guardrails are preventive where possible so that the secure path is also the easy path. See [Security Engineering](01-engineering-practices/security-engineering.md).

### 8. Design for failure
Everything fails: hosts, zones, dependencies, deployments, people. We design so failure is contained (small blast radius), detected (we know first), and recovered (fast, rehearsed). We prefer graceful degradation to total outage. See [Resilience Patterns](03-scaling-and-reliability/resilience-patterns.md).

### 9. Frugality
Constraints breed invention. Spend deliberately, tag everything, and make cost a design input from day one. Cost per transaction is a first-class metric. Waste is a defect.

### 10. Raise the bar
Every design, launch and hire should make the next one better. Bar Raisers are independent reviewers who protect the standard when schedule pressure pushes the other way. We do not lower the bar to hit a date; we change the scope or the date. See [Bar Raising](06-architecture-governance/bar-raising.md).

### 11. Write it down
Clear writing is clear thinking. Important decisions, designs and post-incident reviews are written as narratives, read silently at the start of the meeting, and kept. Slides are for summaries; documents are for decisions.

### 12. Disagree and commit
We debate hard with data and then commit fully to the decision, even if we argued against it. Silence is not agreement, and a decision revisited every week is not a decision.

### 13. Automate toil, invest in the platform
Manual, repetitive, interrupt-driven work is toil. We cap it, measure it, and automate it. Where many teams solve the same problem, a paved road (a supported default path) beats a mandate: make the right thing the easy thing.

## How tenets are used

| Situation | How the tenets help |
|---|---|
| Two designs disagree | Compare against the tenets explicitly in the review document: which tenet does each choice serve or violate? |
| Schedule pressure to skip a gate | Tenets 6 and 10: we change scope or date, not the bar. |
| Proposing a new standard | State which tenet it serves and what mechanism will enforce it. |
| Reviewing an exception | Is the risk understood, time-boxed, and covered by a compensating control? See [Standards Lifecycle and Exceptions](06-architecture-governance/standards-lifecycle-and-exceptions.md). |

## Anti-patterns

- Treating tenets as posters: quoted in kickoff decks, absent from reviews.
- Adding a tenet for every pet concern. If everything is a tenet, nothing is. Keep the list short enough to remember.
- Using "disagree and commit" to end a debate before the data is on the table.
- Using "frugality" to justify under-investing in resilience or security.

## Related pages

- [How to Propose a Change](how-to-propose-a-change.md)
- [Design Review Process](06-architecture-governance/design-review-process.md)
- [Architecture Committee (ARC)](08-operating-rhythm-and-metrics/architecture-committee.md)
