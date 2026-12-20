---
title: Technical Debt Management
labels: technical-debt, planning, engineering-practices
order: 9
status: draft
owner: TBD
---

Technical debt is the gap between the system you have and the system you would build now, measured in the extra cost of every future change and the extra risk of every operation. Some debt is a rational loan taken to meet a date; most is accidental. Either way it compounds. This page defines how we make debt visible, how we decide what to pay down, how much capacity to reserve, and how we prevent new debt from entering unnoticed.

> **Tenet:** Debt is a decision, not an accident: take it on deliberately with a named owner and a repayment date, or do not take it.

## In 60 seconds

- **Why it matters:** Unpriced shortcuts compound. One team's deploys slowed from 20 minutes to 3 hours, and a rewrite looked like the only way out.
- **What you do:**
    1. Keep a debt register with owner, impact and target date; review it quarterly.
    2. Reserve at least 20 percent of capacity for debt, reliability and operations.
    3. Log every knowing shortcut with a repayment date when you take it.
    4. Score items with the rubric and staff the top 5.
    5. Pay down in small, reversible steps; avoid big-bang rewrites.
- **Start with:** [Migration Playbook](../06-architecture-governance/migration-playbook.md), for safe, incremental paydown.

## Why this matters

A team's deploys slow from 20 minutes to 3 hours over two years as the build accumulates special cases. Onboarding takes six weeks. Every feature estimate gets padded by 40 percent. No single decision caused it; each shortcut was reasonable alone. Nobody was measuring the interest, so no one was budgeting for the principal. By the time leadership noticed, a "rewrite" looked like the only option, which is the most expensive and riskiest form of repayment.

## The standard

| Level | Statement | Verified by |
|---|---|---|
| Must | Each team maintains a debt register with item, type, impact, cost of delay, owner and target date, reviewed quarterly. | Register in tracker with required fields; quarterly review record |
| Must | Teams reserve at least 20 percent of engineering capacity (sprint or quarter) for debt, operational work and reliability; the allocation is visible in planning. | Planning board labels; capacity report in WBR |
| Must | Any shortcut taken knowingly (skipped test, hard-coded value, temporary workaround) is logged as a debt item with a repayment date at the time of the PR. | PR template field; code TODO lint requiring ticket reference |
| Should | Debt items are scored by a consistent rubric (below) and the top 5 items are always staffed or explicitly deferred with a reason. | Rubric in register; top-5 review |
| Must | End-of-life dependencies, runtimes and instance types have migration tickets opened at least 12 months before end of support, and are completed 90 days before. | Dependency and runtime inventory; AWS Config and Health events |
| Should | Debt metrics (see below) are tracked and trend-reviewed monthly. | Scorecard; metrics dashboard |
| Must | Large paydown efforts (rewrites, re-platforms) go through design review and the migration playbook; big-bang rewrites need director approval. | Design review gate; migration proposal |
| May | Teams may declare a short debt sprint (up to 2 weeks per quarter) when the register justifies it. | Plan approved by the manager; outcome reported |

## How it works

The flow below shows how one debt item travels from the pull request that creates it to the weekly business review (WBR) where its paydown is tracked.

```flow
title: The life of a debt item
caption: Debt is logged when it is created, scored, funded from reserved capacity and reviewed every quarter. Click a stage for details.
lanes: Engineer | Team | Leadership
stage: Log the shortcut
  lane: Engineer
  icon: code
  purpose: Any shortcut taken knowingly becomes a debt item with a repayment date at the time of the PR.
  owner: Author of the change
  artifact: Debt register item
stage: Score it
  lane: Team
  icon: estimate
  purpose: Score impact, frequency, risk and effort on a 1 to 5 scale and compute priority.
  owner: Team
  artifact: Scored register
stage: Prioritize
  lane: Team
  icon: tasks
  purpose: The top 5 items are always staffed or explicitly deferred with a reason.
  owner: Team
  gate: Top 5 staffed or deferred with a reason
stage: Fund from reserved capacity
  lane: Leadership
  icon: people
  purpose: At least 20 percent of capacity is reserved for debt, operational work and reliability and is visible in planning.
  owner: Manager
  artifact: Capacity allocation
stage: Pay down
  lane: Engineer
  icon: build
  purpose: Fix the item in the reserved capacity or alongside related feature work; large efforts go through design review.
  owner: Owning engineer
stage: Review quarterly
  lane: Leadership
  icon: review
  purpose: Review the register each quarter and track the top items in the WBR.
  owner: Team and manager
  artifact: Quarterly review record
  link: 08-operating-rhythm-and-metrics/weekly-business-review.md
```

