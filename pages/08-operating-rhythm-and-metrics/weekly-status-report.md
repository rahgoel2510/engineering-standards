---
title: Weekly Status Report
labels: operating-rhythm, reporting
status: draft
owner: TBD
---

The Weekly Status Report tells stakeholders where work stands, what changed, what is at risk and what help is needed. There are two formats for two readers. The 10-line executive summary is for leaders who read for 90 seconds and need to know whether to act. The detailed team report is for stakeholders and peer teams who need specifics. Both are written, not presented, and both lead with the conclusion.

> **Tenet:** A status report is a decision aid. If the reader cannot tell in ten seconds whether things are on track and whether they need to do something, rewrite it.

## In 60 seconds

- **Why it matters:** Reports that stay green until the day they are red let executives learn of a slipped launch from a customer.
- **What you do:**
    1. Publish by the agreed time; the default is Friday noon local.
    2. Lead with the conclusion and an honest red, amber or green status.
    3. Give every Amber or Red a cause, owner and date.
    4. State top risks and explicit asks, or write "none".
    5. Keep the executive summary to 10 lines in plain language.
- **Start with:** [Bi-weekly Project Update](biweekly-project-update.md), for the deeper per-project view.

## Why this matters

Status reports fail in two ways. They are either activity logs ("worked on X, attended meetings") that bury the one risk that matters, or watermelon reports, green outside and red inside, because bad news feels unsafe to send. Executives then learn about a slipped launch from a customer. A fixed format with explicit risk, confidence and ask fields forces the uncomfortable content to surface early, when it is cheap to fix.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each team publishes a weekly report by an agreed time (default Friday noon local) | Report archive; reminder bot |
| Must | Reports use RAG status with defined meanings, and any Amber or Red has a stated cause, owner and date | Report review |
| Must | Every report states top risks and explicit asks, or "none" | Template fields |
| Should | Numbers link to the dashboard or Jira filter, not copied snapshots | Link check |
| Must | Reports record decisions made and decisions needed | Template fields |
| Should | Executive summaries are 10 lines or fewer and use plain language | Review |

## How it works

### Status definitions

| Status | Meaning | Required |
|--------|---------|----------|
| Green | On track to commitment date and scope with no help needed | One-line evidence |
| Amber | At risk; mitigation in progress; date or scope may move | Cause, mitigation, owner, date of next check |
| Red | Will miss commitment without a decision or resource | Cause, options, the ask, decision date |

Be honest about confidence. A project that is Green because "no one told me otherwise" is Amber. Changing status to Amber early is a sign of a healthy team.

### Format 1: 10-line executive summary

Use the template below. Each line is one sentence.

```text
Team / Period:
1. Overall status (RAG) and one-line reason.
2. Top accomplishment this week.
3. Second accomplishment or milestone reached.
4. Next milestone and date, with confidence (high / medium / low).
5. Top risk, with mitigation and owner.
6. Second risk or "none".
7. Ask or decision needed (who, by when), or "none".
8. Reliability: SLO status and any Sev1 or Sev2.
9. Delivery metric headline (for example change failure rate, lead time) versus target.
10. People or capacity note (staffing, on-call load, key absences).
```

EXAMPLE (all names and numbers are illustrative):

```text
Team: Orders Platform (TBD owner)    Period: week ending 2026-11-20
1. AMBER: migration to the new payment gateway is on scope but one week behind on dates.
2. Shipped idempotency keys to 100 percent of checkout traffic with zero duplicate charges.
3. Completed load test at 2x peak; p99 latency 410 ms against a 500 ms target.
4. Next: gateway cutover for 10 percent of traffic on 2026-12-02; confidence medium.
5. Risk: sandbox API rate limits slow contract tests; mitigation is a recorded-response stub; owner TBD; fix by 11-25.
6. Risk: holiday freeze starts 12-15; any slip past 12-09 moves cutover to January.
7. Ask: Director to confirm freeze exception policy by 11-24 (decision needed).
8. SLO 99.95 percent met (99.97 actual); no Sev1 or Sev2.
9. Change failure rate 7 percent (target under 15); lead time 1.8 days.
10. Two engineers out next week; on-call covered; pages per shift 3.1 (healthy).
```

### Format 2: detailed team report

