---
title: Metric Definitions
labels: metrics, definitions, dora
status: draft
owner: TBD
---

A metric is only useful if two people computing it get the same number. This page is the single source of truth for how each Team Scorecard metric is calculated: formula, numerator and denominator, data source, collection frequency, owner and known pitfalls. If a definition changes, the change is logged here, the history is restated, and the Weekly Business Review is told. Queries shown are EXAMPLES and need adapting to your schemas and tags.

> **Tenet:** Define it once, compute it by machine, and publish the pitfalls. A metric with an ambiguous definition is an argument waiting to happen.

## In 60 seconds

- **Why it matters:** Two teams both report "lead time" but count from different starts. Leadership wrongly decides one team is three times slower.
- **What you do:**
    1. Look up your metric here before you compute or quote it.
    2. Compute it by automated job from a system of record, never by hand.
    3. Report medians and the 90th percentile for durations, not means.
    4. Log any definition change, restate history and tell the weekly review.
    5. Map each service to exactly one team.
- **Start with:** [Team Scorecard](team-scorecard.md), to see where these metrics are shown.

## Why this matters

Two teams both report "lead time". One measures from first commit to production, the other from ticket creation to release. Leadership compares them and concludes one team is three times slower. The teams are equal; the definitions differ. The remedy is precise, shared definitions with a data source for each and a visible list of what the metric does not tell you.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every scorecard metric has an entry on this page with formula, source, frequency, owner and pitfalls | Doc review; scorecard lint |
| Must | Metrics are computed by automated jobs from systems of record, not hand-entered | Pipeline definition |
| Must | Definition changes are versioned, announced and back-filled | Change log below |
| Should | Each metric has a named owner (TBD until assigned) who answers data-quality questions within 2 business days | Owner field |
| Must | Service-to-team mapping comes from one catalog (for example a tag `team` and `service`) | Tag policy; catalog check |

## How it works

### Common conventions

- Time is UTC; weeks start Monday. Report medians and the 90th percentile for durations, not means.
- A deployment means a change to a production environment that alters code or configuration of a service. Rollbacks count as deployments. Re-runs with no change do not.
- A service belongs to exactly one team. Team metrics aggregate their services.
- Incidents use the severity rubric in [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md).

### Delivery (DORA)

| Metric | Formula | Numerator / denominator | Source | Frequency | Owner |
|--------|---------|-------------------------|--------|-----------|-------|
| Deployment frequency | Production deployments per service per week | Count of successful prod deployments / weeks in period | CI/CD (CodePipeline, GitHub Actions deploy events) | Daily, rolled weekly | TBD |
| Lead time for changes | Median time from first commit of a change to running in production (the DORA definition; this page owns it, other pages link here) | Sum over changes of (deploy time minus first commit time), median | Git plus CI/CD deploy events | Daily | TBD |
| Change failure rate | Share of deployments causing a degradation needing remediation | Deployments linked to rollback, hotfix, or incident / total deployments | CI/CD plus incident tool | Weekly | TBD |
| Time to restore service | Median time from impact start to service restored | Sum of (restored minus started) over incidents / incident count | PagerDuty, incident records | Per incident, rolled weekly | TBD |
| Rework rate | Share of deployments that are unplanned fixes | Unplanned fix deployments / total deployments | CI/CD with change labels | Weekly | TBD |

Pitfalls:

- Deployment frequency: monorepos and many micro-deploys inflate it; count per service. Feature flags decouple deploy from release; track both if used.
- Lead time: squash merges lose first-commit time; use the PR's first commit timestamp. Exclude bot commits that never reach production. Long-lived branches inflate it legitimately.
- Change failure rate: requires a reliable link from incident to the causing deploy. Without it the metric silently reads zero. Treat missing links as a data-quality finding.
- Time to restore: use impact start (from alarm or customer report), not page time; define restore as customer impact ended, not ticket closed.

EXAMPLE SQL (Athena over a deployments table):

```sql
-- weekly deployment frequency per service
SELECT service, date_trunc('week', deployed_at) AS week, count(*) AS deploys
FROM deployments
WHERE environment = 'prod' AND status = 'SUCCEEDED'
GROUP BY 1, 2;

-- lead time median and p90 in hours
SELECT service,
       approx_percentile(date_diff('minute', first_commit_at, deployed_at) / 60.0, 0.5) AS p50_h,
       approx_percentile(date_diff('minute', first_commit_at, deployed_at) / 60.0, 0.9) AS p90_h
FROM change_events
WHERE environment = 'prod' AND deployed_at >= current_date - INTERVAL '28' DAY
GROUP BY 1;

-- change failure rate
SELECT service, date_trunc('week', deployed_at) AS week,
       sum(CASE WHEN caused_incident OR rolled_back OR hotfix THEN 1 ELSE 0 END) * 1.0 / count(*) AS cfr
FROM deployments WHERE environment = 'prod' GROUP BY 1, 2;
```

