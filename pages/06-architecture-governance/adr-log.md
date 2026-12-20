---
title: ADR Log
labels: governance, adr, decisions
status: draft
owner: TBD
---

An Architecture Decision Record (ADR) is a short, immutable note capturing one decision: the context, the options, the choice and the consequences. Design documents explain a whole system and are rewritten as it evolves; ADRs are the durable memory of why a specific choice was made. The ADR Log is the indexed collection of all ADRs. This page defines how ADRs are numbered, stored and moved through their lifecycle, and holds the index.

> **Tenet:** If a decision is not written down, it will be made again, usually differently, by someone who does not know why the first one was made.

## In 60 seconds

- **Why it matters:** Chat threads expire, and so do the reasons behind a choice. Months later a new engineer reopens the debate and burns weeks.
- **What you do:**
    1. File an Architecture Decision Record (ADR) within 5 business days of an R1, R2 or one-way decision.
    2. Copy the ADR template and take the next four-digit number.
    3. List real alternatives, any dissent and a revisit trigger.
    4. Never edit an accepted ADR; write a new one that supersedes it.
- **Start with:** [Template: ADR](../09-templates/adr-template.md), to write your record in minutes.

## Why this matters

Eighteen months after a team chose an eventually consistent store, a new engineer proposes a migration to a strongly consistent one, spending three weeks on a design. The original reason (a measured write rate that the strongly consistent option could not sustain at acceptable cost) was only in a chat thread that has since expired. A two-page ADR would have ended the debate in ten minutes, or shown precisely which assumption had changed.

ADRs also give the ARC an audit trail. When a standard is questioned, or an incident traces back to a decision, the log answers "who decided, with what evidence, and with what known risks".

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every R1 and R2 decision, and every one-way door, has an ADR filed within 5 business days of the decision. | Review register cross-check; monthly ADR completeness report |
| Must | ADRs use the [ADR template](../09-templates/adr-template.md) and a sequential identifier of the form `ADR-NNNN` (four digits, never reused). | Repository naming check; template field validation |
| Must | ADRs are stored as Markdown in the TBD repository under `adr/`, one file per ADR, and are indexed in this log. | Repository structure CI check |
| Must | An accepted ADR is never edited except for status, links and typo fixes; changes of direction are made by a new ADR that supersedes the old one. | Repository history review; protected-path rule |
| Should | Each ADR names the door classification, deciders, dissent and a revisit trigger. | Template required fields |
| Should | The index in this log is regenerated from ADR front matter at least weekly. | Automation job status (TBD) |
| Should | Proposed ADRs not decided within 30 days are closed or escalated by the owner. | Stale-ADR report |
| Must | Every Deprecated or Superseded ADR links to its replacement or states why none exists. | Index lint |

## How it works

### Numbering and storage

- Identifier: `ADR-0001`, `ADR-0002`, ... assigned sequentially by the log maintainer (ARC secretary, TBD) at the moment the ADR is opened as Proposed. Numbers are never reused, even for withdrawn ADRs.
- File name: `adr/ADR-0042-use-event-stream-for-order-history.md`. The slug is lowercase, hyphenated, imperative.
- Location: a single repository (TBD) so that history, review and search are uniform. Team-local ADRs are allowed in team repositories only for R3 decisions, and must be mirrored into the index.
- Front matter on every ADR:

```text
id: ADR-0042
title: Use an event stream for order history
status: Accepted
date: 2026-03-10
deciders: TBD
door: one-way
supersedes: ADR-0017
superseded-by:
tags: data, messaging
review-trigger: write throttling above 1 percent for 7 days
```

- One decision per ADR. Compound decisions are split, with links between them.
- Link the ADR from the design document, the code or infrastructure repository README, and the ticket.

### Lifecycle

The flow below shows how an ADR moves from a proposal to its end state, where only the status of an accepted ADR ever changes.

```flow
title: The life of an ADR
caption: An accepted ADR is never rewritten; a change of direction becomes a new ADR that supersedes it.
stage: Proposed
  icon: doc
  purpose: The author drafts the ADR with the next four-digit number and it is open for comment, with a target decision within 30 days.
  owner: Author
  artifact: ADR-NNNN file in the adr folder
  gate: Decided by the named decider, or by the ARC for R1
stage: Accepted
  icon: check
  purpose: The decision is in effect and the body of the ADR is immutable except for status, links and typo fixes.
  owner: Decider named in the ADR
  artifact: Accepted ADR in the index
  detail: Proposed can instead end as Rejected (kept, to prevent re-litigating) or Withdrawn (reason recorded by the author).
stage: Deprecated
  icon: flag
  purpose: The decision is no longer recommended and nothing replaces it; existing uses are tolerated per the migration plan.
  owner: Decider or ARC
  artifact: Updated status
stage: Superseded
  icon: review
  purpose: A newer ADR replaces this one; both link to each other and the old ADR stays readable.
  owner: ARC secretary
  artifact: Two-way links between old and new ADR
  gate: Every Deprecated or Superseded ADR links to its replacement or states why none exists
```

Rejected and Withdrawn ADRs keep their numbers, because numbers are never reused.

| Status | Meaning | Who sets it | Notes |
|--------|---------|-------------|-------|
| Proposed | Drafted, under review | Author | Open for comment; target decision within 30 days |
| Accepted | Decision made and in effect | Decider named in the ADR; ARC for R1 | Immutable body |
| Rejected | Considered and declined | Decider | Kept: prevents re-litigating |
| Withdrawn | Author pulled it | Author | Reason recorded |
| Deprecated | No longer recommended, nothing replaces it | Decider or ARC | Existing uses tolerated per migration plan |
| Superseded | Replaced by a newer ADR | ARC secretary | Links both ways; old ADR remains readable |

