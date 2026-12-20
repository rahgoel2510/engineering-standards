---
title: Bar Raiser Program Charter
labels: governance, bar-raiser, hiring, people
status: draft
owner: TBD
---

This page is the charter for the Bar Raiser program as a standing group of role-model engineers. It extends [Bar Raising](bar-raising.md), which covers the Bar Raiser role in design reviews, ORRs and COEs. Here we cover the wider program: who the Bar Raisers are, how they are chosen, what they do beyond design review (final-round interviews, practice audits, team-performance coaching, subject-matter guidance), and how the program itself is held accountable.

The idea of an independent person who protects the hiring bar is common in the industry. This charter is written in our own words for our own context. It makes no claim about how any other company runs its process.

> **Tenet:** Role models raise the bar by showing it, not by policing it. A Bar Raiser is a coach with a clear standard, not a second manager.

## In 60 seconds

- **Why it matters:** Without a visible group holding the bar, quality drifts under schedule pressure. With no limits, that group can become a clique or a second management line.
- **What you do:**
    1. Limit Bar Raisers (independent role-model engineers) to four duties: interviews, audits, coaching and expert guidance.
    2. Choose them by nomination against published criteria, then a calibration exercise.
    3. Give each a fixed term and a written time budget.
    4. Keep them out of audits and hiring votes for their own team.
    5. Review the whole program once a year with the Architecture Committee (ARC).
- **Start with:** [Bar Raising](bar-raising.md), for how Bar Raisers work in design reviews.

## Why this matters

Standards written in a handbook do not move behaviour by themselves. People copy what respected engineers do. A small, visible group who hold the bar in hiring, practice and design gives every team a living example of what good looks like. Without such a group, the bar drifts with schedule pressure, hiring becomes uneven across teams, and standards depend on who happens to be in the room.

The risks are real too. A Bar Raiser group can become a clique, a bottleneck or a shadow management line. The standards below set limits on authority, time, conflicts and tenure so the program stays a service.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | The Bar Raiser program has a written purpose covering four duties: final-round hiring interviews, practice audits against handbook standards, team-performance coaching, and subject-matter guidance. Bar Raisers do not take on duties outside this charter without ARC agreement. | This charter; ARC minutes |
| Must | A Bar Raiser is not a second management line and does not gate routine pull requests or day-to-day delivery. Authority is limited to the hiring "raise the bar" vote, documented audit findings, and the design-review authority already defined in Bar Raising. | Program review; team survey |
| Must | Bar Raisers are chosen by nomination against published criteria (see selection below) and a calibration exercise. The roster is published and includes term start and end dates. | Roster page; nomination records |
| Should | The program keeps at least 6 active Bar Raisers (minimum TBD), drawn from at least 3 teams, so no single person or team carries the program. Below the minimum, new final-round and audit commitments are paused until it is restored. | Roster count; quarterly program report |
| Must | A Bar Raiser serves a fixed term (length TBD) with a time budget (TBD percent of working time) agreed with their manager and written down. Over-budget load is reported to the program owner. | Term record; load report |
| Must | A Bar Raiser never takes part in the audit of, or final-round vote on a candidate for, their own team or a team they have worked in during the last 6 months, and discloses any other relationship at assignment. | Assignment conflict check; secretary attestation |
| Should | Bar Raisers calibrate together at least quarterly on sample interview notes and sample audit findings, and record where scores differed and why. A Bar Raiser who is persistently out of calibration is coached first, then rotated off. | Calibration records |
| Must | The program is reviewed once a year by the ARC and engineering leadership against the accountability measures in this page. The review can change, shrink or end the program. | Annual review note in ARC minutes |

## How it works

### What the program is and is not

| It is | It is not |
|-------|-----------|
| A small group of respected engineers who hold a written bar | A second management line or a promotion committee |
| An independent voice in the final interview round | A veto over every hire, with no need to explain |
| A source of practical coaching and examples for teams | A gate on every PR, design or release |
| A way to see patterns across teams and feed standards changes | A ranking of people or teams |
| Accountable to the ARC and leadership | A permanent title or an extra rung on the career ladder |

The flow below shows the four duties of the Bar Raiser program as one repeating cycle of work.

```flow
title: What a Bar Raiser does for the program
caption: The same independent, written bar is applied in four places. Click a duty for details.
stage: Final-round interviews
  icon: people
  purpose: Take the final interview round for engineering hires and record a written vote on whether the candidate raises the bar.
  artifact: Written vote with evidence
  link: 06-architecture-governance/bar-raiser-interview-loop.md
stage: Practice audits
  icon: check
  purpose: Review a team's practice against the handbook in a light and supportive way, on a quarterly rhythm.
  artifact: Findings report
  link: 06-architecture-governance/bar-raiser-practice-audits.md
stage: Team-performance coaching
  icon: chart
  purpose: Read team metrics to coach teams and systems, never individuals, and never to rank people in public.
stage: Subject-matter experts and role models
  icon: learn
  purpose: Be a known contact for an area of depth, write and review good examples, and mentor engineers outside their own team.
```

### The four duties

1. **Final-round interviews.** A Bar Raiser takes the final interview round for engineering hires and records a written vote on whether the candidate raises the bar. The vote is documented with evidence. Details are in [Bar Raiser Interview Loop](bar-raiser-interview-loop.md).
2. **Practice audits.** Bar Raisers review a team's practice against the handbook, in a light and supportive way, on a quarterly rhythm. Details are in [Bar Raiser Practice Audits](bar-raiser-practice-audits.md).
3. **Team-performance coaching.** Bar Raisers read the team metrics from [DORA Metrics Explained](../08-operating-rhythm-and-metrics/dora-metrics-explained.md), [SPACE Framework](../08-operating-rhythm-and-metrics/space-framework.md) and the [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md) to coach teams. They look at teams and systems, never at individuals. Metrics are never used to rank people in public. See [Engineering Metrics Anti-Patterns](../08-operating-rhythm-and-metrics/engineering-metrics-anti-patterns.md).
4. **Subject-matter experts and role models.** Bar Raisers are known contacts for their areas of depth, write and review examples (good design documents, good ADRs, good reviews), and mentor engineers outside their own team.

