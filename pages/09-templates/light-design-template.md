---
title: "Template: Light Design (One Page)"
labels: template, design, delivery-workflow
status: draft
owner: TBD
---

Not every EWP needs a full narrative. For routine work, a one-page design is enough. It still answers the questions a reviewer needs: what, why, how, what else was considered, how it is rolled out, and what is still unknown. This page tells you when to use it and gives a short example.

## In 60 seconds

- **Why it matters:** A full design for a routine change wastes review time. No design at all leaves reviewers guessing.
- **What you do:**
    1. Check that every condition in the left column applies.
    2. Fill the six short sections.
    3. List at least one alternative you considered.
    4. State how you will roll out, watch and roll back.
    5. Ask your SA when you are unsure which template to use.
- **Start with:** [Design Document template](design-document-template.md) - use it if any right-hand condition applies.

## When to use this, and when not to

| Use the light design when | Use the full [Design Document](design-document-template.md) when |
|---------------------------|---------------------------------------------------------------|
| Every part is a two-way door | Any part is a one-way door |
| One team owns all the change | Other teams' APIs or shared data contracts change |
| No new technology or new cloud service for the team | A new technology or AWS service is involved |
| Cost, risk and customer impact are small. The size cut-off is TBD | Cost, risk or customer impact is large |
| The pattern has been done before | The review is going to ARC as R1 or R2 |

If any right-hand cell applies, use the full template. If in doubt, ask your SA. The minimum sections every design needs are in [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md). Tiny changes may qualify for the [fast lane](../00-delivery-workflow/fast-lane-hotfix-and-small-changes.md) and need no design at all.

## Template

```markdown
# Light design: <change name>

Header
- Author: TBD     Reviewer: TBD     Date: YYYY-MM-DD
- EWR: <link>     EWP: <link>     Door: two-way (confirm)     Cloud target: AWS / other

## 1. Problem and goal
<Two or three sentences. Who needs what, and the outcome. One line on what is out of scope.>

## 2. Approach
<How it works, in a short paragraph and an optional small diagram.>

## 3. Alternatives considered
<At least one other option and why it lost.>

## 4. Data, interfaces and security
<What data moves, which interfaces change, who can see what.>

## 5. Rollout, monitoring and rollback
<How it ships, how failure is seen, how to undo it.>

## 6. Risks and open questions
<The top risks and anything still unknown. Link the ROM estimate.>
```

## Guidance

- Keep it to one page. If it grows past two, switch to the full template.
- Write full sentences. A new engineer should read it in five minutes.
- Name the reviewer who did not write it.
- If Kiro or Copilot drafted any part, say so, and check every line. See [Kiro Spec-Driven Development](../07-ai-engineering/kiro-spec-driven-development.md): an approved design can seed `design.md`.
- If the review finds a one-way door, stop and move to the full template.

## Filled example (a made-up change)

```markdown
# Light design: Add a version field to the daily fare totals export

Header
- Author: SE (example)     Reviewer: SA (example)     Date: YYYY-MM-DD
- EWR: EWR-EXAMPLE-2     EWP: EWP-EXAMPLE-2     Door: two-way     Cloud target: AWS

## 1. Problem and goal
Other teams will read the export file. A version field lets us change the layout later without breaking them. Out of scope: any change to the data itself.

## 2. Approach
Add a "version" column set to 1 in the export job. Update the file description. No change to the schedule.

## 3. Alternatives considered
A separate metadata file was rejected because readers could miss it.

## 4. Data, interfaces and security
No new data. One new column. No change to who can read the file.

## 5. Rollout, monitoring and rollback
Deploy through the pipeline. The existing job alarm shows failures. Rollback is a redeploy of the previous version.

## 6. Risks and open questions
Risk: a reader fails on the new column. Mitigation: tell known readers before release. Open: who the readers are (to confirm). ROM: about 1 to 2 engineer-weeks (illustrative).
```

## Related pages

- [Template: Design Document (Narrative)](design-document-template.md)
- [Template: ROM Estimate](rom-estimate-template.md)
- [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md)
- [EWP: Engineering Work Plan](../00-delivery-workflow/ewp-engineering-work-plan.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
