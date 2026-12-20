---
title: Standards Adoption Tracking
labels: metrics, standards, compliance
status: draft
owner: TBD
---

A standard that is not measured is a suggestion. This page describes how we compute compliance with Must standards per service and per team, which automated sources feed the numbers, how exceptions are tracked and aged, and what the adoption dashboard shows. The goal is a trustworthy, mostly automated picture of where we stand and where help is needed, not a compliance score to be defended.

> **Tenet:** Every Must has a "Verified by" mechanism, and adoption is computed from that mechanism by machine. If a Must cannot be checked, it is not ready to be a Must.

## In 60 seconds

- **Why it matters:** A team says it is compliant, yet an audit finds a third of services without encryption at rest. "Compliant" meant "we intend to".
- **What you do:**
    1. Make sure each Must standard has a machine check or a review gate.
    2. Read your compliance per service; a check that cannot run counts as a failure.
    3. File an exception with an owner, reason, compensating control and expiry.
    4. Keep exceptions to 90 days, renewable once with approval.
    5. Treat an expired exception as a failure and escalate it.
- **Start with:** [Team Scorecard](team-scorecard.md), to see where adoption appears.

## Why this matters

A new standard is announced and teams say they are compliant. Six months later an audit finds a third of services missing encryption at rest, because "compliant" meant "we intend to". With machine-checked rules, the gap is visible on day one, ownership is clear, and exceptions are explicit instead of silent. The same data lets us retire standards that nobody can follow, which is a legitimate outcome and signals the standard needs revision (see [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)).

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every Must standard has a machine-checkable rule or a review gate recorded in the standards register | Register lint in CI |
| Must | Compliance is computed per service and rolled up per team, updated at least daily for automated checks | Dashboard freshness alarm |
| Must | Every exception has an owner, reason, compensating control, expiry date (maximum 90 days, renewable once with approval) | Exceptions register |
| Must | Exceptions past expiry are counted as non-compliant and escalated | Weekly report; WBR |
| Should | New Must standards ship with a baseline measurement and a ramp (target date by tier) before enforcement | Standard proposal |
| Should | The register maps each rule to a service owner via the service catalog | Catalog check |

## How it works

### Computing compliance

For each Must standard `s` and each service `x` in scope:

```text
status(s, x) = PASS | FAIL | EXCEPTED | NOT_APPLICABLE | UNKNOWN

service compliance(x) = PASS / (PASS + FAIL + UNKNOWN)         # excepted and N/A excluded from both sides
team compliance(t)    = sum of PASS over team services / sum of (PASS + FAIL + UNKNOWN)
standard adoption(s)  = services PASS / services applicable
```

Rules:

- UNKNOWN (the check could not run or data is missing) counts against compliance. This rewards instrumenting the check.
- EXCEPTED with a valid exception is excluded from the denominator and shown separately; an expired exception becomes FAIL.
- Weight all Musts equally for the headline number. Show a second figure, "Critical Musts" (security and data-protection Musts), because 99 percent compliance with a failing encryption rule is not acceptable.
- Applicability is declared by service attributes (for example `tier`, `has_pii`, `internet_facing`) in the catalog.

### Automation sources

| Standard area | Source | Example check |
|---------------|--------|---------------|
| Cloud configuration | AWS Config rules, Security Hub controls | S3 buckets block public access; EBS encryption on |
| Preventive controls | SCP and IAM Access Analyzer reports | No wildcard IAM actions on production roles |
| Tagging | Config required-tags rule, Cost Explorer | `team`, `service`, `env`, `owner` present |
| CI/CD | CI pipeline metadata and policy-as-code (for example OPA, CI required checks) | Required checks enabled on default branch; signed artifacts |
| Code quality | Repository settings API | CODEOWNERS present; branch protection on |
| Testing | CI coverage and mutation reports | Change-line coverage at or above threshold |
| Observability | CloudWatch, alarm inventory | SLO defined; alarms with runbook link |
| Operations | PagerDuty, ORR records | On-call schedule exists; ORR completed for Tier 0 and Tier 1 services (service-criticality tiers, defined in [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)) |
| Security | Security Hub, Inspector, secret scanning | No critical findings past SLA |
| Documentation | Repo file checks | README, runbook, ADR directory present |
| AI | PR template check, repo instruction file check | Attribution field present; `AGENTS.md` exists |

Where there is no automation, use a review gate (for example design review sign-off recorded on the PR or the ORR) and track the gate completion as the evidence. Aim to automate the highest-risk gates first.

EXAMPLE rule definition in the register:

```yaml
id: example-security-standard
level: must
statement: Data stores containing customer data or personal data are encrypted at rest with a customer-managed key
applies_to: { has_pii: true }
check:
  type: aws-config
  rule: encrypted-volumes-and-rds-cmk      # name TBD
  frequency: daily
critical: true
owner: TBD
ramp: { baseline: 2026-09-01, target_tier1: 2026-12-31, target_tier2: 2027-03-31 }   # tiers are service-criticality tiers 0 to 3 (Availability and DR)
```

