---
title: Team Scorecard
labels: metrics, scorecard, dora
status: draft
owner: Engineering Manager, Engineering Excellence
blueprint: intent-v1
---

## What's in it for you?
One page, generated from your tooling, tells you whether your team is shipping safely, staying reliable and staying healthy. The starter set of 8 metrics below takes about 15 minutes a week to read; the full set of 28 (14 weekly and 14 monthly) takes longer, and we have not yet measured how long (TBD). No hand-built decks, no arguing about whose numbers are right, and no surprise questions from leadership because they read the same page you do.

**Applies to:** Junior SDE, Senior SDE, Staff or Principal Engineer, Tech Lead, DevOps/SRE, QA, Security, PM/TPM, Engineering Manager.

**Lifecycle stage:** Evaluate, Govern

**Principles served:** Traceability, Clarity first, Change with control.

> **Tenet:** Measure systems and outcomes, never people. Read every speed metric next to its quality pair. Trends beat single points.

## In 60 seconds

- **Why it matters:** Hand-built decks start arguments about whose numbers are right. Problems then reach leadership as surprises.
- **What you do:**
    1. Use the standard one-page layout, refreshed weekly from automated sources.
    2. Show each speed metric beside its quality pair.
    3. Start with the 8-metric starter set; hold a 15-minute weekly check on it and a 45-minute monthly review of the full set.
    4. Give every Red or Amber an owner and a date.
    5. Set no target until you have an 8 to 12 week baseline.
- **Start with:** [Metric Definitions](metric-definitions.md), to see exactly how each number is computed.

## The standard

### Starter set (read this first)

If you are new to the scorecard, begin with these 8 metrics, chosen from the full list below. They cover the four DORA keys, a flow signal, reliability, on-call load and security. Add the rest as your tooling and baseline allow. The full list stays the standard; the starter set is only the place to begin.

| Starter metric | Where it is defined below | Why it is in the starter set |
|---|---|---|
| Deployment frequency | W1 | DORA throughput |
| Lead time for changes (first commit to production) | M1 (monthly) | DORA throughput; definition owned by [Metric Definitions](metric-definitions.md) |
| Change failure rate | W5 | DORA stability; the pair of W1 |
| Time to restore service | W10 (inside the Sev1 and Sev2 row) | DORA stability |
| PR cycle time | W2 | Shows where work waits |
| SLO attainment and error-budget burn | W9 | Reliability the customer feels |
| Pager load | W11 | On-call sustainability |
| Critical and high vulnerabilities past SLA | W12 | Security debt |

Time to read: about 15 minutes a week for the starter set once your tooling generates it (an estimate, TBD until measured). Reading all 28 metrics takes longer and is done in the monthly review.

### Guardrails (enforced)
| Level | Statement | Enforced by |
|-------|-----------|-------------|
| Must | Every team has the scorecard in the standard layout, refreshed at least weekly from automated sources | Scorecard freshness check in the generator job (backlog item SC-1) |
| Must | Metrics are computed at team and service level only. Per-person cuts of these metrics are prohibited | Data access policy; no per-user columns in the dataset |
| Must | Each speed metric is displayed beside its pair | Scorecard template (the Pair column below) |
| Must | The team sees its scorecard first; leadership sees the same data | Dashboard access settings |
| Must | Every metric has a data source and an owner role. A metric with no source shows as Unknown and counts as Amber | Metric registry file validated in CI (backlog item SC-2) |
| Must | No target is set without a baseline of 8 to 12 weeks | Scorecard generator refuses to colour a metric that has no baseline date |
| Must | The weekly check (15 minutes, covering at least the starter set) and monthly review (45 minutes, covering the full set) happen; every Red or Amber gets an owner and a date | Review notes attached to the scorecard; missing notes show in the next review |
| Must | A team is called "performing well" only under the rule in this page. Teams with no baseline are "not yet measurable" | Status computed by the generator, not typed by hand |

### Team patterns (recommended)
- Should: targets are bands per tier with a team-specific goal, set by the team with its EM.
- Should: each quarter pick 1 to 3 metrics to improve; retire targets nobody acts on.
- Add up to three team-specific metrics. Remove one for every one you add; ten areas is the ceiling.
- Annotate the charts: releases, process changes, incidents, team changes.
- Show counts next to rates. With 10 deploys a month, one failure moves the rate by 10 points.

Service tiers (0 to 3) used in the bands below are the service-criticality tiers defined in [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md): Tier 0 and Tier 1 are the most critical services.

