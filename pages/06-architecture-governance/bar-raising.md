---
title: Bar Raising
labels: governance, bar-raiser, quality
status: draft
owner: TBD
---

Bar raising is the mechanism that keeps engineering quality from drifting downward as the organization grows. A Bar Raiser is a trained, independent reviewer who applies the same standard to every high-impact design, readiness review and incident review, regardless of whose team it comes from or how much schedule pressure exists. This page defines the program: the role, selection, independence, authority and limits, rotation, training, the design-review rubric, the ORR and COE bar, quarterly bar-health review, and the Bar Raiser's hiring-loop duty (final interview round), which is defined in the program charter.

> **Tenet:** The bar only goes up. Every decision we accept should make the next decision of its kind easier to judge, never harder.

## In 60 seconds

- **Why it matters:** Under deadline, a reviewer from the same team waives a missing rollback plan "just this once". The next team cites the precedent, and the standard erodes.
- **What you do:**
    1. Add an independent Bar Raiser to every R1 (review level 1, see [Design Review Process](design-review-process.md)) design review, launch Production Readiness Review (ORR) and Severity 1 Correction of Errors (COE) review.
    2. Score the eight rubric dimensions from 1 to 5 and record why.
    3. When you block, name the dimension and the evidence that would lift it.
    4. Keep load within caps: no more than 3 full reviews a month.
    5. Check bar health every quarter.
- **Start with:** [Design Review Process](design-review-process.md), to see where the Bar Raiser fits in the flow.

## Why this matters

Standards erode quietly. Under deadline, a reviewer from the same team waives a missing rollback plan "just this once". The next team cites the precedent. Within a year the written standard says one thing and shipped practice says another, and the first outage that exposes it is blamed on bad luck. A Bar Raiser exists because someone with no stake in the schedule must be able to say "this does not meet the bar yet" and be heard.

Bar raising is also easy to do badly: it becomes gatekeeping, a veto-wielding clique, or ceremony. The standards below keep it a service to teams, with clear authority and equally clear limits.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every R1 design review, every launch ORR for a customer-facing system and every Severity 1 COE review includes a Bar Raiser who is independent of the owning team. | Review register "Bar Raiser" field; monthly audit |
| Must | A Bar Raiser completes training and shadows at least two reviews before leading one. | Training record held by the program owner (TBD) |
| Must | A Bar Raiser scores each review against the rubric in this page and records the scores and rationale in the decision note. | Decision-note template fields |
| Must | A Bar Raiser has no reporting-line, project or promotion-case relationship with the owner of the design under review. | Conflict check at assignment; secretary attestation |
| Should | A Bar Raiser serves a rotation of no more than 4 consecutive quarters and spends no more than 15 percent of working time on bar raising (starting values; the charter lists term and time budget as TBD). | Load dashboard; program owner quarterly review |
| Should | A Bar Raiser performs no more than 3 full reviews per month; additional reviews require a second assigned Bar Raiser. | Review register load report |
| Must | A Bar Raiser block is recorded with the specific rubric dimension and evidence required to lift it; blocks are time-bound and visible to the ARC chair. | Decision-note "Bar Raiser block" section |
| Should | The bar-health review runs quarterly and publishes the signals listed in this page to engineering leadership (TBD). | Quarterly report in ARC minutes |
| Must | A Bar Raiser takes the final interview round for engineering hires and records a written vote, as set out in the [Bar Raiser Program Charter](bar-raiser-program-charter.md) and the [Bar Raiser Interview Loop](bar-raiser-interview-loop.md). | Hiring system records |

## How it works

### What bar raising is, and is not

| Bar raising is | Bar raising is not |
|----------------|--------------------|
| Independent application of a consistent written standard | A second manager or a project approver |
| Asking hard questions early, in writing | Rewriting someone else's design |
| Raising the quality of the next design through feedback | Veto power over business priorities |
| A stewardship role with training and calibration | A permanent title or a promotion rung |
| A way to spot patterns across teams | A compliance audit or a blame mechanism |

### The Bar Raiser role

A Bar Raiser:

- Reads the narrative in silence with the committee, writes comments and scores the rubric.
- Challenges the strongest assumptions, especially around failure modes, operability and reversibility.
- Asks for evidence (a load test, a threat model, a rollback rehearsal) rather than asserting an opinion.
- Summarizes against the rubric at the end of the review.
- Holds the author to conditions after approval and verifies them before launch.
- Records patterns observed across reviews and feeds them into standards changes.

The flow below shows what a Bar Raiser does on one R1 design review, from independent assignment by the Architecture Committee (ARC) secretary to verifying conditions before launch.