The sections below define the debt types, the scoring rubric, capacity allocation and the metrics.

### Types of debt

| Type | Example | Interest paid as |
|---|---|---|
| Code and design | Tangled module, missing abstraction | Slow, risky changes |
| Test and quality | Low coverage, flaky suite | Regressions, slow CI |
| Infrastructure and platform | Snowflake servers, manual deploy steps | Toil, outages |
| Dependency and EOL | Unsupported runtime or library | Security exposure, forced emergency upgrades |
| Operational | Noisy alarms, missing runbooks | On-call pain, long incidents |
| Documentation and knowledge | Single-owner systems | Bus-factor risk, slow onboarding |
| Data | Inconsistent schemas, no retention | Wrong answers, compliance risk |

### Deliberate versus accidental

```diagram
caption: Prudent and Deliberate | Prudent and Accidental
cols: "Ship now, refactor next quarter" (logged, dated) | "Now we know how we should have built it" (learning debt)
caption: Reckless and Deliberate | Reckless and Accidental
cols: "No time for design" (avoid; needs exception) | "What is layering?" (training, review)
```

Prudent, deliberate debt with a repayment date is a normal engineering tool. Reckless debt is a quality failure. Accidental debt is addressed by review, mentoring and standards.

### Scoring and prioritizing

Score each item on a 1 to 5 scale and compute priority:

```text
priority = (impact x frequency) + risk, divided by effort

impact     : cost per occurrence (hours lost, outage minutes, revenue)
frequency  : how often it bites (daily=5, weekly=4, monthly=3, quarterly=2, yearly=1)
risk       : probability and severity of a serious failure or security exposure
effort     : engineer-weeks to fix (1=days, 5=quarters)
```

| Priority band | Action |
|---|---|
| High (top 5) | Staff in the next quarter; track in WBR |
| Medium | Slot into reserved capacity or attach to related feature work |
| Low | Accept; revisit yearly; delete from the register if no longer true |

Prioritize items that block strategic work, cause Sev2 or above incidents, or consume the most on-call time. Convert repeat pain to hours: "this manual step costs 6 engineer-hours per week, 300 per year" persuades more than "the code is ugly".

### Capacity allocation

| Allocation | When | Notes |
|---|---|---|
| 20 percent baseline | Normal | Debt, toil, reliability, upgrades |
| 30 to 40 percent | After operational improvement trigger (pager load breach, error budget exhausted) | Time-boxed, with an exit metric |
| 10 percent | Never as a default; only for a launch sprint with a recovery plan | Must be followed by a catch-up quarter |

Reserve capacity as a planning rule, not an afterthought; otherwise features absorb it. Pair debt with feature work when it makes the feature cheaper: leave the area better than you found it (the boy-scout rule) within the PR size limits.

### Metrics

| Metric | Why | Signal |
|---|---|---|
| Lead time and change failure rate | Debt shows up as slower, riskier changes | Rising trend |
| Build and test duration | Pipeline debt | Over 10 minutes for the gating suite |
| Number and age of critical/high vulnerabilities | Dependency debt | Overdue against SLA |
| Percent of time on unplanned work | Operational debt | Over 30 percent |
| Pages per on-call week | Alarm and reliability debt | Over 5 |
| Percentage of components on supported versions | EOL debt | Under 100 percent |
| Register: count by age and priority | Debt visibility | Aged high-priority items |

