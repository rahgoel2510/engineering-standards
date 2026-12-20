---
title: One-Way and Two-Way Doors
labels: governance, decisions, reversibility
status: draft
owner: TBD
---

Most engineering decisions are cheap to reverse and should be made quickly by the people closest to the work. A small number are expensive or impossible to reverse and deserve deliberate, senior review. The failure mode in large organizations is applying one process to both: heavy review slows every reversible choice, and light review lets irreversible choices slip through. This page defines the classification, gives a rubric, and sets how speed and depth of review differ by door type.

> **Tenet:** Decide reversible things fast and irreversible things carefully. The cost of being wrong, not the size of the change, sets the depth of review.

## In 60 seconds

- **Why it matters:** One process for every choice fails both ways. Heavy review slows easy choices, and light review lets a hard-to-undo choice slip through.
- **What you do:**
    1. Write the door type and a reversal cost estimate in your document header.
    2. Count engineer-weeks, including work other teams must do.
    3. Decide two-way doors yourself within 2 business days.
    4. Send one-way doors to the Architecture Committee (ARC) as R1, with a revisit trigger.
    5. After the decision, commit fully and record any dissent in the ADR.
- **Start with:** [Design Review Process](design-review-process.md), to see what happens after you classify.

## Why this matters

A team picks a proprietary managed database because it demos well and ships in a week. Eighteen months later the data model, the query layer, the backup tooling and three downstream teams all depend on its semantics. Leaving would take roughly two quarters of a 12-person effort. Nobody classified the decision as a one-way door, so it was approved in a hallway conversation.

The opposite failure is just as real. The same organization requires a four-week design review to change a queue's visibility timeout or to pick a linting library. Engineers learn that governance is a tax, route around it, and the review process loses credibility for the decisions that matter.

Classification is the mechanism that prevents both. It is a short, explicit step at the start of every design.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every design document and ADR states a door classification (one-way, two-way, or two-way with a one-way component) in its header, with the author's reversibility cost estimate. | Design-review gate checks the header field; the ADR template has a required field |
| Must | Any decision touching a one-way criterion in the rubric below is reviewed by the Architecture Committee (ARC) as R1 (review level 1, defined in [Design Review Process](design-review-process.md); not a service tier). | ARC intake checklist; reviewer rejects unclassified submissions |
| Must | Reversibility cost is estimated in engineer-weeks and calendar time, and includes data migration and dependent-team work, not only the owning team's work. | Bar Raiser rubric score on "evolvability" requires the estimate |
| Should | Two-way door decisions are made by the owning team lead within 2 business days of the question being raised, with the reasoning captured in the design doc or a lightweight ADR. | Quarterly sample of ADR log; decision-latency dashboard |
| Should | A decision classified as two-way is reclassified as one-way if its reversal cost estimate exceeds 8 engineer-weeks or requires coordinated change in more than two other teams. | Reviewer challenge at design review; ARC retrospective |
| Must | Once a decision is made, all participants commit to it in public, including those who disagreed, and record dissent in the ADR. | ADR "Dissent recorded" field; Bar Raiser checks during review |
| Should | One-way door decisions carry a defined "revisit trigger" (a metric, date or event) so the decision is re-examined on evidence, not on preference. | ADR template field; quarterly ADR sweep |

## How it works

### Definitions

A **one-way door** decision is hard or very expensive to reverse once made and shipped. Walking back through takes substantial time, money, customer impact or data loss. Examples include a public API contract, a primary data store, a partition key, a cloud provider commitment, or a data retention policy.

A **two-way door** decision can be reversed cheaply and quickly, with limited blast radius. If it turns out wrong, the team walks back through, loses little, and learns something. Examples include an internal library choice behind an interface, a cache TTL, a feature-flagged behavior, or an instance size.

Most real decisions are mixed. Choosing a message broker is a two-way door at the logical level if producers and consumers use an abstraction, and a one-way door at the wire-protocol and operational level if 40 services speak to it directly. Classify the version you are actually building, not the idealized one.

### Classification rubric

Score each criterion. Any single "one-way" answer in the first five rows makes the whole decision a one-way door (R1). Two or more "leaning" answers escalate it to R2.