```flow
title: A Bar Raiser on one design review
caption: The Bar Raiser owns the bar, not the design; the author owns the design. Click a stage for details.
lanes: Author | Bar Raiser | Architecture Committee
stage: Assigned as independent
  lane: Architecture Committee
  icon: people
  purpose: The secretary assigns the lowest-load qualified Bar Raiser who is not on the team and has no dependency in either direction.
  owner: ARC secretary
  gate: Any possible conflict is disclosed and the Bar Raiser is reassigned if in doubt
stage: Reads in silence and scores
  lane: Bar Raiser
  icon: review
  purpose: The Bar Raiser reads the narrative with the committee, writes comments and scores the eight-dimension rubric from 1 to 5.
  artifact: Rubric scores
stage: Challenges and asks for evidence
  lane: Bar Raiser
  icon: shield
  purpose: The Bar Raiser challenges the strongest assumptions on failure modes, operability and reversibility, and asks for evidence such as a load test or a threat model.
  detail: A review can be declared not ready only by naming the rubric dimension and the evidence that would satisfy it.
stage: Summarizes against the rubric
  lane: Bar Raiser
  icon: chart
  purpose: At the end of the review the Bar Raiser summarizes against the rubric; an R1 design needs an average of at least 3.5 and no dimension below 3 to be approved without conditions.
  gate: Any dimension at 2 or below needs a documented plan before approval
stage: Decision and dissent
  lane: Architecture Committee
  icon: check
  purpose: The ARC chair decides if the Bar Raiser and the owner disagree, and dissent is recorded.
  owner: ARC chair
stage: Verifies conditions
  lane: Bar Raiser
  icon: flag
  purpose: The Bar Raiser holds the author to the approval conditions and verifies them before launch.
  gate: Conditions are verifiable and owned
stage: Feeds patterns back
  lane: Bar Raiser
  icon: learn
  purpose: Patterns seen across reviews feed standards changes and the quarterly bar-health review.
```

A Bar Raiser may not decide the architecture, override a standard or change business priorities.

### Selection criteria

| Criterion | Requirement |
|-----------|-------------|
| Experience | Senior engineer or above (levels TBD); has operated a production system through a Severity 1 incident |
| Breadth | Has built or owned systems in at least two domains |
| Judgment | Nominated by a manager and a current Bar Raiser; passes a calibration exercise on three sample designs |
| Communication | Writes clearly; can disagree without escalation of tone |
| Mindset | Frugal, customer-first, curious; has a track record of mentoring |
| Availability | Manager commits at least 10 percent of working time |
| Integrity | Demonstrated willingness to decline requests from friends and senior people |

Selection is by the program owner and the ARC chair. The roster is published and refreshed each quarter.

### Independence rules

1. **Not on the team.** The Bar Raiser comes from a different team and, for R1, preferably a different organization.
2. **No dependency in either direction.** No reporting line, joint project, shared promotion case or reviewer-of-record role in the previous 6 months.
3. **No self-review.** A Bar Raiser cannot review a design they authored or co-authored.
4. **Rotation of pairings.** The same Bar Raiser does not review the same team's R1 designs more than twice in a row.
5. **No schedule ownership.** A Bar Raiser is not the delivery manager, and does not weigh the schedule in the rubric score.
6. **Disclosure.** Any relationship that could look like a conflict is disclosed at assignment; the secretary reassigns if in doubt.

### Authority and its limits

| Authority | Limit |
|-----------|-------|
| May declare a review "not ready" and request specific evidence | Must name the rubric dimension and the evidence that would satisfy it |
| May block approval of an R1 design | The block is visible to the ARC chair, time-bound (default 10 business days) and can be appealed to the chair |
| May require conditions before launch | Conditions must be verifiable and owned; no open-ended conditions |
| May escalate to engineering leadership | Only after the author and chair have discussed; escalation is documented |
| May not decide the architecture | The author owns the design; the Bar Raiser owns the bar |
| May not override a standard | Exceptions follow [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md) |
| May not change business priorities | Business risk acceptance belongs to the accountable executive, in writing |

If a Bar Raiser and the owner disagree, the ARC chair decides, and dissent is recorded. Accepting risk against a Bar Raiser's recommendation requires the accountable executive to sign in the decision note.

### Rotation and load caps

| Control | Value |
|---------|-------|
| Term | 4 quarters, renewable once after one quarter off |
| Time allocation | Up to 15 percent of working time; 10 percent is typical |
| Reviews per month | Maximum 3 full reviews |
| Roster size | One Bar Raiser per 25 to 40 engineers as a starting ratio (TBD) |
| Backup | Each review has a named alternate |
| Load balancing | Secretary assigns the lowest-load qualified, independent Bar Raiser |