### Paying down safely

Prefer incremental strangler-style migration over rewrite: route a slice of traffic to the new component, compare results, expand, and retire the old. Keep each step releasable and reversible. Use feature flags, shadow traffic and the expand-and-contract pattern for data. Rewrites fail because they stop value delivery for a long period, face unknown unknowns, and re-create the old bugs. See [Migration Playbook](../06-architecture-governance/migration-playbook.md).

```diagram
stages: Router ~ strangler routes more each month | New service slice A | Slice B | Slice C
cols: Old service: shrinking | New service: growing
band: Shadow-compare before each cutover
```

### Preventing new debt

Make the safe path the easy path: service templates with CI, linting, observability and IaC built in; automated dependency updates; PR checks for TODOs without tickets; and ORR and design review gates for architecture drift. A small tax at the entry is cheaper than a large bill at repair.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|---|---|---|---|
| Pay down now | Interest is high, area is actively changing, or risk is high | Component is being retired within 6 months | Delays features this quarter |
| Pay down with feature work | Debt sits on the path of a planned feature | Debt is cross-cutting | Feature estimates grow slightly |
| Dedicated debt sprint | A cluster of related items, clear exit metric | As a standing practice | Visible pause in delivery |
| Accept and document | Low impact, rare, or system is sunsetting | High-risk or security-relevant | Interest continues; revisit date needed |
| Rewrite | Technology cannot be evolved and business case is clear | Because the code is unfamiliar | High risk, long time, parity gap |
| Retire | Little usage and no strategic value | Customers depend on it | Customer migration effort |

## Anti-patterns

> **Anti-pattern:** The "we will fix it later" with no ticket, owner or date. Later never arrives; the shortcut becomes load-bearing.

- **The debt backlog graveyard**: hundreds of unranked items nobody reads.
- **Big-bang rewrite** promised to remove all debt, then abandoned at 60 percent.
- **Debt as moral failing**: blaming past engineers instead of pricing the interest.
- **Capacity reserved on paper only**, raided every sprint.
- **Upgrading only when forced** by an end-of-support deadline, converting a routine task into an emergency.
- **Gold-plating**: refactoring code nobody changes.
- **Hiding debt from leadership** so tradeoffs are made without information.

## Worked example

A team of eight owns a monolithic job runner. Evidence: builds take 38 minutes (gating target 10), 9 percent flake rate, Java runtime reaching end of support in 11 months, 14 pages per on-call week. The register lists 31 items. Using the rubric, the top five are: upgrade the runtime (risk and EOL), split the test suite and parallelize (impact 30 builds per day x 28 extra minutes = 14 engineer-hours daily), quarantine flaky tests, remove an alarm class causing 60 percent of pages, and extract the report generator that blocks two planned features. The manager reserves 25 percent capacity for two quarters with exit metrics: build under 12 minutes, flake rate under 1 percent, pages under 5 per week, runtime upgraded 90 days before EOL. After two quarters: build 11 minutes, flake 0.8 percent, pages 4 per week, feature throughput up about 20 percent. The report generator is strangled out over three releases rather than rewritten.

## Review questions a Bar Raiser will ask

- Show me your debt register. Which five items matter most and who owns them?
- What percentage of capacity did you actually spend on debt and reliability last quarter?
- Which shortcuts did you take for the last launch, and when will they be repaid?
- What is the end-of-support date for your runtimes and key dependencies, and where is the migration plan?
- If you propose a rewrite, what is the incremental path and what do customers see during it?
- Which metric tells you debt is getting better or worse?

## Related pages

- [Code Quality and Review](code-quality-and-review.md)
- [Testing Strategy](testing-strategy.md)
- [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md)
- [On-Call and Incident Response](on-call-and-incident-response.md)
- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
- [Template: Migration Proposal](../09-templates/migration-proposal-template.md)
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
- [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md)
