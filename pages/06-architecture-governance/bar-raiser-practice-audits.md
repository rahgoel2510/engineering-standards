---
title: Bar Raiser Practice Audits
labels: governance, bar-raiser, audit, practices
status: draft
owner: TBD
---

A practice audit is a light, quarterly review of one team against the handbook standards. A Bar Raiser and the team look together at workflow gates, quality gates, AWS guardrails and AI usage, agree what is working and what is not, and set a few follow-up actions. The goal is learning and improvement for the team, and a clear picture for the ARC and quarterly planning. It is not an inspection and it produces ratings, not grades.

> **Tenet:** An audit is a conversation about evidence. If a team fears it, we have designed it wrong.

## In 60 seconds

- **Why it matters:** Standards drift where nobody looks, and teams learn about gaps only after an incident. A badly run audit feels like policing, so teams hide problems.
- **What you do:**
    1. Run one audit per team each quarter, led by a Bar Raiser (an independent reviewer) from outside the team.
    2. Use evidence from existing systems; do not ask for new reports.
    3. Give each of the four areas an audit rating from 1 to 4, not a grade.
    4. Share the findings report with the team first.
    5. Give every finding an owner, a due date and a check.
- **Start with:** [Bar Raiser Program Charter](bar-raiser-program-charter.md), for who may audit and the conflict rules.

## Why this matters

Standards drift where nobody looks. Teams also lack a way to see how their practice compares to the handbook without waiting for an incident. A short, regular, friendly review gives teams that mirror, surfaces patterns that need a standards change, and gives leaders honest input for planning. Done badly, audits become policing and teams learn to hide problems. The rules below prevent that.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | A practice audit is run quarterly per team (once the pilot is complete), by a Bar Raiser from outside the team, using the checklist in this page and evidence taken from existing systems wherever possible. | Audit schedule; audit reports |
| Must | The audit covers four areas: workflow gates, quality gates, AWS guardrails and AI usage. Teams without AWS or AI work mark those areas not applicable. | Audit report |
| Must | Each area is given a audit rating from 1 to 4 (see scoring; not the AI maturity stages M1 to M3), not a pass or fail grade. Ratings describe where the team is and what the next step is. | Audit report |
| Must | Every audit produces a findings report using the template in this page, shared first with the team and its manager. The team may add comments before it is shared further. | Report with team comments |
| Must | Each finding that needs action has an owner, a due date and a way to check it was done. Follow-up is reviewed at the next audit. | Action tracker |
| Should | Audit patterns across teams (not team-by-team rankings) go to the ARC each quarter and into PI planning as inputs for standards changes, tooling or training. | ARC minutes; PI planning notes |
| Must | Audit results are never used to rank teams or people publicly, to set individual ratings or to set targets. Metrics are read as team-health signals only. | Program review; team survey |

## How it works

### Scope and areas

| Area | What we look at | Handbook pages |
|------|-----------------|----------------|
| Workflow gates | Work items, EWR/EWP use, design documents, estimates, launch readiness | [Capabilities and Work Items](../00-delivery-workflow/capabilities-and-work-items.md), [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md), [Validation and Launch Readiness](../00-delivery-workflow/validation-and-launch-readiness.md) |
| Quality gates | Build gates, tests, review practice, security checks, observability | [Build and Quality Gates](../00-delivery-workflow/build-and-quality-gates.md), [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md), [Testing Strategy](../01-engineering-practices/testing-strategy.md) |
| AWS guardrails | Account structure, preventive and detective guardrails, IaC, tagging, exceptions | [Preventive Guardrails](../04-aws-cloud-enforcement/preventive-guardrails.md), [Detective Guardrails](../04-aws-cloud-enforcement/detective-guardrails.md), [Infrastructure as Code](../04-aws-cloud-enforcement/infrastructure-as-code.md) |
| AI usage | Approved tools, data rules, review of AI-written code, agent guardrails | [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md), [AI Code Security and Data Rules](../07-ai-engineering/ai-code-security-and-data-rules.md), [Agent and Tool Guardrails](../07-ai-engineering/agent-and-tool-guardrails.md) |