Over-loaded Bar Raisers rush reviews. When the load report shows two consecutive months above cap, the program owner recruits and trains more Bar Raisers rather than relaxing the cap.

### Training

| Stage | Content | Duration |
|-------|---------|----------|
| Foundations | This page, door classification, the rubric, writing feedback | 3 hours |
| Calibration | Score three anonymized past designs; compare to a panel | 2 hours |
| Shadow | Observe two reviews and one ORR or COE; debrief with a lead Bar Raiser | 2 reviews |
| Reverse shadow | Lead a review with a mentor present | 1 review |
| Ongoing | Monthly calibration session; quarterly refresh on standards changes | 1 hour per month |

### Design-review rubric

Score each dimension from 1 to 5. An R1 design needs an average of at least 3.5 and no dimension below 3 to be approved without conditions; any dimension at 2 or below requires a documented plan before approval.

| Dimension | 1 (does not meet) | 3 (meets the bar) | 5 (raises the bar) |
|-----------|-------------------|-------------------|--------------------|
| Customer focus | No customer stated; features are the goal | Customer problem and metric defined; working backwards narrative present | Evidence from customers; success metric and counter-metric defined |
| Simplicity | Many moving parts; accidental complexity | Complexity is justified and bounded; fewer components than alternatives | Clearly the simplest design that works; deletes something |
| Scalability | No numbers | Load estimates, bottleneck identified, headroom of at least 2x | Tested to 10x; scale-out path and limits stated |
| Security | Not addressed | Threat model; least privilege; data classification handled | Defense in depth; abuse cases tested; reviewed by security |
| Operability | No runbook, no alarms | SLOs, alarms, dashboards, runbook outline and on-call plan | Game day run; automated remediation; low operational toil |
| Cost | No estimate | Unit cost and monthly estimate with growth; budget owner named | Cost-per-customer-action tracked; cost levers identified |
| Failure modes | Happy path only | Dependency failures enumerated with mitigations; rollback described | Failure injection tested; blast radius bounded by cell or partition |
| Evolvability | One-way decisions unidentified | One-way parts isolated; reversal cost estimated; revisit triggers defined | Seams for future change; migration path rehearsed |

Rubric scoring record:

```text
Design: <title>           Review level: R1   Bar Raiser: <name>
Customer focus  _/5   Simplicity   _/5   Scalability _/5   Security  _/5
Operability     _/5   Cost         _/5   Failure     _/5   Evolve    _/5
Average: _.__   Lowest: <dimension> _/5
Evidence requested: ...
Block: yes/no (dimension, evidence, date)
```

### Production Readiness Review (ORR) and Correction of Errors bar

For an ORR (see [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md) and the [ORR template](../09-templates/orr-template.md)), the Bar Raiser checks that:

- Every Must standard applicable to the system is met or has an approved exception with an expiry date.
- Alarms are actionable: each pages a human for a customer-impacting symptom, with a runbook link.
- Rollback was rehearsed, not just documented, within the last 30 days.
- Capacity headroom is at least 2x peak and load testing evidence exists.
- Dependencies have timeouts, retries with backoff and circuit breakers, and the failure of each was tested.
- On-call is staffed, trained and has an escalation path.

For a Correction of Errors (COE) review (see the [COE template](../09-templates/coe-template.md)), the Bar Raiser checks that:

- The timeline is precise to the minute and factual, with no blame assigned to individuals.
- Root causes reach the mechanism level (the system allowed this), not human error.
- Five whys end on something the organization can fix, not "be more careful".
- Every action item has an owner, a date, a priority and a measurable verification; there are no more than TBD open items per COE without prioritization.
- The detection gap is analyzed (time to detect, time to mitigate, time to resolve).
- Similar risks elsewhere in the portfolio are identified and ticketed.
- The COE is published to the engineering community within 10 business days of mitigation (target).

### Quarterly bar-health review

Once a quarter the program owner (TBD) with the ARC chair reviews whether the bar is rising, holding or slipping. The review uses data from the review register, the ADR Log and operational dashboards.

| Signal | Healthy | Slipping |
|--------|---------|----------|
| Outcome mix | Mixture of approved, conditional, deferred, rejected | Over 90 percent approved without conditions; no rejections in two quarters |
| Rubric averages | Stable or rising; variance between Bar Raisers under 0.5 | Falling average; wide variance by reviewer |
| Conditions closed on time | At least 90 percent | Conditions routinely overdue or waived |
| Exceptions | Time-boxed, expiring and closed | Renewed repeatedly; exceptions growing |
| Post-launch incidents on reviewed designs | Falling Severity 1 count per launch | Rising incidents on designs scored 4 or 5 |
| Review latency | Within SLA | Reviews routinely expedited or skipped |
| Bar Raiser load | Within caps | Caps exceeded, same reviewers every time |
| Author sentiment | Surveyed; majority say review improved the design | Authors describe review as theater or obstruction |
| Standards drift | Standards revised on evidence | Informal "we never do that" practices contradict written standards |
| Unreviewed R1 | Zero | R1 work discovered after the fact |