### Where the numbers live
| Question | Owner page |
|---|---|
| What exactly does each metric mean? | [Metric Definitions](metric-definitions.md) |
| How are standards counted? | [Standards Adoption Tracking](standards-adoption-tracking.md) |
| What is the pager-load rule? | [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md) (pages per week-long primary shift) |
| What is the actionable-page target? | [Observability and SLOs](../01-engineering-practices/observability-and-slos.md) |
| What is the vulnerability fix clock? | [Security Engineering](../01-engineering-practices/security-engineering.md) |
| How are people metrics handled? | [Team Health and Engagement](team-health-and-engagement.md) |

This page owns the bands and the "performing well" rule. It does not redefine any metric.

### Layout (ten areas, one page)
```text
TEAM: <name>   OWNER: <role>   WEEK OF: <date>   TREND: 13 weeks   STATUS: <performing well | improving | at risk | not yet measurable>

1 DELIVERY (DORA)   deploy freq | lead time | change failure rate | time to restore
2 FLOW              PR cycle time | time to first review | PR size | WIP
3 RELIABILITY       SLO attainment | error-budget burn | Sev1-2 count | incident minutes
4 OPERATIONAL LOAD  pages/shift | off-hours pages | actionable-page % | toil hours
5 QUALITY           main-build success | PR gate time | flaky rate | escaped defects
6 SECURITY          vulns past SLA | secrets found | key age | scan coverage
7 COST              budget variance | unit cost | untagged spend % | idle spend
8 STANDARDS         Must compliance % | exceptions open | exceptions past expiry
9 TEAM HEALTH       survey score | on-call spread | regretted attrition | governance hours
10 AI-ASSISTED      weekly actives | AI-declared PR share | review time | change failure rate vs baseline
```

### Weekly metrics (team level, 4-week rolling trend, 15-minute check)
Bands are Proposed starting values. Replace them from your baseline.

| # | Metric | Source | Pair | Starting band | Owner role |
|---|---|---|---|---|---|
| W1 | Deployment frequency (per service per week) | Deploy pipeline | W5 | Tier 0/1: several per week; flat or rising | Tech Lead |
| W2 | PR cycle time (median open to merge) | Repo host | W4 | Median under 2 business days | Tech Lead |
| W3 | Time to first review (median) | Repo host | W4 | Under 1 business day | Tech Lead |
| W4 | PR size (median changed lines) | Repo host | W2 | Under 400 lines; over 800 needs a written reason | Senior SDE |
| W5 | Change failure rate (4-week) | Deploy pipeline plus incident tool | W1 | Under 15 percent; no rising trend | Tech Lead |
| W6 | Main-branch build success | CI | W7 | At least 95 percent; broken main fixed the same day | DevOps/SRE |
| W7 | PR gate duration (p90) | CI | W6 | Under 10 minutes | DevOps/SRE |
| W8 | Flaky test rate and quarantine count | CI | W6 | Under 1 percent; quarantined tests fixed or deleted in 10 business days | QA |
| W9 | SLO attainment and error-budget burn (Tier 0/1) | Observability | W1 | Budget above zero; fast-burn alerts reviewed | DevOps/SRE |
| W10 | Sev1 and Sev2 incidents: count, time to detect, time to restore, detected by alert vs customer | Incident tool | W9 | No repeat of a COE'd cause; restore inside tier target | DevOps/SRE |
| W11 | Pager load: pages per primary shift, off-hours pages, actionable-page rate | Paging tool | W9 | 5 or fewer pages per week-long primary shift; 2 or fewer off-hours; actionable at least 70 percent (rules owned by the On-Call and Observability pages) | DevOps/SRE, EM |
| W12 | Critical and high vulnerabilities past SLA | Scanner | W1 | Zero critical past SLA; high trending down | Security |
| W13 | Secrets found in code, time to revoke | Secret scanner | W1 | Zero unrevoked; revoke within 1 hour (to confirm) | Security |
| W14 | Exceptions past expiry | Exception register | none | Zero | Tech Lead |