### Flow

| Metric | Formula | Numerator / denominator | Source | Frequency | Owner |
|--------|---------|-------------------------|--------|-----------|-------|
| Cycle time | Median time from work started to done | (Done timestamp minus In Progress timestamp) for completed items | Jira | Weekly | TBD |
| Work in progress | Items in progress at snapshot | Count of items in In Progress or In Review per team | Jira | Daily snapshot | TBD |
| Throughput | Items completed per week | Count of items moved to Done in the week | Jira | Weekly | TBD |
| PR review time | Median time from PR ready to first human review, and to merge | Timestamps per PR | Git host API | Daily | TBD |

Pitfalls: ticket sizes differ, so compare a team to itself; status workflows differ between teams and must be mapped to the same started and done states; bot approvals must not count as review.

EXAMPLE JQL:

```text
project = ORD AND statusCategory = Done AND resolved >= -4w
project = ORD AND status in ("In Progress", "In Review")
```

### Reliability and operational load

| Metric | Formula | Numerator / denominator | Source | Frequency | Owner |
|--------|---------|-------------------------|--------|-----------|-------|
| SLO attainment | Good events over valid events in the window | Successful requests under latency threshold / total valid requests | CloudWatch metrics (ALB, API Gateway, custom) | Continuous; reported weekly | TBD |
| Error budget burn | Budget consumed in the window | (1 minus SLI) / (1 minus SLO) | CloudWatch | Continuous | TBD |
| Sev1 and Sev2 count | Incidents by severity | Count of incidents in period | PagerDuty | Weekly | TBD |
| Incident minutes | Total customer-impact minutes | Sum of impact duration | PagerDuty, incident records | Weekly | TBD |
| Pages per on-call shift | Pages received by the primary during one week-long on-call shift (definition owned by [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)) | Pages to the primary / shifts | PagerDuty | Weekly | TBD |
| Out-of-hours pages | Pages between 20:00 and 08:00 local or on weekends | Count / shifts | PagerDuty | Weekly | TBD |
| Actionable-page percent | Pages needing human action (target owned by [Observability and SLOs](../01-engineering-practices/observability-and-slos.md): at least 70 percent) | Actionable pages / total pages (from responder tag) | PagerDuty | Weekly | TBD |
| Toil hours | Hours on manual, repetitive operational work | Sum of time-tagged toil tickets | Jira labels, survey | Monthly | TBD |

Pitfalls: availability computed from health checks misses partial failures; use request-level SLIs. Page counts depend on alert hygiene, so a drop may mean broken alerts; pair with actionable percent and incident count. Merge duplicate pages from one incident when counting load.

EXAMPLE CloudWatch metric math for an availability SLI (5-minute period):

```text
# m1 = 2xx and 3xx count, m2 = 5xx count (ALB target group)
availability = 100 * m1 / (m1 + m2)
# error budget burn rate for a 99.9 percent SLO
burn_rate = ((m2 / (m1 + m2)) / 0.001)
```

EXAMPLE CloudWatch Logs Insights (p95 latency by route):

```text
fields @timestamp, route, latency_ms
| filter status < 500
| stats pct(latency_ms, 95) as p95, count() as n by route
| sort p95 desc
```

### Quality and security

| Metric | Formula | Numerator / denominator | Source | Frequency | Owner |
|--------|---------|-------------------------|--------|-----------|-------|
| Escaped defects | Defects found in production per release or per week | Count of production bugs with label `escaped` | Jira | Weekly | TBD |
| Defect age | Median open age of production defects by severity | Now minus created for open bugs | Jira | Weekly | TBD |
| Flaky test rate | Share of CI runs failing then passing on retry with no change | Flaky reruns / total runs | CI | Weekly | TBD |
| Change-line coverage | Share of changed lines covered by tests | Covered changed lines / changed lines | CI coverage reports | Per PR | TBD |
| Findings past SLA | Open critical and high findings older than their SLA | Count where age > SLA | Security Hub, Inspector, code scanning | Daily | TBD |
| Mean time to remediate | Mean or median days from finding to resolved, by severity | Sum of (resolved minus first seen) / resolved count | Security Hub | Weekly | TBD |
| Secrets findings | Committed secrets detected | Count of validated secret alerts | Secret scanning | Daily | TBD |

Pitfalls: bug labeling discipline determines escaped defects; reclassification hides them. Security findings must be deduplicated by resource and finding type; suppressed findings are counted separately with expiry. Use SLA values from [Detective Guardrails and Findings SLAs](../04-aws-cloud-enforcement/detective-guardrails.md).

EXAMPLE JQL and Security Hub filter:

```text
project = ORD AND issuetype = Bug AND labels = escaped AND created >= -4w
```