| Criterion | Two-way | Leaning one-way | One-way |
|-----------|---------|-----------------|---------|
| Customer-facing contract | Internal only | Internal with several consumers | Public API, SDK, file format or protocol with external consumers |
| Data | Stateless or derived and rebuildable | Stateful, rebuildable from source in under 24 hours | Source of truth; schema or key choice that cannot be changed without full re-write |
| Reversal effort | Under 2 engineer-weeks | 2 to 8 engineer-weeks | Over 8 engineer-weeks, or requires customer action |
| Blast radius of reversal | One team, no downtime | Two teams, planned maintenance | Three or more teams, or customer-visible downtime |
| Lock-in | Open standard or thin adapter | Vendor-specific features used behind a wrapper | Vendor-specific semantics throughout the codebase; long contract commitment |
| Security and compliance | No change to data classification | New data handled under existing controls | New regulated data class, new trust boundary or new identity model |
| Cost exposure | Under TBD per month | Moderate, reversible by scaling down | Multi-year commitment (for example reserved capacity, enterprise agreement) |

### Examples for technology choices

| Decision | Typical classification | Why | Mitigation to make it more reversible |
|----------|-----------------------|-----|---------------------------------------|
| Programming language for a new service | Leaning one-way | Hiring, tooling and operational knowledge compound | Keep service small; contract-first API so the service can be rewritten |
| Primary datastore engine (relational vs key-value vs document) | One-way | Data model and access patterns shape every consumer | Repository interface; change-data-capture stream so a second store can be built |
| Partition or shard key | One-way | Changing it means re-writing all data | Prototype with production-shaped load before commit |
| Public REST API shape and error model | One-way | External clients encode it | Versioning policy; additive-only changes |
| Message broker or streaming platform | Leaning one-way | Protocol and ordering semantics leak into consumers | Thin publisher abstraction; event schema registry |
| Cloud region or provider for a system of record | One-way | Data gravity and residency | Document exit plan; avoid proprietary data formats |
| Reserved capacity or 3-year savings plan | One-way (financial) | Money committed | Commit only to measured steady-state baseline, for example 60 to 70 percent of usage |
| Internal library or framework behind an interface | Two-way | Swappable in a sprint | Keep interface narrow |
| Instance type or autoscaling thresholds | Two-way | Change in minutes | Load test; alarms on saturation |
| Cache TTL, retry count, timeout | Two-way | Config change | Feature flag or dynamic config |
| Observability vendor or agent | Leaning two-way | Dashboards and alarms must be rebuilt | Emit OpenTelemetry; keep alarm definitions in code |
| CI tooling choice | Two-way | Pipelines can be re-written | Keep build logic in scripts, not in vendor syntax |

### Speed and depth of review

| Dimension | Two-way door | Two-way with one-way component | One-way door |
|-----------|--------------|-------------------------------|--------------|
| Decider | Owning team lead or engineer | Owning team lead plus a named senior reviewer | ARC, with an accountable sponsor |
| Time to decision | 2 business days | 5 to 10 business days | Within ARC SLA (see [Design Review Process](design-review-process.md)) |
| Document | Short design doc or ADR | Design doc, 2 to 4 pages | Full narrative, 4 to 6 pages, with alternatives and FAQ |
| Reviewers | Peer review | Peer plus Bar Raiser optional | Bar Raiser required, plus security review where relevant |
| Evidence | Reasoned argument | Prototype or benchmark | Prototype, load test, exit-cost estimate, customer input |
| Revisit | On demand | At 6 months | Defined trigger, minimum annual |

### Reversibility cost estimation

Estimate reversal as if it had to happen in the worst reasonable month, after the decision has been live for a year.

```text
Reversal cost = Engineering work
              + Data migration (volume / sustained copy rate, plus validation)
              + Dependent-team work (number of consumers x per-consumer effort)
              + Dual-run infrastructure cost (months x monthly cost)
              + Customer impact (support load, credits, churn risk)
              + Opportunity cost (what the team does not build)
```

Record the result as a range, for example "6 to 10 engineer-weeks, 3 months elapsed, TBD dual-run cost". Ranges are honest; point estimates invite false confidence. If the range straddles the 8-engineer-week threshold stated in the reclassification rule on this page, classify as one-way.

### Disagree and commit