| Section | Content | Guidance |
|---------|---------|----------|
| Summary | Overall RAG and 3 sentences | Same words as the executive line |
| Goals and commitments | Table: goal, owner, status, due, confidence | Link to Jira epic |
| Completed this week | Outcomes, not tasks | Link to PRs or demos where useful |
| Planned next week | Top 3 to 5 items | Realistic; carried-over items marked |
| Metrics | Scorecard headline: DORA four, SLO, pages, standards compliance | Links; note variance |
| Risks and issues | Table: risk, impact, likelihood, mitigation, owner, date | Close or escalate each |
| Decisions | Made this week; needed next week | Name decider and date |
| Dependencies | On other teams; for other teams | Name contact and need-by date |
| Operational | Incidents, on-call load, toil, debt paydown | Link to COEs |
| People | Hiring, onboarding, absences, health pulse | No personal details |
| Learnings | One thing we would do differently | Short |

EXAMPLE detailed report (condensed):

```markdown
## Summary
AMBER. The gateway migration is on scope but one week behind: sandbox rate limits slowed contract testing.
We expect to recover by adding a stub. Cutover for 10 percent is planned 2026-12-02 (medium confidence).

## Goals and commitments
| Goal | Owner | Status | Due | Confidence |
| Idempotency keys at 100 percent | TBD | Done | 11-13 | n/a |
| Gateway contract tests | TBD | Amber | 11-25 | Medium |
| Cutover 10 percent | TBD | Amber | 12-02 | Medium |

## Risks and issues
| Risk | Impact | Likelihood | Mitigation | Owner | Date |
| Sandbox rate limits | 1 week slip | High | Recorded-response stub | TBD | 11-25 |
| Holiday freeze 12-15 | Move to Jan | Medium | Decision on exception | Director | 11-24 |

## Metrics
Change failure rate 7 percent (target under 15); lead time 1.8 days; pages per shift 3.1; Must compliance 94 percent.
```

### Writing rules

- Lead with the conclusion, then evidence. Use numbers and dates.
- Say what changed since last week. Do not repeat unchanged content; link to it.
- Write for someone who missed the last three reports.
- Name risks while they are small. "No risks" is a claim; be able to defend it.
- Use the same section order every week so readers scan.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Executive summary only | Small team, tight reader group | Peers need dependency detail | 5 minutes to write; low context |
| Detailed report only | Many stakeholders | Executives will not read it | 30 to 45 minutes; high value |
| Both, summary derived from detail | Default | Team is under 3 people | Write detail first; summary takes 10 minutes |
| Auto-generated from Jira and dashboards | Mature data | Narrative matters most | Cheap; omits judgment and risk |

If an assistant drafts the report from Jira, the author must edit for judgment and verify every number. See [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md).

## Anti-patterns

> **Anti-pattern:** The watermelon. Everything is Green until the day it is Red. If a project has been Green with no risks for eight weeks, test the claim.

- Activity logs ("attended meetings") instead of outcomes.
- Risks with no owner, no date and no mitigation.
- Asks buried in paragraphs. Put them on a single labeled line.
- Rewriting the report differently for each audience so the facts diverge.
- Using the report to assign blame.
- Copying metric screenshots that go stale.

## Worked example

EXAMPLE: A team lead drafts the executive summary on Thursday from the detailed report. Line 1 first read "Green". While filling line 5 (top risk) she finds the sandbox rate-limit issue has no mitigation owner. She changes status to Amber, assigns a stub as mitigation, and adds the decision needed on the freeze exception. The Director replies Friday afternoon with the decision, and the team keeps its date. Had the summary stayed Green, the freeze question would have surfaced in December.

## Review questions a Bar Raiser will ask

- Would a reader know in 10 seconds whether to act?
- What is the evidence behind Green?
- Which risks from three weeks ago are now closed, and which moved to Amber?
- What decision are you waiting on, and who owns it?
- What would the customer say if they read this?

## Related pages

- [Weekly Business Review](weekly-business-review.md)
- [Bi-weekly Project Update](biweekly-project-update.md)
- [Team Scorecard](team-scorecard.md)
- [Metric Definitions](metric-definitions.md)
- [Documentation Standards](../01-engineering-practices/documentation-standards.md)
