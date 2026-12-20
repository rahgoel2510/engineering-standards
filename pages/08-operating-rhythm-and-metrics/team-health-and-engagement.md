---
title: Team Health and Engagement
labels: metrics, people, on-call
status: draft
owner: TBD
---

Delivery metrics describe the system; team health describes the people who run it. Burned-out, unsafe or disengaged teams eventually show up as slower delivery, lower quality and attrition, but by then the cause is months old. This page defines how we measure team health (a short pulse survey, on-call health, attrition and psychological safety signals), how often, and, most importantly, how leaders act on the results. Measuring without acting is worse than not measuring.

> **Tenet:** Ask only what we will act on, protect anonymity absolutely, and close the loop visibly. Trust, once spent on a survey that changes nothing, is slow to earn back.

## In 60 seconds

- **Why it matters:** One team's pages tripled in a quarter while its SLO stayed green. Two senior engineers then quit over on-call.
- **What you do:**
    1. Run a pulse survey every quarter with the core 12 questions.
    2. Share results with the team first, then agree 1 to 3 actions within 2 weeks.
    3. Never show results for groups under 5 respondents.
    4. Review on-call health monthly: page load, out-of-hours pages, rota fairness.
    5. Keep health data out of individual performance reviews.
- **Start with:** [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md), to fix the biggest source of stress.

## Why this matters

A team's pages per shift climb from 4 to 14 over a quarter. Metrics look acceptable: the SLO is met because people absorb the load. Two senior engineers leave within a month, citing on-call, and the remaining team's lead time doubles while they cover and re-hire. A quarterly pulse and an on-call health view would have shown the trend in week four, when a few alert fixes and a rota change would have been enough.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Teams run a pulse survey at least quarterly using the core question set, with anonymity thresholds | Survey tool; response report |
| Must | Results are shared with the team first; the manager and team agree on 1 to 3 actions within 2 weeks | Action log; WBR people section |
| Must | Results are never shown for groups below 5 respondents, and free-text is aggregated and screened | Survey tool configuration |
| Must | On-call health is reviewed monthly using page load, out-of-hours load, recovery time and rota fairness | On-call review record |
| Should | Attrition and regretted attrition are tracked rolling 12 months with exit themes (aggregated) | HR report |
| Must | Survey and health data are not used in individual performance evaluation | Policy statement; access control |

## How it works

### Survey: core questions

Use a 5-point agreement scale (1 strongly disagree to 5 strongly agree) plus two free-text prompts. Keep it to 12 items, about 4 minutes. Items are EXAMPLES to adapt (wording TBD with HR).

| Area | Question |
|------|----------|
| Purpose | I understand how my team's work helps customers |
| Autonomy | My team can make decisions about how we do our work |
| Workload | My workload is sustainable over the long term |
| Focus | I have enough uninterrupted time to do deep work |
| Tools | Our tools and pipelines help me ship with confidence |
| Quality | I am proud of the quality of what we ship |
| Learning | I am learning and growing in this role |
| Psychological safety | I can raise a mistake or concern without fear of blame |
| Psychological safety | When someone on my team disagrees, we explore it instead of shutting it down |
| Leadership | My manager supports me and gives useful feedback |
| On-call | On-call is manageable and fairly shared (on-call members only) |
| Recommend | I would recommend my team as a place to work |
| Free text | What one thing would most improve your week? What should we stop doing? |

Score: percent favorable (4 or 5) per item, with the mean as a secondary figure. Team health score is the mean of percent favorable across core items. Track change since the last survey more than the absolute value; compare a team to its own trend.

### Cadence

| Activity | Frequency | Owner |
|----------|-----------|-------|
| Pulse survey | Quarterly (2 weeks open) | Engineering manager with HR partner (TBD) |
| Team review of results | Within 2 weeks of close | Manager and team |
| Action check-in | Monthly at team meeting | Manager |
| On-call health review | Monthly | On-call lead and manager |
| Attrition and hiring review | Monthly in the WBR people section | Director |
| Retro on working agreements | Every 6 to 8 weeks | Team |

### On-call health

On-call is the most direct source of sustained stress. Track at team level:

| Signal | Healthy | Watch | Act |
|--------|---------|-------|-----|
| Pages per shift (primary, week) | 5 or fewer | 6 to 10 | Over 10 |
| Out-of-hours pages per shift | 2 or fewer | 3 to 5 | Over 5 |
| Actionable-page percent (target owned by [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)) | 70 percent or higher | 50 to 70 | Under 50 |
| Time asleep-disrupted (pages between 00:00 and 06:00) | 0 to 1 per shift | 2 to 3 | 4 or more |
| Rota size | 6 or more engineers | 4 to 5 | 3 or fewer |
| Shift frequency per person | 1 in 6 weeks or rarer | 1 in 4 | More often than 1 in 3 |
| Compensation or time off in lieu applied | Yes | Inconsistent | No |