### The "raise the bar" vote

In the final interview round, a Bar Raiser records one of: strong hire, hire, no hire, strong no hire, with evidence against the competencies in the interview loop page. A "no hire" from the Bar Raiser holds the decision until the concern is discussed in the debrief with the hiring manager. The hiring manager and the Bar Raiser aim for agreement; if they cannot agree, the escalation path in the interview loop page applies. The vote is written down every time, including when it is positive. The exact decision rule (veto or strong weight) is TBD with HR.

### Selection criteria and nomination

| Criterion | What we look for |
|-----------|------------------|
| Technical depth | Strong depth in at least one area and sound judgement across several |
| Track record | Has shipped and operated systems, including through an incident |
| Role-model behaviour | Follows the handbook in their own work; writes clearly; disagrees without heat |
| Coaching | Evidence of mentoring and of raising others' work |
| Fairness | Calm, evidence-first, aware of bias; completes interviewer training |
| Independence of mind | Willing to say "not yet" to friends and senior people |
| Capacity | Manager agrees to the time budget |

Nomination: a person is nominated by an engineering manager or a current Bar Raiser, never by themselves. The nominee completes training, shadows interviews and audits, and passes a calibration exercise. The program owner and ARC chair confirm. Levels and exact thresholds are TBD.

### Term, size and time

| Item | Value |
|------|-------|
| Term length | TBD |
| Renewal | TBD; a break before a second term is recommended |
| Minimum active Bar Raisers | 6 as a starting point (TBD) |
| Spread | At least 3 teams represented |
| Time budget | TBD percent of working time, agreed in writing with the manager |

### Conflict-of-interest rule

A Bar Raiser must not take part in the audit of their own team, or in the final round for a role on their own team or a team they have worked in during the last 6 months. A Bar Raiser also steps out if they have a reporting, project, promotion or close personal relationship with the candidate or team lead. When in doubt, disclose and let the secretary reassign.

### Calibration

Bar Raisers hold a calibration session each quarter. They score the same anonymised interview notes and the same sample audit evidence, compare results, and write down differences. The aim is a shared reading of the anchors, not identical scores.

### Removal

A Bar Raiser can step down at any time. The program owner and ARC chair may remove a Bar Raiser for: a breach of the conflict rule, publicly ranking people with metrics, repeated out-of-calibration scoring after coaching, discriminatory behaviour, or sustained inactivity. Removal follows a written, respectful process with HR involvement where people matters are involved (TBD).

### Relationship to the ARC and engineering managers

| Party | Relationship |
|-------|--------------|
| [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md) | Receives audit patterns and the annual program review; confirms roster changes. Bar Raisers inform the ARC; they do not replace it. |
| Engineering managers | Own people, delivery and performance. Bar Raisers advise on practice and hiring bar. They do not manage, rate or promote anyone, and give managers findings as input only. |
| Hiring manager | Owns the hire decision with the Bar Raiser's documented vote as an input. |
| Design review Bar Raisers | The same people may do both; see [Bar Raising](bar-raising.md) for design review rules. |

### Accountability of the program

Once a year the ARC and engineering leadership review the program. Questions to ask:

- Did hires made with a Bar Raiser perform as predicted at 6 and 12 months (TBD measure)?
- Did teams audited improve on the practices found, and did they say the audit helped?
- Were Bar Raiser votes consistent across people (calibration data)?
- Was load within the agreed time budget?
- Is the roster spread across teams, and are candidate and team surveys positive?
- Should the program continue, change or stop?

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Small central group | Under about 200 engineers | Many specialist domains | Bottleneck risk |
| Group with a per-area bench | Larger organisation | Independence is weak | Local drift; calibrate across areas |
| Hiring vote as veto | Bar is slipping and trust is high | Culture treats veto as power | Perceived gatekeeping; decision rule TBD with HR |
| Hiring vote as strong input | Early program, still building trust | Weak hiring managers drift the bar | Slower to raise the bar |

## Anti-patterns

> **Anti-pattern:** The Bar Raiser as a shadow manager. If teams start asking a Bar Raiser for permission to ship, the program has become a management line.

- **Clique.** The same few people forever. Use terms and a minimum spread.
- **Public ranking.** Using metrics or audit levels to compare teams or people in front of others.
- **Veto without evidence.** A "no hire" with no written reason.
- **Friendly pairing.** Teams pick which Bar Raiser sees them.
- **Hero Bar Raiser.** One person carries most interviews or audits.
- **Program with no review.** No one asks if it still pays for its cost.

## Review questions

- Who are the Bar Raisers today, when do their terms end, and is the roster above the minimum?
- Is any Bar Raiser over their time budget?
- Has any conflict-of-interest case been missed in the last quarter?
- What did the last calibration show, and what changed because of it?
- What did teams say about the last round of audits?
- Does the annual review have the data it needs?

## Related pages

- [Bar Raising](bar-raising.md)
- [Bar Raiser Interview Loop](bar-raiser-interview-loop.md)
- [Bar Raiser Practice Audits](bar-raiser-practice-audits.md)
- [Design Review Process](design-review-process.md)
- [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md)
- [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md)
- [Engineering Metrics Anti-Patterns](../08-operating-rhythm-and-metrics/engineering-metrics-anti-patterns.md)
- [Roles and Responsibilities](../00-delivery-workflow/roles-and-responsibilities.md)