### Audit checklist

Each item is answered yes, partly, no or not applicable, with a short note and the evidence source.

| Area | Question |
|------|----------|
| Workflow | Is current work traceable to a work item with a clear outcome? |
| Workflow | Do larger changes have a design document and estimate before build? |
| Workflow | Is there a launch-readiness check before customer impact? |
| Quality | Do pull requests need review and pass automated checks before merge? |
| Quality | Are tests, security scans and deploy checks running in the pipeline? |
| Quality | Are alarms, dashboards and a runbook in place for each production service? |
| AWS | Are resources created through code, with tags and owners? |
| AWS | Are open guardrail findings tracked, with exceptions time-boxed? |
| AI | Does the team use only approved AI tools and follow the data rules? |
| AI | Is AI-written code reviewed and tested like any other code? |
| AI | Are agents limited by scoped permissions and human approval points? |
| Team | Does the team review its own metrics and act on them? |

### Evidence sources

Use what exists. Do not ask teams to build new reports for an audit.

| Source | Used for |
|--------|----------|
| Pipeline and repository settings | Gates, review rules, test and scan results |
| Work-item tracker | Traceability, flow of work |
| Design documents, ADRs, exception registry | Design practice and exceptions |
| AWS guardrail and compliance reports | Guardrail findings |
| Incident and COE records | Operational practice |
| Team metrics (see below) | Team-health signals |
| A short conversation with the team | Context behind the numbers |

### Scoring: ratings, not grades

| Rating | Name | Meaning |
|-------|------|---------|
| 1 | Starting | Practice is mostly ad hoc; the standard is not yet in use |
| 2 | Developing | Practice is in place in parts; gaps are known |
| 3 | Established | Practice follows the standard in normal work and is checked by the team |
| 4 | Leading | Practice is automated, measured and shared with other teams |

A team can be rating 2 in one area and rating 4 in another. A rating is a description and a next step. It carries no reward or penalty.

### Team health view of metrics

The Bar Raiser looks at the team's trends, not single numbers, and asks questions rather than draws conclusions. Use [DORA Metrics Explained](../08-operating-rhythm-and-metrics/dora-metrics-explained.md) and the [SPACE Framework](../08-operating-rhythm-and-metrics/space-framework.md) for what the signals mean, and [Choosing Metrics by Team Type](../08-operating-rhythm-and-metrics/choosing-metrics-by-team-type.md) because the right metrics differ by team. Also see [Team Health and Engagement](../08-operating-rhythm-and-metrics/team-health-and-engagement.md) and the [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md).

| Signal | Question to ask the team |
|--------|--------------------------|
| Deployment frequency and lead time trend | What slows changes down? |
| Change failure rate and recovery time | What did the last failures teach us? |
| Review wait and work in progress | Where does work wait? |
| Team sentiment and on-call load | Is the load sustainable? |

Numbers are never targets. See [Engineering Metrics Anti-Patterns](../08-operating-rhythm-and-metrics/engineering-metrics-anti-patterns.md).

### Findings report template

```text
Team: <name>        Period: <quarter>        Bar Raiser: <name>
Audit type: pilot / regular        Date: <date>

Summary (3 lines, plain words):
  ...

Area ratings (1-4) with one-line reason:
  Workflow gates:    _  ...
  Quality gates:     _  ...
  AWS guardrails:    _  / n.a.
  AI usage:          _  / n.a.

What the team does well (examples others can copy):
  - ...

Findings (each with evidence):
  ID   Finding                      Evidence          Impact (low/med/high)
  F1   ...                          ...               ...

Follow-up actions:
  Action   Owner   Due date   How we will check
  ...

Team comments (added before sharing wider):
  ...

Patterns for ARC / PI planning (no team names unless the team agrees):
  - ...
```

### Follow-up actions and owners

