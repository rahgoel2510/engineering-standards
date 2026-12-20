---
title: "Template: ROM Estimate"
labels: template, estimation, delivery-workflow
status: draft
owner: TBD
---

A ROM estimate is a ballpark estimate: a range with reasons, not a promise. Use this template for the estimate that goes with every EWP. The method, the confidence levels and the example ranges are owned by [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md); if the example below disagrees with that page, that page wins. Copy the block below, fill in every field, and keep old versions when you re-estimate.

## In 60 seconds

- **Why it matters:** One number hides the risk. A range with reasons lets planners decide with open eyes.
- **What you do:**
    1. Fill the template after the EWP decomposition, and again after design review.
    2. Give low, likely and high for every part.
    3. Write your assumptions and at least three triggers that would make the range wrong.
    4. Name a reviewer who did not write it.
- **Start with:** [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md) - the method behind the template.

## How to use this template

- Fill it in after the decomposition in the EWP, and again after design review.
- Give low, likely and high for every part. Never give one number.
- Write assumptions as sentences you hope are true. Write at least three triggers that would make the range wrong.
- A reviewer who did not write it checks it. Name that person.
- All numbers in the example below are illustrative.

## Template

```markdown
# ROM estimate: <short title>

Header
- EWR: <link>     EWP: <link>     Design document: <link>
- Estimator: TBD     Review owner: TBD     Date: YYYY-MM-DD     Version: 1

## Scope in one sentence
<What this estimate covers. And one line on what it does not.>

## Assumptions
1. <A sentence you hope is true.>
2.
3.

## Unknowns
- <What you do not know yet, and how you could find out. A spike is one way.>

## Size range (engineer-weeks)
| Part | Low | Likely | High |
|------|-----|--------|------|
| <part 1> | | | |
| <part 2> | | | |
| Review, test, handoff | | | |
| **Total** | | | |

## Confidence
High / Medium / Low, and one sentence of reason.

## Dependencies
- <Team, what is needed, by when, who confirmed.>

## What would change this estimate (re-estimate triggers)
- <Trigger 1>
- <Trigger 2>
- <Trigger 3>

## History
| Version | Date | Range | Why it changed |
|---------|------|-------|----------------|
```

## Field guide

| Field | What a good answer looks like |
|-------|-------------------------------|
| Scope in one sentence | A reader outside the team can repeat it back |
| Assumptions | Specific and checkable, not "things go well" |
| Unknowns | Named, with a way to resolve each |
| Size range | Low if all goes well, high if the usual problems show up. Add parts, then add review, test and handoff |
| Confidence | High, Medium or Low. Low means plan a spike first |
| Dependencies | Each names a team and a date |
| Triggers | Events you would notice, such as a dependency slipping by a week |
| Review owner | Someone who did not write it |

## Filled example (a made-up request)

```markdown
# ROM estimate: Fare estimate before tap-in

Header
- EWR: EWR-EXAMPLE-1     EWP: EWP-EXAMPLE-1     Design document: linked
- Estimator: SE (example)     Review owner: SA (example)     Date: YYYY-MM-DD     Version: 2

## Scope in one sentence
Show riders an estimated fare on the trip screen before they tap in. Not included: payments or new fare rules.

## Assumptions
1. Fare rules can be read through an existing interface that will not change.
2. The rider app team has a screen slot ready.
3. Test data for fare rules is available within five working days.

## Unknowns
- How often fare rules change mid-day. A one-day spike will check this.

## Size range (engineer-weeks, illustrative)
| Part | Low | Likely | High |
|------|-----|--------|------|
| Fare lookup | 1 | 2 | 4 |
| Estimate endpoint | 0.5 | 1 | 2 |
| Rider screen | 0.5 | 1 | 2 |
| Review, test, handoff | 1 | 1.5 | 3 |
| **Total** | 3 | 5.5 | 11 |

Check: lows 1 + 0.5 + 0.5 + 1 = 3; likely 2 + 1 + 1 + 1.5 = 5.5; highs 4 + 2 + 2 + 3 = 11.

## Confidence
Medium. Similar lookups done before, but the rider screen is new to this team.

## Dependencies
- Rider app team: screen slot, date to be agreed, not yet confirmed.

## What would change this estimate
- The fare rules interface changes.
- The screen slot slips by more than one week (illustrative figure).
- Any part passes its high value.

## History
| Version | Date | Range | Why it changed |
|---------|------|-------|----------------|
| 1 | earlier | 3 to 12 | First draft |
| 2 | after design review | 3 to 11 | Lookup part clearer after review |
```

Re-read the range. Three to eleven weeks is honest. A tighter range would need less to be unknown.

## Related pages

- [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md)
- [EWP: Engineering Work Plan](../00-delivery-workflow/ewp-engineering-work-plan.md)
- [Workflow Metrics](../00-delivery-workflow/workflow-metrics.md)
- [Template: Design Document (Narrative)](design-document-template.md)
- [Template: Light Design](light-design-template.md)
