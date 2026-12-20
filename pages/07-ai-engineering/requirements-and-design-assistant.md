---
title: Requirements and Design Assistant (Pilot Spec)
labels: ai, knowledge, requirements, design, pilot
status: draft
owner: TBD
---

This page is a pilot spec for a tool that does not exist yet. Solution Engineers (SEs), Solution Architects (SAs) and program managers would attach the knowledge they already have: past EWRs, EWPs, design documents, runbooks, ADRs and the glossary. An AI would then draft the requirement document and the change-design document for a new EWP, and anyone could ask a question and get an answer with links to the source documents, without having to find the right person first. We write the spec before building anything so ARC can decide what to try, with what data, and how we will know it worked.

> **Tenet:** The assistant drafts and answers from our own documents, shows its sources, and says "I do not know" when it cannot find one. A named human approves every draft before it becomes an EWP.

## In 60 seconds

- **Why it matters:** A new SE (an engineer who drafts plans and designs) can wait two days for an answer that sits in an old design document. A tool that answers confidently from a stale document does harm faster.
- **What you do:**
    1. Write scope, users, non-goals and a baseline before any build.
    2. Ingest only sources with an owner, a data class and a review date.
    3. Mirror access: users see answers only from documents they can open.
    4. Cite title, link and date on every answer; say "I do not know" otherwise.
    5. Mark drafts "AI draft"; a named SE or SA approves before they become an EWP.
- **Try it:** List five documents an SE would need. For each, write the owner, data class and last-reviewed date (no tool needed).
- **Start with:** [AI Pilots and Innovation Process](ai-pilots-and-innovation.md), for how to run this as a small, time-boxed pilot.

## Why this matters

A new SE is asked how the billing capability handles retries. The answer is in a design document from two years ago, in a runbook, and in the head of one SA who is on leave. The SE waits two days or guesses. The same gap shows up when drafting an EWP: the SE starts from a blank page although three similar EWPs exist. A tool that finds the right documents, drafts from them and cites them saves that time. A tool that answers confidently from a stale or wrong document does harm faster than a person would. This spec is about getting the first and avoiding the second.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | The pilot has a written scope, named users, non-goals and a baseline for each success metric before any build starts | Pilot proposal using the [AI Pilot Proposal](../09-templates/ai-pilot-template.md); ARC record |
| Must | Every knowledge source has a named owner, a classification, a last-reviewed date and an in/out decision before ingestion | Source register; ingestion checklist |
| Must | Access control mirrors the source: a user only gets answers drawn from documents they could open directly | Access test with two users of different permissions; security review |
| Must | Every answer cites the source documents it used, with title, link and last-reviewed date; if no source supports an answer, the assistant says it does not know | Evaluation set with unanswerable questions; spot checks |
| Must | Drafts of requirement and design documents are marked as AI drafts and become an EWP only after a named SE or SA reviews and approves them | EWP record shows approver; draft label present |
| Must | Data classified above the allowed level, customer data and secrets are never ingested, and the data path follows the [AI Code Security and Data Rules](ai-code-security-and-data-rules.md) | Source register; security review; ingestion scan |
| Should | Users can flag a wrong or stale answer in one click; flags reach the source owner and are triaged weekly during the pilot | Feedback log; triage record |
| Should | The pilot reports its metrics each phase and ends with a go, change or stop decision recorded by ARC | Pilot review notes; ARC decision log |

## How it works

### Problem and users

| User | Job to be done | What they need from the tool |
|------|----------------|------------------------------|
| SE | Draft the plan and design for an EWR | A first draft built from similar past work, with sources |
| SA | Check a design against past decisions and standards | Related ADRs and designs, with a list of conflicts |
| Program manager | Understand what exists before writing or triaging an EWR | Plain-language answers about capabilities, status and past work |
| New joiner | Learn how a system works | Answers with links to read further |

### Scope and non-goals

In scope for the pilot: question answering over approved sources, and drafts of the requirement document and the change-design document for the EWP. See [EWP: Engineering Work Plan](../00-delivery-workflow/ewp-engineering-work-plan.md) and [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md) for what those documents must contain.