Each action has one named owner on the team (or an outside owner if the fix is a platform change), a due date and a check. Teams choose how to fix; the Bar Raiser offers examples and links. At the next audit, the first question is what happened to last time's actions. Overdue actions are raised with the team's manager as a support request, not as a failure.

### How findings feed the ARC and PI planning

- Each quarter the Bar Raisers combine findings across teams into themes, with team names removed unless the team agrees.
- The [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md) reviews themes and decides whether a standard needs to change, whether tooling is needed, or whether the standard is fine and training is the gap. Changes go through [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md).
- Themes that need capacity (for example a shared pipeline fix) are brought into [Quarterly Cadence and PI Planning](../00-delivery-workflow/quarterly-cadence-and-pi-planning.md) as inputs to prioritise.
- Adoption of standards over time can be tracked with [Standards Adoption Tracking](../08-operating-rhythm-and-metrics/standards-adoption-tracking.md).

### Avoiding policing

- Teams volunteer for the pilot and may see the checklist in advance.
- The team presents its own view first; the Bar Raiser adds.
- The first report goes to the team, not to management.
- Findings are about practice and system, never about named people.
- No league tables, no targets, no linking to ratings or bonuses.
- Ask "what would make this easier?" for every gap.
- Teams can rate the audit; Bar Raisers whose audits teams find unhelpful are coached.

### Rollout in three steps

The flow below shows the three-step rollout of practice audits, from a two-team pilot to a regular quarterly rhythm.

```flow
title: Rolling out practice audits
caption: Each step moves on only when its exit signal is met. Click a step for details.
stage: Pilot
  icon: test
  purpose: Two volunteer teams are audited by two Bar Raisers from other teams, and the checklist and template are tried and fixed.
  owner: Bar Raisers
  gate: Both teams say the audit was useful and the checklist is updated
stage: Widen
  icon: people
  purpose: More teams opt in, Bar Raisers calibrate across reports, and the first ARC theme review is held.
  owner: Bar Raisers
  gate: Reports are consistent across Bar Raisers and follow-up actions are closing
stage: Regular rhythm
  icon: run
  purpose: Every team has a quarterly audit, themes feed ARC and PI planning, and the program is reviewed annually.
  owner: Bar Raisers
  gate: The annual review confirms the audits are worth their cost
  link: 06-architecture-governance/bar-raiser-program-charter.md
```

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Opt-in pilot | Starting out | Never as the end state | Slow coverage |
| Mandatory quarterly audit | Program is trusted | Teams fear it | Time cost; policing risk |
| Self-assessment plus spot check | Many teams, few Bar Raisers | Low trust in self-reports | Less independence |
| Full evidence review | A team has had a serious incident | Routine use | High effort |

## Anti-patterns

> **Anti-pattern:** The audit as a scorecard contest. When teams are compared with each other, they optimise for the score and hide the truth.

- **Policing.** Surprise audits, blame, or findings sent to management first.
- **Checklist theatre.** Ticking items without looking at evidence.
- **New reporting burden.** Asking teams to build special reports.
- **Grades and targets.** Turning ratings into pass or fail.
- **Findings without owners.** Reports that nobody acts on.
- **Auditing your own team.** Breaks the conflict rule in the charter.

## Review questions

- Did the Bar Raiser come from outside the team, with no conflict?
- Did we use existing evidence, or did we create new work for the team?
- Does every finding have an owner, a due date and a check?
- Did the team see the report first and add comments?
- Did last quarter's actions get closed or discussed?
- Which themes should go to the ARC and to PI planning?

## Related pages

- [Bar Raiser Program Charter](bar-raiser-program-charter.md)
- [Bar Raiser Interview Loop](bar-raiser-interview-loop.md)
- [Bar Raising](bar-raising.md)
- [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md)
- [Architecture Committee (ARC)](../08-operating-rhythm-and-metrics/architecture-committee.md)
- [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md)
- [Quarterly Cadence and PI Planning](../00-delivery-workflow/quarterly-cadence-and-pi-planning.md)