Output: a one-page narrative with the three most important signals, actions and owners, published to engineering leadership (TBD). A "slipping" verdict triggers a recalibration session within 30 days.

### Engineering hiring loop (final round)

Taking the final interview round is a core duty of the Bar Raiser program, owned by the [Bar Raiser Program Charter](bar-raiser-program-charter.md). The same independence principle applies. HR and Legal details (decision rule, AI-tool rules) are still TBD.

- A Bar Raiser from outside the hiring team joins loops for senior and staff-level engineers.
- They hold a scored, written view against a rubric (the six competencies owned by the [Bar Raiser Interview Loop](bar-raiser-interview-loop.md): technical depth, design, ownership, learning, AI-fluency, collaboration), independent of the hiring manager.
- They debrief last, to avoid anchoring, and may hold a "no hire" until the concern is addressed with evidence.
- Interviewers are trained and calibrated; loop feedback is written before the debrief.
- The bar is measured: new-hire performance at 6 and 12 months versus loop scores, reviewed annually.

Hiring-loop details (levels, question banks, legal review) are owned by the hiring function and are TBD.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Central Bar Raiser pool | Organization has under 200 engineers or few senior people | Many domains requiring specialist judgment | Bottleneck risk; consistent bar |
| Embedded Bar Raisers per organization | Large organization with domain depth | Independence is weak (shared management chain) | Local bar drift; mitigate with cross-org rotation |
| Panel of two for R1 | High-risk one-way decisions | Routine R2 | More time per review |
| Rubric scoring | Need consistency across reviewers | Reviewers treat scoring as the review | Gaming; calibrate monthly |
| Binding block authority | Safety and security matter | Culture does not support appeals | Perceived gatekeeping; needs chair appeal |

## Anti-patterns

> **Anti-pattern:** The Bar Raiser as approver. If the Bar Raiser signs off on the author's behalf and does not read the document critically, the bar has become a stamp.

- **Friendly pairing.** Teams request their friends. Assignment is by the secretary, not the author.
- **Perfection gate.** Blocks on style or personal preference rather than rubric dimensions.
- **Hero Bar Raiser.** One person reviews everything; the program is a single point of failure.
- **Scoring theater.** Scores recorded but never discussed or trended.
- **Bar by seniority.** The standard flexes for senior authors. It must not.
- **No appeal.** A block without an appeal path invites resentment and circumvention.
- **Exceptions as habit.** Waivers granted for schedule without expiry.

## Worked example

A launch ORR for Service Gamma (TBD) is scheduled in two weeks.

1. The secretary assigns a Bar Raiser from another organization and checks independence.
2. The Bar Raiser reads the ORR document and notes that the rollback plan describes a database restore but the last restore test was 5 months ago.
3. The Bar Raiser scores operability 2 of 5, failure modes 3, and requests evidence: a rehearsed restore with a recorded recovery time against the stated RTO of 30 minutes.
4. The team runs the restore. It takes 52 minutes. They fix the index rebuild step, rerun it in 24 minutes, and attach the evidence.
5. The Bar Raiser lifts the block, the operability score becomes 4, and the ORR is approved. The pattern ("restore never tested") is added to the quarterly bar-health findings, and a Should-level standard for restore rehearsals is proposed through the lifecycle process.

## Review questions a Bar Raiser will ask

- Who is the customer, and what is the evidence that this solves a real problem?
- What is the simplest design that would work, and why is this one more complex?
- What happens at 10x load, and when does the first bottleneck break?
- How does this fail, and how did you test that failure?
- Who is paged, with what runbook, and have they practiced?
- What does it cost per customer action, and what is the biggest cost lever?
- Which decisions are one-way, and what is the reversal cost?
- What would make you withdraw this design?

## Related pages

- [Design Review Process](design-review-process.md)
- [One-Way and Two-Way Doors](one-way-and-two-way-doors.md)
- [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md)
- [Production Readiness Review (ORR)](../01-engineering-practices/production-readiness-review.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
- [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md)
- [Template: Production Readiness Review (ORR)](../09-templates/orr-template.md)
- [Template: Correction of Errors (COE)](../09-templates/coe-template.md)