### Monthly metrics (45-minute review)
| # | Metric | Source | Pair | Starting band | Owner role |
|---|---|---|---|---|---|
| M1 | DORA four for the month (lead time per Metric Definitions) | Pipeline, incident tool | each other | Compare to own baseline first | EM |
| M2 | Standards adoption: compliant repos or accounts per Wave-1 Must | Repo scans, AWS Config | M3 | Move up one enforcement rung on schedule | PM/TPM |
| M3 | Control coverage: branch protection, CODEOWNERS, dependency scan, secret scan, IaC policy check; baseline SCPs and Config on accounts | Repo host, AWS | M2 | 100 percent for new repos; dated plan for legacy | Security, Platform |
| M4 | Vulnerability debt: median days over SLA by severity; SBOM and signed-artifact coverage; IAM keys older than 90 days | Scanner, IAM report | W12 | Median days over SLA falling; zero old keys | Security |
| M5 | SLO and readiness coverage: services with an SLO, a current ORR, a runbook tested in 6 months | Service catalog | W9 | 100 percent for Tier 0/1 | DevOps/SRE |
| M6 | Restore and DR currency: tests passed in interval, drills on schedule | Evidence store | W10 | 100 percent of due tests passed | DevOps/SRE |
| M7 | COE health: on time, action closure in SLA, repeat incidents | COE tracker | W10 | Closure at least 90 percent; zero repeats | EM, DevOps/SRE |
| M8 | Tech debt investment: share of capacity; items closed vs opened | Backlog tool | M1 | Budget from the Tech Debt page met (value open) | Tech Lead |
| M9 | Cost: untagged spend share, budget variance, anomalies, idle spend, unit cost | Cost Explorer, tags | M1 | Untagged under 5 percent (to confirm); unit cost flat or falling | DevOps/SRE, EM |
| M10 | Developer experience: time to first deploy for a new service, time to first PR for a new hire, CI queue time, template adoption, survey | Pipeline, HR data, survey | M1 | Own baseline; trend improving | Platform |
| M11 | People and sustainability: on-call spread, rotation size, survey, regretted attrition, governance hours per lead | Paging tool, survey, calendar | W11 | Survey workload and trust items not falling; hours cap respected | EM |
| M12 | AI-assisted delivery: weekly actives, repos with current steering, hook disable rate, AI-declared PR share, review time and change failure rate vs baseline, cost per active engineer, survey | Kiro admin data (to confirm), repo host, survey | W5 | Stop condition on the AI-SDLC page not triggered | Solution Architect, EM |
| M13 | Governance flow: ARC queue age, decisions per session, exceptions open and median age | ARC log, register | M2 | First response inside ARC target | Governance owner |
| M14 | Docs freshness: pages past review date, broken links | Publisher, CI | none | Zero past review date on Tier 0/1 owner pages | Page owners |

DORA research publishes performance clusters. They shift between report years. Use them as context, not as targets, and check the current report before quoting any.

### When is a team "performing well"?
Per metric: **Green** (in band), **Amber** (out of band, Unknown, or worse for 3 months running) or **Red** (outside band by the set margin, or a safety rule broken).

A team is **performing well** when all of these hold for 3 consecutive monthly reviews:
1. **No Red on a safety metric:** W5, W9, W10, W12, W13 or M6.
2. **Every Amber has an owner and a dated action.**
3. **Speed and quality move together:** no speed metric (W1 to W4) improves while its pair worsens.
4. **At least 80 percent of metrics are Green** and no safety metric is Amber two months running.
5. **All data comes from tooling and a baseline exists.** No baseline means "not yet measurable".
6. **People check:** the M11 survey and on-call load show no downward trend.

Otherwise the status is **improving** (trend up, gaps owned) or **at risk** (any Red safety metric, or no owner on an Amber).

## Step by step (AI-SDLC)
1. **Spec (Kiro).** Create a spec for the scorecard: requirements are the metrics above; design is the data source per metric; tasks are one collector or query per source. Human gate: the EM and Tech Lead confirm each definition against Metric Definitions.
2. **Scaffold.** Let Kiro generate the collectors and queries against your steering rules. A common AWS shape is event capture, a small function, a table store and a dashboard (service choice is yours; document it in an ADR).
3. **Test.** Run each query on a sample window and compare to a hand count for one week. Human gate: Senior SDE or QA signs off the sample.
4. **Security validation.** Read-only roles, no per-person columns, no secrets in queries. Human gate: Security reviews data access.
5. **Runbook.** Kiro drafts a runbook for the scorecard job (what to do when a source is stale). Human gate: the on-call engineer runs it once.
6. **Baseline.** Collect 8 to 12 weeks. Do not colour metrics yet.
7. **Set bands.** From the baseline and your tier. Record the baseline date.
8. **Run.** Weekly 15-minute check; monthly 45-minute review; quarterly reset with leadership.

### Weekly 15-minute agenda
1. Red items. 2. Amber items older than 2 weeks. 3. Last week's incidents and pager load. 4. Exceptions past expiry. 5. One decision needed.

## Starter boilerplate

### Metric registry entry (one per metric, in the repo)
```yaml
id: W5
name: Change failure rate (4-week)
definition_page: Metric Definitions
source: deploy pipeline + incident tool
owner_role: Tech Lead
pair: W1
baseline_date: TBD
band:
  green: "under 15 percent"
  amber: "15 to 25 percent"
  red: "over 25 percent"
status_rule: unknown if no baseline_date
```