```json
{
  "SeverityLabel": [{"Value": "CRITICAL", "Comparison": "EQUALS"}, {"Value": "HIGH", "Comparison": "EQUALS"}],
  "WorkflowStatus": [{"Value": "NEW", "Comparison": "EQUALS"}, {"Value": "NOTIFIED", "Comparison": "EQUALS"}],
  "RecordState": [{"Value": "ACTIVE", "Comparison": "EQUALS"}]
}
```

### Cost, standards, health and AI

| Metric | Formula | Numerator / denominator | Source | Frequency | Owner |
|--------|---------|-------------------------|--------|-----------|-------|
| Spend versus budget | Actual month-to-date over prorated budget | Cost Explorer spend by `team` tag / budget | Cost Explorer, AWS Budgets | Daily | TBD |
| Unit cost | Cost per business unit (request, order, active user) | Allocated spend / unit volume | Cost Explorer plus product metrics | Monthly | TBD |
| Untagged spend percent | Spend without required tags | Untagged cost / total cost | Cost Explorer, Config rules | Weekly | TBD |
| Waste | Idle or oversized resource cost | Cost of resources flagged by Compute Optimizer or Trusted Advisor / total | Compute Optimizer, Trusted Advisor | Monthly | TBD |
| Must compliance percent | Passing Must checks over applicable checks | See [Standards Adoption Tracking](standards-adoption-tracking.md) | Config, Security Hub, CI | Daily | TBD |
| Exceptions past expiry | Open exceptions beyond their expiry date | Count | Exceptions register | Weekly | TBD |
| Team health score | Mean agreement on core survey items | See [Team Health and Engagement](team-health-and-engagement.md) | Survey tool | Quarterly | TBD |
| Attrition, rolling 12 months | Departures over average headcount | Leavers in 12 months / average headcount | HR system | Monthly | TBD |
| AI-attributed PR share | PRs labeled assisted or agent-authored | AI-labeled PRs / merged PRs | Git host labels | Weekly | TBD |
| AI-related incidents | Incidents with AI contribution factor | Count | COE tag | Monthly | TBD |

EXAMPLE Cost Explorer query (CLI):

```bash
aws ce get-cost-and-usage \
  --time-period Start=2026-11-01,End=2026-12-01 \
  --granularity MONTHLY --metrics UnblendedCost \
  --group-by Type=TAG,Key=team
```

Pitfalls: cost allocation tags take up to 24 hours to appear and must be activated; shared costs (networking, observability) need an allocation rule; unit cost denominators must be stable; attrition for small teams is noisy, so use counts and avoid per-team publication below 8 people (privacy).

### Change log

| Date | Metric | Change | Restated from |
|------|--------|--------|---------------|
| TBD | TBD | Initial publication | n/a |

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Compute from raw events in a warehouse | Many sources; need history | Tiny org | Engineering effort; flexible |
| Vendor engineering-intelligence tool | Fast start | Definitions differ from ours | License cost; less control |
| Dashboards on service-native tools | Single source (for example CloudWatch only) | Cross-source joins needed | Cheap; fragmented |
| Manual spreadsheet | Pilot of a metric for 4 to 6 weeks | Anything permanent | Error-prone |

## Anti-patterns

> **Anti-pattern:** Quietly changing a formula to make a trend look better. Every change is logged and back-filled.

- Mean instead of median for durations.
- Metrics from tools nobody trusts, so teams keep their own spreadsheets.
- Counting rates without counts on small samples.
- Different teams using different severity rubrics.
- Individual-level cuts of any metric on this page.

## Worked example

EXAMPLE: Computing lead time for the Orders team. The query joins `change_events` (first commit time from the PR) to `deployments` (production success time). A squash-merge workflow had been recording the merge time as the first commit, producing a median of 3 hours. After fixing the extraction to use the PR's first commit, median lead time becomes 29 hours. The team owner logs the change in the table above, back-fills 13 weeks, and the WBR is told that the previous values were understated. The comparison with the team's own baseline is restated, with a note on why (performance bands such as "elite" or "high" are not used as targets; see [DORA Metrics Explained](dora-metrics-explained.md)).

## Review questions a Bar Raiser will ask

- Show me the query behind this number. Who reviewed it?
- What does this metric not tell us?
- How do you link an incident to the deployment that caused it?
- What is the count behind this percentage?
- When did the definition last change, and was history restated?

## Related pages

- [Team Scorecard](team-scorecard.md)
- [Standards Adoption Tracking](standards-adoption-tracking.md)
- [Team Health and Engagement](team-health-and-engagement.md)
- [Weekly Business Review](weekly-business-review.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
- [Tagging and Cost Governance](../04-aws-cloud-enforcement/tagging-and-cost-governance.md)
- [Detective Guardrails and Findings SLAs](../04-aws-cloud-enforcement/detective-guardrails.md)