Non-goals:

- Not a decision maker. It does not approve designs, set priority or produce the final ROM.
- Not a code generator. Build work follows [Kiro Spec-Driven Development](kiro-spec-driven-development.md).
- Not a replacement for asking people. It helps people ask better questions.
- Not a store of customer data.

### Shape of the tool

The flow below shows how a document becomes a cited answer or draft and reaches a human for approval; EWP means engineering work plan.

```flow
title: Requirements and design assistant
caption: Every answer shows its sources and their dates; no source means I do not know. Click a stage for details.
lanes: Sources | Assistant | Human
stage: Source documents
  lane: Sources
  icon: doc
  purpose: Past EWRs, EWPs, design documents, runbooks, ADRs and the glossary are the only material the assistant may use.
  owner: Named source owners
stage: Ingestion
  lane: Sources
  icon: check
  purpose: A document enters only if it has an owner, a recorded data class, a last-reviewed date and no secrets or customer data.
  gate: Access mirrors the source
stage: Search index
  lane: Assistant
  icon: code
  purpose: Chunks keep their source metadata and each document's permissions.
stage: Cited answer or draft
  lane: Assistant
  icon: ai
  purpose: The assistant answers and drafts from retrieved sources with title, link and date, and says I do not know when no source supports an answer.
  artifact: Draft labelled AI draft, with sources and assumptions
stage: Human review
  lane: Human
  icon: people
  purpose: A named SE or SA reads, edits and approves the draft before it becomes an EWP.
  owner: SE or SA
  gate: Only an approved draft enters the EWP
stage: Feedback to the source owner
  lane: Human
  icon: learn
  purpose: A wrong or out of date flag goes to the source owner, who fixes the source; the failed question is added to the evaluation set.
```

### Architecture options

We have not chosen. Compare these before deciding.

| Option | What it is | Strengths | Concerns |
|--------|-----------|-----------|----------|
| A. Build on Kiro and AWS Bedrock knowledge bases | Our own retrieval over our sources, using managed AWS services | Data stays in our accounts; fits the AWS-first standard; control over access and logs | We own the work; features and limits to verify |
| B. Off-the-shelf enterprise search or assistant | A vendor product connected to our document stores | Fast to start; less to build | Data leaves our boundary unless verified; limited control of citations and rules; licence cost |
| C. Hybrid | Off-the-shelf for search, our own layer for drafting rules and approval | Balance | Two things to keep in step |

Vendor specifics, such as which Kiro or Bedrock features exist, how access control is passed through, supported file types, regions and prices, are all verify items. Do not assume them. Use the pilot process in [AI Pilots and Innovation Process](ai-pilots-and-innovation.md) to test the options on a small source set.

### Knowledge ingestion rules

A document enters the index only if it passes these checks. Keep the answers in a source register.

| Check | Rule |
|-------|------|
| Owner | A named person or team owns the source and agrees to its use |
| Classification | The data class is recorded and is not above what the tool is approved for (TBD by security) |
| Freshness | Each document has a last-reviewed date; documents past a set age (TBD) are flagged or excluded |
| Content | No secrets, no customer personal data, no unreleased commercial terms unless approved |
| Access | The index keeps each document's permissions; a user never sees text from a document they cannot open |
| Removal | When a source is deleted or restricted, it leaves the index within a set time (TBD) |

### Answer rules

1. Answer only from retrieved sources. Do not fill gaps from general model knowledge without saying so.
2. Cite each claim with the document title, link and last-reviewed date.
3. If sources conflict, show both and say they conflict. Prefer the newer approved one and flag it.
4. If nothing supports an answer, say "I do not know" and suggest who owns the area, from the source register.
5. Never invent names, numbers, dates or system details.
6. Warn when the best source is older than the freshness limit.

### Drafting and approval

The assistant drafts from the EWR text and similar past EWPs and designs. The draft carries an "AI draft" label, a list of the sources it used and a list of assumptions it made. The SE or SA reads it, edits it and approves it. Only then does it enter the EWP. The approver is accountable, not the tool. This follows the human-in-the-loop rule in [AI-First Across the Delivery Workflow](ai-first-across-the-delivery-workflow.md) and [AI-SDLC](ai-sdlc.md).