Review exists to find the best answer, not to reach consensus. When a decision is made, three rules apply:

1. **Have a backbone.** Raise disagreement before the decision, in writing, with evidence. Silence in the review meeting is read as agreement.
2. **Commit fully.** After the decision, execute as if it were your own. No relitigating in side channels, no foot-dragging, no "I told you so" when it goes badly.
3. **Record dissent.** The ADR names the dissenting position and the revisit trigger. If the trigger fires, the dissent is re-examined on evidence.

Disagree and commit does not apply when a Bar Raiser or security reviewer identifies a Must-level standard violation. Those are fixed, or an exception is granted under [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md).

## Trade-offs and decisions

| Approach | Use when | Avoid when | Cost |
|----------|----------|------------|------|
| Treat as two-way and decide fast | Reversal under 2 engineer-weeks, contained blast radius | Data or public contract involved | Occasional rework; cheap |
| Make a one-way decision reversible by design (adapter, dual-write, schema registry) | Lock-in is the main risk | The abstraction would leak and cost more than it saves | 10 to 25 percent more build effort, typically |
| Delay a one-way decision | Information will arrive soon at low cost | Delay itself blocks customers or compounds technical debt | Opportunity cost |
| Run a time-boxed experiment before commit | Uncertainty is high and a prototype is cheap | The prototype would become production by inertia | 1 to 4 weeks |
| Accept a one-way decision explicitly | The upside is clear and the exit plan is written | Nobody can state the exit cost | Locked path; must be justified in the ADR |

## Anti-patterns

> **Anti-pattern:** Everything is a one-way door. Every change goes to ARC, throughput collapses, and teams stop bringing real decisions forward.

> **Anti-pattern:** Everything is a two-way door. "We can always change it later" is true of config and false of data models, public contracts and vendor commitments.

- **Reclassifying after the fact.** Declaring a decision two-way because it is already built. The estimate must be made before commit.
- **Counting only the owner's cost.** A reversal that is two weeks for you and two weeks for each of nine consumers is not a two-week decision.
- **Slow-rolling a made decision.** Passive resistance after a decision is a disagree-and-commit violation and a management issue.
- **Consensus as a gate.** Waiting for unanimous agreement turns a two-way door into a one-way delay.
- **Unrecorded revisit triggers.** A one-way door with no trigger is revisited only when it hurts.

## Worked example

**Decision:** Team Alpha (TBD) proposes storing order events in a document database with a customer identifier as partition key.

**Classification pass**

| Criterion | Assessment |
|-----------|-----------|
| Customer contract | Internal, 4 consumers: leaning |
| Data | Source of truth: one-way |
| Reversal effort | Re-key and re-load 2 TB; estimated 10 to 14 engineer-weeks: one-way |
| Blast radius | 4 consumer teams: one-way |
| Lock-in | Uses vendor-specific transactions: leaning |

**Outcome:** One-way door, R1. The author adds an event stream so a second store can be hydrated, stores the partition-key rationale with a hot-key load test (the largest customer is 9 percent of traffic and would overload a single partition), and picks a composite key. The ARC approves with one dissent, recorded: a reviewer preferred a relational store. The revisit trigger is "write throttling above 1 percent of requests for 7 days, or storage above 10 TB".

In the same review, the choice of serialization library for the consumer SDK is classified two-way and delegated to the team lead without ARC time.

## Review questions a Bar Raiser will ask

- What is the classification, and who made it? Would an independent reviewer agree?
- If this is wrong in 12 months, what does reversal cost in engineer-weeks, calendar time and dependent-team effort?
- Which part of this is one-way, and have we isolated it behind an interface or a stream?
- What evidence would change our mind, and where is that written down as a revisit trigger?
- Is anyone dissenting, and is the dissent recorded in the ADR?
- Are we spending review time proportionate to the cost of being wrong?

## Related pages

- [Design Review Process](design-review-process.md)
- [Bar Raising](bar-raising.md)
- [ADR Log](adr-log.md)
- [Migration Playbook](migration-playbook.md)
- [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md)
- [Engineering Tenets](../engineering-tenets.md)
- [Template: ADR](../09-templates/adr-template.md)
- [Template: Design Document (Narrative)](../09-templates/design-document-template.md)