### What deserves an ADR

| Write an ADR | Do not write an ADR |
|--------------|---------------------|
| Selection of datastore, messaging, language or framework for a new system | Renaming a variable or small refactors |
| Choice affecting more than one team | Config values that are reversible in minutes |
| Public API or event contract shape | Library patch upgrades |
| Deviation from a standard or Technology Radar ring | Choices already fixed by a standard (cite the standard) |
| Reversal cost above 2 engineer-weeks | |
| A decision that surprised a reviewer | |

### Index

The index below is regenerated from front matter. The rows are examples that demonstrate the format and are not real decisions.

| ID | Title | Status | Door | Date | Owner | Supersedes | Link |
|----|-------|--------|------|------|-------|------------|------|
| ADR-0001 (EXAMPLE) | Adopt narrative design documents for R1 and R2 changes | Accepted | Two-way | EXAMPLE 2026-01-15 | TBD | None | TBD |
| ADR-0002 (EXAMPLE) | Use a managed relational database for order data | Accepted | One-way | EXAMPLE 2026-02-03 | TBD | None | TBD |
| ADR-0003 (EXAMPLE) | Publish domain events to a schema-registered stream | Accepted | One-way | EXAMPLE 2026-02-20 | TBD | None | TBD |
| ADR-0004 (EXAMPLE) | Standardize on structured JSON logging | Accepted | Two-way | EXAMPLE 2026-03-04 | TBD | None | TBD |
| ADR-0005 (EXAMPLE) | Replace cron-based batch with scheduled workflow engine | Proposed | Leaning one-way | EXAMPLE 2026-03-18 | TBD | None | TBD |
| ADR-0006 (EXAMPLE) | Move order data to a document store | Rejected | One-way | EXAMPLE 2026-03-25 | TBD | None | TBD |
| ADR-0007 (EXAMPLE) | Use cell-based deployment for the notification platform | Accepted | One-way | EXAMPLE 2026-04-08 | TBD | None | TBD |
| ADR-0008 (EXAMPLE) | Retire the legacy batch API in favor of event stream | Superseded | One-way | EXAMPLE 2026-04-22 | TBD | ADR-0002 | TBD |

All rows above are EXAMPLE entries. Replace them with real ADRs and delete this notice when the first real ADR is filed.

### Review cadence

- Weekly: the secretary reviews new and stale Proposed ADRs.
- Quarterly: the ARC samples 10 accepted ADRs, checks that revisit triggers were evaluated, and notes ones that need re-opening.
- Annually: Deprecated and Superseded ADRs older than 3 years are archived to a separate index folder (never deleted).

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Central repository for all ADRs | Searchability and governance matter | Teams will not contribute across repositories | One more repo to maintain |
| ADRs next to the code | Narrow, code-specific decisions | Decisions span multiple repositories | Fragmented discovery |
| Lightweight (half page) | R3, two-way decisions | One-way decisions | Missing context later |
| Full ADR with alternatives and consequences | One-way and R1 | Trivial choices | 1 to 2 hours of writing |
| Wiki page rather than Markdown file | Heavy collaboration and comments | Need immutability and review history | Edit history is weaker |

## Anti-patterns

> **Anti-pattern:** Retroactive ADRs written after something breaks. The record must come at decision time, when options and uncertainties are known.

- **Editing history.** Rewriting an accepted ADR to match what happened erases the reasoning. Supersede instead.
- **ADR as design doc.** An ADR that is ten pages and describes the whole system. Link to the design instead.
- **No alternatives.** An ADR that lists one option is a justification, not a decision.
- **Unowned index.** A log nobody maintains decays in a quarter.
- **Orphan ADRs.** Decisions with no link from the code or design.
- **Reusing numbers.** Breaks references in chat, tickets and code comments.

## Worked example

An ADR written for a hypothetical decision (the content is illustrative):

```text
ADR-0099 (EXAMPLE): Use cell-based deployment for the notification platform
Status: Accepted    Door: one-way    Date: EXAMPLE
Deciders: TBD       Dissent: one reviewer preferred a single region pool

Context: A single shared fleet means a bad deploy affects all customers.
Target blast radius per incident is 10 percent of customers.

Options considered:
  A. Single shared fleet (simplest; blast radius 100 percent)
  B. Cells of about 10 percent of tenants each with static routing
  C. Per-tenant fleets (strongest isolation; cost 4x)

Decision: B, with a routing layer that can move a tenant between cells.

Consequences: +blast radius bounded; +staged rollouts per cell.
  -routing layer is a new critical component; -about 15 percent more cost.
Reversal cost: 8 to 12 engineer-weeks, because tenants map to cells in
  customer-visible endpoints.
Revisit trigger: more than 40 cells, or routing layer incidents above 2 per quarter.
```

## Review questions a Bar Raiser will ask

- Is there an ADR for each one-way decision in this design, and is it linked?
- Does the ADR list real alternatives with reasons for rejection?
- Are the consequences honest, including the negative ones?
- Is there a revisit trigger, and is someone accountable for watching it?
- Has the ADR been superseded rather than edited when direction changed?
- Does the index match the repository?

## Related pages

- [One-Way and Two-Way Doors](one-way-and-two-way-doors.md)
- [Design Review Process](design-review-process.md)
- [Technology Radar](technology-radar.md)
- [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md)
- [Documentation Standards](../01-engineering-practices/documentation-standards.md)
- [Template: ADR](../09-templates/adr-template.md)