### Feedback loop

Each answer has a "wrong or out of date" button. The flag goes to the source owner with the question, the answer and the cited source. The owner fixes the source, or marks the flag as a tool error. Fixed sources are re-indexed. The weekly triage also adds the failed question to the evaluation set so the same mistake is caught later. See [LLM Application Engineering and Evals](llm-application-engineering.md).

### Success metrics (illustrative, baselines TBD)

| Metric | What it tells us | Baseline |
|--------|------------------|----------|
| Time from EWR to first reviewed draft | Does it save drafting time | TBD, measure before the pilot |
| Share of answers rated correct by the source owner | Quality | TBD |
| Share of answers with at least one valid citation | Grounding | TBD |
| Correct "I do not know" rate on unanswerable test questions | Honesty | TBD |
| Questions answered without contacting a person | The original goal | TBD |
| Share of drafts approved with only minor edits | Draft usefulness | TBD |
| Stale or wrong answers flagged per week | Source health | TBD |

### Risks

| Risk | Control |
|------|---------|
| Stale documents give wrong answers | Show source date; freshness limit; owner reviews on a schedule |
| Leaked data through the index | Ingestion rules; mirrored access; no customer data; logging; security review |
| Over-trust: people paste answers without checking | Citations on every answer; "AI draft" label; approval step; training in the pilot |
| Wrong answer spreads before it is found | Feedback button; weekly triage; fast re-index |
| Knowledge owners feel replaced | Position as fewer repeat questions; owners see what is asked of their area |
| Prompt injection from document text | Treat documents as data, not instructions; see [Agent and Tool Guardrails](agent-and-tool-guardrails.md) |

### Pilot plan

| Phase | What | Exit check |
|-------|------|-----------|
| 1. Read-only Q&A | One team, a small approved source set, questions only, no drafting | Evaluation set passes the agreed bar; no access or data issues |
| 2. Drafting | Same team; draft requirement and design documents for real EWRs, with SE or SA approval | Metrics reported against baseline; reviewers say drafts save time |
| 3. Widen | Add teams and sources; owners and feedback loop running | ARC go, change or stop decision |

The bars for each exit check are TBD and set before phase 1 starts.

### Decisions for ARC

1. Which architecture option, A, B or C, goes into phase 1?
2. Which data classes and which first sources are allowed?
3. Who owns the tool, and who owns each source?
4. What freshness limit applies, and what happens to documents past it?
5. Which team pilots first?
6. What are the exit bars and baselines for each phase?
7. Budget and licence approvals, if any.
8. Does the pilot need a security and legal review before phase 1?

## Anti-patterns

> **Anti-pattern:** Ingesting every shared drive on day one "so it knows everything". Nobody owns the content, and the first leak or stale answer ends the pilot.

- Answers without sources, or sources without dates.
- A single service account that can read all documents, so everyone sees everything.
- Auto-publishing drafts into the EWP without a named approver.
- Measuring only usage and not whether answers were correct.
- Treating a fluent answer as a verified one.

## Review questions a Bar Raiser will ask

- Who owns each source, and when was it last reviewed?
- Show me a user without access to a document asking about it. What do they get?
- Show me an unanswerable question. Does the tool say "I do not know"?
- Who approved the last ten drafts, and what did they change?
- What was the baseline, and what moved?

## Related pages

- [EWP: Engineering Work Plan](../00-delivery-workflow/ewp-engineering-work-plan.md)
- [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md)
- [EWR Intake and Triage](../00-delivery-workflow/ewr-intake-and-triage.md)
- [AI-First Across the Delivery Workflow](ai-first-across-the-delivery-workflow.md)
- [AI Pilots and Innovation Process](ai-pilots-and-innovation.md)
- [AI Code Security and Data Rules](ai-code-security-and-data-rules.md)
- [LLM Application Engineering and Evals](llm-application-engineering.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [AI Agent Operating Model](ai-agent-operating-model.md)
