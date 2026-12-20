---
title: Design Documents and ROM Estimates
labels: delivery-workflow, design, estimation
order: 5
status: draft
owner: TBD
---

Every EWP needs a design document and an estimate. This page sets the minimum for both. The design document says what will be built and why. The ROM estimate says roughly how long it will take and how sure we are. ROM is a rough-order-of-magnitude estimate: a range, not a promise.

> **Tenet:** An estimate is a range with reasons. A single number hides what we do not know.

## In 60 seconds

- **Why it matters:** A single date hides what you do not know. When an assumption breaks, the team is late and nobody can say why.
- **What you do:**
    1. Write a short design document from the template before building.
    2. Size each part as low, expected and high.
    3. Write your assumptions and pick a confidence level.
    4. List at least three re-estimate triggers.
    5. Send any one-way door to the Architecture Committee (ARC) first.
- **Start with:** [Design Document Template](../09-templates/design-document-template.md) to get the minimum sections ready to fill.

## Why this matters

A team estimates "six weeks" for a feature. Nobody writes down that the estimate assumes an existing API will not change. The API changes in week three. The team is now late and nobody can say why. The plan said six. The truth was "four to ten, if the API holds".

A range with assumptions would have told leadership what to watch. It would also have told the team when to re-estimate.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every EWP links a design document that has the minimum sections in this page. | Design document template; EWP plan review checks the link |
| Must | The design document states its door classification and the cost of reversing the decision. | Header field in the [design document template](../09-templates/design-document-template.md) |
| Must | Every ROM estimate is a range with low, expected and high values. A single number is not accepted. | ROM template fields; plan review |
| Must | Every ROM estimate lists its assumptions and a confidence level of High, Medium or Low. | ROM template fields |
| Must | Every ROM estimate lists its re-estimate triggers. | ROM template field; checked at plan review |
| Must | A design with a one-way door goes to ARC as an R1 review before build starts. | ARC intake record; see [Design Review Process](../06-architecture-governance/design-review-process.md) |
| Should | A Bar Raiser reviews any design that meets a trigger listed below. | Bar Raiser assignment on the review record |
| Should | The estimate is revisited after the design is approved and after any trigger fires. The new range is saved next to the old one. | ROM history log in the estimate document |

## The minimum design document

Use the [Design Document Template](../09-templates/design-document-template.md). It is the full guide. The minimum below applies even to small designs.

| Section | What it must answer |
|---------|---------------------|
| Context | What problem, for whom, linked EWR and EWP |
| Goals and non-goals | What this does and does not do |
| Door classification | One-way, two-way or mixed, with reversal cost |
| Proposed design | How it works, with a simple diagram |
| Alternatives | At least one other option and why it lost |
| Data and interfaces | What data moves, which APIs change |
| Security and privacy | Who can see what, and which risks |
| Operations | How it will be monitored, rolled out and rolled back |
| Cloud target | Where it runs. AWS is the default target. |
| AI use | Where AI helped, and who checked it. See [AI-SDLC](../07-ai-engineering/ai-sdlc.md). |
| Open questions | What is still unknown |

Write in full sentences. Use short diagrams. Aim for a document that a new engineer can read in fifteen minutes.

## A simple ROM method

ROM means a ballpark estimate (the letters stand for rough order of magnitude). It is meant to be quick. Use these steps.

```diagram
title: How to build a ROM estimate
stages: List ~ break work into parts | Size ~ low, expected, high per part | Add ~ add parts and overhead | Say ~ write assumptions | Rate ~ pick confidence | Watch ~ list re-estimate triggers
band: Output is a range, never a single date
```

1. **List the parts.** Use the decomposition from the EWP.
2. **Size each part three ways.** Give a low, expected and high value in engineer-weeks. The low is what happens if all goes well. The high is what happens if the usual problems show up.
3. **Add them up.** Sum the lows, the expected values and the highs. Add overhead for review, testing and handoff. The overhead share is TBD: set it per team using past data.
4. **Write the assumptions.** Each assumption is a sentence you hope is true.
5. **Pick a confidence level.** Use the table in the next section.
6. **List re-estimate triggers.** These are events that make the range wrong.

### Confidence levels

