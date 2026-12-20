---
title: "Template: AI Pilot Proposal"
labels: template, ai, pilot
status: draft
owner: TBD
---

Use this template to propose a time-boxed pilot of an AI capability, such as an LLM-assisted workflow, an agent or an AI developer tool. A pilot exists to answer a specific question with evidence, with bounded risk and cost, and ends with a decision to scale, change or stop. The governing policies are in [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md) and [AI Pilots and Innovation Process](../07-ai-engineering/ai-pilots-and-innovation.md). Copy the block below.

## In 60 seconds

- **Why it matters:** A pilot with no end date turns into a permanent shadow system. It can also leak sensitive data before anyone has checked it.
- **What you do:**
    1. Write a falsifiable hypothesis and stop criteria before choosing a tool.
    2. Cap users, data, time and cost; 4 to 8 weeks is typical.
    3. Classify the data; get security review first if it is restricted.
    4. Name an owner, a sponsor and a decision date.
    5. Plan the evaluation, and share negative results too.
- **Start with:** [AI Pilots and Innovation Process](../07-ai-engineering/ai-pilots-and-innovation.md) to learn the rules your pilot follows.

## How to use this template

- Write the hypothesis and the stop criteria before choosing a tool.
- Keep the pilot small: a defined user group, data scope and duration, typically 4 to 8 weeks.
- Classify the data involved. A pilot that touches restricted data or customer data needs security review before it starts.
- Name an owner, a sponsor and a decision date. Pilots without a decision date become permanent shadow systems.
- If the pilot may become a production dependency, treat it as a potential one-way door and note it per [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

## Pilots with Kiro or GitHub Copilot, and a lighter path

Kiro and GitHub Copilot are the tools in use today. A pilot of a new way of working with either one differs from a pilot of a new tool: the tool and its licence already exist, so the questions are about the practice (specs, steering files, hooks, review habits). Skip the vendor and licence sections, keep the hypothesis, data and stop criteria, and link [Kiro and Copilot Operating Model](../07-ai-engineering/kiro-and-copilot-operating-model.md) for the shared rules.

A lighter path keeps the pilot gate from slowing the AI-first goal. A pilot that uses an approved tool, no restricted or customer data, one team, no production access and no new spend can use a half-page version: hypothesis, owner, window, stop criteria and the data statement, sent to the AI corner for information instead of a gate. The limits for "no new spend" and "one team" are TBD. Anything outside those limits uses the full template.

The flow below shows the life of an AI pilot, from a falsifiable hypothesis to a decision to scale, iterate or stop.

```flow
title: Life of an AI pilot
caption: A pilot has an end date and a decision; early-stop triggers can halt it at any time. Click a stage for details.
stage: Hypothesis and stop criteria
  icon: flag
  purpose: Write a falsifiable hypothesis with a baseline, and the stop criteria, before choosing a tool.
  owner: Pilot owner
stage: Scope and data
  icon: shield
  purpose: Cap users, data, time and cost, with 4 to 8 weeks as typical, and classify the data involved.
  gate: Security review first if the pilot touches restricted or customer data
  link: 07-ai-engineering/ai-code-security-and-data-rules.md
stage: Approval
  icon: check
  purpose: Name an owner, a sponsor and a decision date and get the sponsor, security and ARC or AI governance decision.
  owner: Sponsor
  gate: A decision date is set
stage: Run the pilot
  icon: run
  purpose: Run within the window with a human approving every output that changes code, data or customers, and a mid-pilot review.
  gate: Early-stop triggers can halt it at any time
stage: Evaluate
  icon: chart
  purpose: Measure quality, productivity, safety, user sentiment and cost per task against the baseline.
  link: 07-ai-engineering/llm-application-engineering.md
stage: Decide
  icon: learn
  purpose: Scale if the metrics are met with no critical safety findings and an owner for operation is named; iterate on partial results; stop on a safety incident, cost above cap or no measurable gain.
  owner: Sponsor
  artifact: Final readout, including negative results
  link: 07-ai-engineering/ai-pilots-and-innovation.md
```

The template below has a section for each stage.

## Template

```markdown
# AI Pilot: <name>

Header
- Owner: TBD     Sponsor: TBD     Security reviewer: TBD     Date: YYYY-MM-DD
- Pilot window: YYYY-MM-DD to YYYY-MM-DD     Decision date: YYYY-MM-DD
- Technology Radar ring requested: Assess / Trial
- Door: two-way (pilot) / potential one-way if scaled

## Summary
Two or three sentences: the problem, the AI capability being tried, the users,
the duration and the decision to be made at the end.

## Problem and hypothesis
Who has the problem and how big is it today (time spent, error rate, cost,
cycle time, with a baseline)? State a falsifiable hypothesis: "If engineers use
X for Y, we will reduce Z by at least N percent without increasing defects."

## Scope
Users and number; workflows included; systems and repositories; explicit
exclusions (for example no production data, no customer data, no automated
merge). Duration and checkpoints.

## Approach and solution
Tool, model or vendor and version (TBD); how it is integrated; human review
points (a person approves every output that changes code, data or customers);
prompts or configuration under version control; fallback if the tool is
unavailable. If you build rather than buy, link the design document.

## Data and security
Data classification of inputs and outputs; where data is sent and stored; vendor
terms on retention and training use; secrets and credentials handling;
access controls and audit logging; privacy and legal review (TBD); IP and
licensing considerations for generated content. Agent permissions and tool
scopes are least-privilege, per
[Agent and Tool Guardrails](../07-ai-engineering/agent-and-tool-guardrails.md).

## Evaluation plan
| Measure | Baseline | Target | Method | Owner |
|---------|----------|--------|--------|-------|
| Quality (accuracy, defect rate, rework) | TBD | TBD | Evaluation set or review sampling | TBD |
| Productivity (cycle time, throughput) | TBD | TBD | Before and after comparison, control group if possible | TBD |
| Safety (policy violations, leakage, hallucination rate) | TBD | Zero critical | Red-team and sampling | TBD |
| User sentiment | TBD | TBD | Survey at weeks 2 and 6 | TBD |
| Cost per task | TBD | TBD | Usage and invoice | TBD |
Evaluation design: sample sizes, golden test set, blind review, how you avoid
confirmation bias. See [LLM Application Engineering and Evals](../07-ai-engineering/llm-application-engineering.md).

## Risks and mitigations
| Risk | Likelihood | Impact | Mitigation | Owner |
|------|-----------|--------|------------|-------|
| Sensitive data exposure | TBD | TBD | Data scope limits, redaction | TBD |
| Incorrect or fabricated output accepted | TBD | TBD | Mandatory review, tests | TBD |
| Over-reliance, skill erosion | TBD | TBD | Guidelines, sampling | TBD |
| Vendor lock-in, cost growth | TBD | TBD | Abstraction, spend cap | TBD |
| Licensing or IP issues | TBD | TBD | Legal review | TBD |

## Cost
Pilot cost (licenses, usage, engineering time) with a hard cap of TBD; projected
cost at full scale with assumptions; who funds it.

## Success, stop and scale criteria
Scale if: <metrics met, no critical safety findings, owner for operation named>.
Iterate if: <partial results, specific change to test>.
Stop if: <criteria such as a safety incident, cost above cap, no measurable gain>.
Early-stop triggers apply at any time and halt the pilot immediately.

## Path to production
If it succeeds: ORR, security review, support model, training, radar ring change,
ADR, ongoing evaluation and monitoring plan. If it stops: data deletion, access
removal, lessons shared.

## Communication and learning
Weekly update owner; mid-pilot review; final readout date and audience;
publication of results (including negative results) in the engineering channel.

## Approval
Sponsor, security, legal (if applicable) and ARC or AI governance decision, date,
conditions.
```

## Review checklist

| Check | Pass condition |
|-------|----------------|
| Falsifiable hypothesis | Baseline and target exist |
| Bounded | Users, data, time and cost are capped |
| Human in the loop | Review points defined; no unreviewed production change |
| Data classified | Security review complete before data flows |
| Stop criteria | Written and agreed in advance |
| Decision date | A named person decides at the end |
| Results shared | Positive and negative outcomes published |

## Related pages

- [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md)
- [AI Pilots and Innovation Process](../07-ai-engineering/ai-pilots-and-innovation.md)
- [AI-SDLC](../07-ai-engineering/ai-sdlc.md)
- [Technology Radar](../06-architecture-governance/technology-radar.md)
- [Template: RFC](rfc-template.md)
- [Templates](_index.md)