### Query sketch: change failure rate (replace table and column names)
```sql
-- deploys and failures per service, last 28 days
SELECT service,
       COUNT(*)                                      AS deploys,
       SUM(CASE WHEN caused_incident OR rolled_back OR hotfixed THEN 1 ELSE 0 END) AS failed,
       ROUND(100.0 * SUM(CASE WHEN caused_incident OR rolled_back OR hotfixed THEN 1 ELSE 0 END) / COUNT(*), 1) AS cfr_pct
FROM deploy_events
WHERE deployed_at >= date_add('day', -28, current_date)
GROUP BY service;
```

### Kiro steering stub (field names to confirm against current Kiro docs)
```markdown
---
inclusion: always
---
# Team scorecard rules (10 rules)
- Never add per-person metrics to the scorecard dataset.
- Every new metric needs a registry entry with source, owner role, pair and baseline date.
- Do not set a band before a baseline exists.
- Check: the registry validation job passes in CI.
```

## Role responsibilities
| Role | Does | Approves |
|---|---|---|
| Junior SDE | Reads the scorecard; asks questions in the weekly check | Nothing |
| Senior SDE | Keeps PR size and review time healthy; helps validate queries | Query samples |
| Staff or Principal Engineer | Spots gaming and bad definitions; advises on pairs | Metric definition changes (with EM) |
| Tech Lead | Runs the weekly check; owns delivery and quality metrics | Team goals and bands |
| DevOps/SRE | Owns reliability, load and CI metrics; builds the generator | Generator releases |
| QA | Owns flaky and escaped-defect metrics | Test-quality metrics |
| Security | Owns vulnerability, secret and coverage metrics; reviews data access | Access to scorecard data |
| PM/TPM | Owns adoption and governance metrics; runs the monthly review | Monthly review notes |
| Engineering Manager | Owns people metrics; sets bands with the team; protects against misuse | Quarterly goals; the "performing well" status |

## Anti-patterns
> **Anti-pattern:** League tables. Ranking teams on deployment frequency turns a learning tool into a contest and invites gaming.

- Per-person dashboards, or any number that would change what a manager says in a review.
- Counting lines generated, suggestions accepted, tickets closed or story points.
- Setting a target before a baseline.
- Changing a metric's definition without resetting its trend and logging it.
- A sudden Green with no cause accepted without a check.
- Adding metrics without removing any.
- Comparing a regulated core system with a stateless internal tool.
- Leadership seeing the page before the team does.

## Worked example
EXAMPLE (not real data). The Orders team week shows deployment frequency 18 (up from 9 over 13 weeks), change failure rate up from 6 to 17 percent, and pages per shift up from 4 to 9.

Read alone, W1 looks like progress. Read with its pair (W5) and W11, the team ships twice as fast with about three times the failures and double the on-call load. W5 is a safety metric, now outside the Green band, so the team is **at risk**, not performing well.

The team and its EM add a canary stage and a contract-test gate, and set a goal of change failure rate under 10 percent with frequency held. Four weeks later: frequency 16, failure rate 9 percent, pages 5. The chart keeps the note "canary stage added".

## Notes and open decisions
> **Note:** These items are open and tracked in the rules file. Do not treat the current values as final.

- Pager load is defined once, on the On-Call page (pages per week-long primary shift), and the actionable-page target once, on the Observability page. Lead time is defined once, in Metric Definitions (first commit to production).
- All bands are Proposed. Real bands come from each team's baseline.
- Kiro admin data availability for M12 is to confirm.

## Related pages
- [Metric Definitions](metric-definitions.md)
- [Weekly Business Review](weekly-business-review.md)
- [Standards Adoption Tracking](standards-adoption-tracking.md)
- [Team Health and Engagement](team-health-and-engagement.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
- [AI-SDLC](../07-ai-engineering/ai-sdlc.md)

## Adoption and verification checklist
- [ ] Every metric (W1 to W14, M1 to M14) has a registry entry with source and owner role; sources that do not exist yet are backlog items with an owner.
- [ ] Baseline collection has started and each metric has a baseline date.
- [ ] One generated scorecard page exists per team and is fresh within 7 days.
- [ ] The weekly 15-minute check and the monthly 45-minute review are on calendars, with notes stored.
- [ ] No per-person cuts exist in the dataset (query the schema for user or author columns).
- [ ] Each speed metric shows its pair on the page.
- [ ] The status line is computed from the "performing well" rule, not typed by hand.
- [ ] Metric Definitions and this page agree on lead time and pager load.
- [ ] Bands are replaced from baseline after the first quarter.