| Level | Meaning | Typical spread of low to high |
|-------|---------|-------------------------------|
| High | Similar work done before, few unknowns | Narrow |
| Medium | Some new parts, a few unknowns | Moderate |
| Low | New technology or unclear requirement | Wide. Plan a spike first. |

The spread ratios are TBD. Teams should calibrate them from their own ROM accuracy history. See [Workflow Metrics](workflow-metrics.md).

### Re-estimate triggers

Write at least three. Common ones are below.

- A listed assumption turns out false.
- The scope in the EWR changes.
- A dependency slips by more than one week. The one-week figure is illustrative.
- The design review changes the approach.
- A spike reveals a bigger unknown.
- Actual work passes the high value for any part.

When a trigger fires, re-estimate and tell the TPM. Do not wait for the next PI planning.

### Sample ROM table

This example is invented to show the format.

| Part | Low (weeks) | Expected | High |
|------|-------------|----------|------|
| Extraction job | 1 | 2 | 4 |
| Summary table | 0.5 | 1 | 2 |
| Export file | 0.5 | 1 | 2 |
| Review, test, handoff | 1 | 1.5 | 3 |
| **Total** | 3 | 5.5 | 11 |

Confidence: Medium. Assumptions: source schema is stable; access is granted within five working days. Triggers: schema change; access delay over one week; any part passing its high value.

The width of the range is the message. Three to eleven weeks is honest.

## When a Bar Raiser or ARC review is needed

| Situation | Review |
|-----------|--------|
| The design has a one-way door | ARC R1 review |
| A new technology or a new AWS service for the team | Bar Raiser |
| Cost, risk or customer impact is large. The size cut-off is TBD. | Bar Raiser, and ARC if advised |
| Work touches shared data contracts or other teams' APIs | Bar Raiser |
| Migration of an Azure workload to AWS | Review against the [Migration Playbook](../06-architecture-governance/migration-playbook.md) |
| None of the above | Peer review in the plan review |

See [Bar Raising](../06-architecture-governance/bar-raising.md), [Design Review Process](../06-architecture-governance/design-review-process.md) and the [Architecture Committee](../08-operating-rhythm-and-metrics/architecture-committee.md). Record any lasting decision in the [ADR Log](../06-architecture-governance/adr-log.md).

## Using AI on designs and estimates

AWS Kiro and GitHub Copilot can draft design sections, suggest alternatives and flag missing assumptions. They can also invent facts. The rules are in the [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md). In short, the SA or SE reads every line, checks every number, and owns the result. AI output is never the estimate itself.

## Worked example

An SA drafts a design for the fare totals export. The classification is two-way with one one-way part: the format of the export file, which other teams will start reading. The SA asks a Bar Raiser to review only that part. The Bar Raiser asks for a version field in the file. The design is updated. The first ROM is 3 to 11 weeks (the sample table above), Medium confidence. After the design review, the extraction part is clearer, so the SE re-estimates its high value.

The sample ROM estimate was re-estimated once after the design review, and the block below compares the two versions of its high values.

```compare
title: The same estimate before and after the design review
caption: Example numbers from the sample table above, in engineer-weeks; the range narrowed from 3 to 11 down to 3 to 10.
left: Before design review
right: After design review
item: Extraction job, high value | 4 | 3 | weeks
item: Total, high value | 11 | 10 | weeks
```

Both versions are kept in the history log, and the TPM sees the change in the next update.

## Try it

1. Pick a piece of work your team will start soon.
2. Write low, expected and high for each part.
3. Write three assumptions and three triggers. Share them with your TPM.

## Anti-patterns

> **Anti-pattern:** Giving a single date because the Program team asked for one, and hiding the range.

- Padding every estimate by the same fixed percentage.
- Writing a design that has no alternatives.
- Treating ROM as a commitment.
- Never re-estimating after the design changes.
- Using AI output as the design with no human check.

## Review questions

- What is the one-way door in this design?
- What is the weakest assumption in the estimate?
- Which trigger would you notice first?
- Who reviewed this who did not write it?
- What would we do differently if the high value happened?

## Related pages

- [Delivery Workflow: From PI to Production](_index.md)
- [EWP: Engineering Work Plan](ewp-engineering-work-plan.md)
- [Capabilities and Work Items](capabilities-and-work-items.md)
- [Design Document Template](../09-templates/design-document-template.md)
- [Requirements and Estimation](../02-system-design/requirements-and-estimation.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