Thresholds are illustrative starting points (TBD to calibrate). Actions: fix noisy alerts first, add runbooks, automate recurring remediation, widen the rota, add a follower or secondary rotation, and fund reliability work from the sprint (see [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)).

### Attrition

- Rolling 12-month attrition rate = leavers in the last 12 months divided by average headcount over the period.
- Track regretted attrition (people we wanted to keep) separately; this is the actionable figure.
- Look at tenure at exit, on-call load before exit, and survey scores in the 2 quarters before exit. Individual-level analysis is for HR; leaders see aggregated themes.
- Suppress rates for teams under 8 people; show counts and quarterly roll-ups to protect privacy.

### Psychological safety signals

Surveys lag. Watch leading indicators in how the team behaves:

| Signal | Healthy looks like | Warning looks like |
|--------|--------------------|--------------------|
| Incident reviews | Names systems and decisions, not people; many contributors speak | Blame, silence, or only seniors talking |
| Disagreement | Written, specific, "disagree and commit" works | Silent compliance; decisions reopened in side channels |
| Raising risk | Early Amber reports; small risks surface | Surprises; all green until red |
| Questions | Junior engineers ask in public | Questions only in DMs |
| Mistakes | Shared as learnings; COEs get written | Hidden; workaround culture |
| Review comments | Questions and suggestions | Personal tone; nitpicking |

Managers can build safety by responding to bad news with thanks and a question, by admitting their own errors first, and by making the cost of speaking up visibly low.

### How to act on results

1. Share results with the team within a week of close, with the manager's reading of the top two strengths and top two concerns.
2. Hold a 60-minute team session: confirm what the numbers mean, pick 1 to 3 actions with owners and dates, and agree how to measure success (often the same question next quarter).
3. Post actions in the team space and report progress monthly. Say what you will not do and why.
4. Escalate patterns: if three or more teams in an org score low on workload or tools, it is a system problem for the director, not for each manager.
5. Close the loop at the next survey: "You said X, we did Y."

EXAMPLE results and action:

```text
Team: Orders Platform (9 respondents of 10)   Quarter: Q3
Favorable: Purpose 100, Autonomy 89, Workload 44 (down 22), Focus 33, Tools 78, Safety 89, On-call 56
Reading: workload and on-call concerns; pages per shift 12 over the quarter; two alerts cause 60 percent of pages.
Actions: (1) fix top 2 noisy alerts, due 3 weeks, owner TBD; (2) add a secondary on-call rotation, due 6 weeks;
         (3) reserve 20 percent of sprint capacity for reliability work this quarter, owner manager.
Success: pages per shift under 6 and Workload above 65 percent favorable next quarter.
```

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Quarterly 12-item pulse | Default | Survey fatigue from other surveys | 4 minutes per person; trend data |
| Annual deep survey | Complement for culture and careers | As the only instrument | Slow signal |
| Weekly one-question check-in | Fast sensing during change | Small teams where anonymity is hard | Very light; limited depth |
| Team retros and 1:1s only | Very small teams | Larger orgs needing trends | No quantification; high trust needed |

## Anti-patterns

> **Anti-pattern:** Survey and shelve. Results are collected, summarized for leadership, and never discussed with the team. The next survey response rate falls and scores fall with it.

- Trying to identify who wrote a comment, or using small-group slices that reveal individuals.
- Using health scores in performance reviews or as a manager scorecard that triggers punishment.
- Treating on-call load as acceptable because the SLO is met.
- Blaming a low score on "attitude" before examining workload, tooling and priorities.
- Asking too many questions and acting on none.
- Declaring victory when a score rises without checking whether people left.

## Worked example

EXAMPLE: After the quarter above, the Orders team fixes the two noisy alerts (pages per shift drops from 12 to 7), adds a secondary rota, and reserves capacity. At the next survey Workload moves from 44 to 67 percent favorable and On-call from 56 to 71. Rolling attrition for the team stays at 0 versus 2 leavers the prior year. The manager reports the actions and results at the WBR people section and the team posts a "you said, we did" note. Pages are still above target at 7, so the team keeps the on-call item open and sets a next target of under 6.

## Review questions a Bar Raiser will ask

- What did you change last quarter because of the survey?
- How do you protect anonymity for small teams?
- What is the page load per shift and per person, and how many pages were actionable?
- Who left in the last year, and did the data show it coming?
- How do you know people feel safe to disagree with you?

## Related pages

- [Team Scorecard](team-scorecard.md)
- [Metric Definitions](metric-definitions.md)
- [Weekly Business Review](weekly-business-review.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
- [Technical Debt Management](../01-engineering-practices/technical-debt-management.md)
- [Engineering Tenets](../engineering-tenets.md)