### Exceptions and aging

An exception is a time-limited, approved deviation from a Must. It follows the process in [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md) and, for cloud controls, [Cloud Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md).

| Age or state | Signal | Action |
|--------------|--------|--------|
| 0 to 60 days | Normal | Owner works the remediation plan |
| 61 to 90 days | Nearing expiry (amber) | Owner confirms plan; notification to manager at day 75 |
| Past expiry | Red; counted as FAIL | Escalate to director at day 91; WBR review; renewal needs Architecture Committee approval |
| Renewed once | Flag | A second renewal requires a decision to change the standard or accept risk formally |

Track: count by standard, age distribution, repeat exceptions per standard (a standard with many exceptions needs revision or support), and mean time to close.

### Dashboard layout

```text
TOP: Org headline
  Must compliance % (all Musts)   Critical Musts %   Exceptions open / past expiry   Trend 13 weeks

LEFT: By team (table, sortable by gap size not by rank)
  team | services | Must % | Critical % | UNKNOWN count | exceptions (open / expired)

CENTER: By standard
  standard | applicable services | adoption % | trend | top failing teams | ramp target

RIGHT: Exceptions
  aging histogram (0-30, 31-60, 61-90, >90) | expiring in 14 days | repeat exceptions

BOTTOM: Drill-down
  service -> failing checks -> resource -> owner -> remediation link
```

Sort teams by absolute gap (number of failing checks) and show counts so large services are not hidden by percentages. Do not publish a ranked league table (see [Team Scorecard](team-scorecard.md)).

### Ramp and enforcement

New Musts follow a ramp: announce (day 0), baseline measurement (day 14), warn-only checks (30 to 60 days), enforce through preventive control or required check where the standard allows. Preventive enforcement (SCPs, branch protection) is preferred where false positives are rare. See [Preventive Guardrails (SCPs and IAM)](../04-aws-cloud-enforcement/preventive-guardrails.md).

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Compute per service, roll up to team | Default | Service catalog incomplete | Needs reliable service ownership data |
| Compute per account | Early, catalog immature | Accounts host many services | Coarse; quick |
| Count UNKNOWN as FAIL | Default | First week of a new check | Strong push to instrument; initial dip |
| Weighted score by risk | Mature program | Starting out | Better signal; debate on weights |
| Hard enforcement (block) | Low false positive rate; high risk | Check is noisy | Prevents drift; can block delivery |

## Anti-patterns

> **Anti-pattern:** Green by exclusion. Teams mark services as not applicable or raise exceptions to lift their score. Review N/A declarations and track exception volume.

- Self-attested compliance with no machine check.
- Scoring that rewards rarely checked standards.
- Perpetual exceptions renewed without a decision.
- Dashboards that show only the percentage, not the count of failing resources.
- A Must that has 40 percent adoption after a year and nobody asks whether it is the right Must.
- Reporting compliance to individuals rather than services and teams.

## Worked example

EXAMPLE: The Payments team owns 12 services. A new Must (encryption with customer-managed keys for stores with customer or personal data, as the Security Engineering page requires) applies to 8 of them.

- Baseline: 3 PASS, 4 FAIL, 1 UNKNOWN (the check could not read a cross-account bucket). Compliance for the standard: 3 of 8 = 37.5 percent.
- The team files one exception for a legacy store (compensating control: restricted network access; expiry in 90 days). It becomes EXCEPTED and leaves the denominator: 3 PASS of 7 = 43 percent, with the exception shown on the dashboard.
- At day 60 the team has remediated 3 services and fixed the UNKNOWN by granting the config aggregator read access. Now 7 of 7 non-excepted PASS (100 percent) and one exception aging at day 60.
- At day 80 the team migrates the legacy store; the exception closes early. The standard's team adoption is 8 of 8. The Architecture Committee sees a standard with a 90-day ramp that worked.

## Review questions a Bar Raiser will ask

- Which of our Musts have no automated check, and why?
- How many exceptions are past expiry, and who is accountable?
- How do you know the check is correct (false positives and negatives)?
- Does the denominator exclude anything, and who approved those exclusions?
- Which standard has the most exceptions, and what does that say about the standard?

## Related pages

- [Team Scorecard](team-scorecard.md)
- [Metric Definitions](metric-definitions.md)
- [Weekly Business Review](weekly-business-review.md)
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
- [Cloud Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md)
- [Detective Guardrails and Findings SLAs](../04-aws-cloud-enforcement/detective-guardrails.md)
- [Preventive Guardrails (SCPs and IAM)](../04-aws-cloud-enforcement/preventive-guardrails.md)
