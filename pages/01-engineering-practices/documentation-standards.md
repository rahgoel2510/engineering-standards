---
title: Documentation Standards
labels: documentation, narratives, runbooks, engineering-practices
order: 8
status: draft
owner: TBD
---

Documentation is how decisions, operations and knowledge outlive the people who made them. The goal is not more documents; it is the right few, with clear owners, kept next to the thing they describe, and written as narrative where reasoning matters. This page defines which documents are mandatory, where they live, how they stay fresh, and the writing standards we expect, including the preference for written narratives over slide decks for decisions.

> **Tenet:** Writing is thinking. A decision that cannot be written down clearly is not yet a decision.

## In 60 seconds

- **Why it matters:** A stale runbook cost one team 90 minutes during an outage. It described a database that had already been migrated.
- **What you do:**
    1. Give each service repository a README with owner, build, deploy and dashboard links.
    2. Write a narrative design doc before building any new service.
    3. Record big decisions as short architecture decision records (ADRs).
    4. Give every paging alarm a runbook, and have a non-author test it.
    5. Name an owner for each doc, and review operational docs every 6 months.
- **Start with:** [Template: Design Document (Narrative)](../09-templates/design-document-template.md), to draft your first narrative.

## Why this matters

A key service is owned by two engineers. One leaves; the other is on leave when a cache stampede takes the service down. The runbook is a wiki page last edited 22 months ago and describes a database that was migrated. The on-call spends 90 minutes reconstructing how the system works. The documentation existed and was useless: nothing tied it to the code, nobody owned it, and no one noticed it had rotted.

## The standard

| Level | Statement | Verified by |
|---|---|---|
| Must | Each service repository has a README with purpose, owner, how to build and run, how to deploy, and links to dashboards, runbooks and design docs. | CI check for required README sections; repo template |
| Must | Any new service, one-way-door change or cross-team API change has a narrative design document reviewed before build. | Design review gate; doc link in ticket |
| Must | Significant architecture decisions are recorded as ADRs in the repo or the ADR log. | ADR directory lint; review sampling |
| Must | Every alarm that pages has a runbook with symptoms, impact, diagnosis steps, mitigations and escalation. | Alarm-to-runbook link check in IaC |
| Must | Public and internal APIs have a machine-readable specification (OpenAPI, AsyncAPI, protobuf or schema registry entry) that is the source of truth and tested against the implementation. | Contract tests in CI; spec lint |
| Should | Docs live in version control alongside the code they describe (docs-as-code) and change in the same PR as the behavior they document. | PR template check; CODEOWNERS on docs paths |
| Should | Every document has a named owner and a last-reviewed date; operational docs are reviewed at least every 6 months. | Doc freshness report; stale-doc bot |
| Must | Documents contain no secrets, credentials or unmasked personal data. | Secret scan on docs repos |
| Should | Decisions are written as narratives of up to 6 pages with a one-page summary, not as slide decks. | Design review intake |

## How it works

### The mandatory document set

The documents answer three questions in order (why we build it, how it works, how we run it), with the README tying them together; the flow shows the set, including the press release and FAQ (PRFAQ), architecture decision records (ADRs), the production readiness review (ORR) and correction of errors (COE) records.

```flow
title: The mandatory document set
caption: Each document answers one question, and the README links them all. Click a stage for details.
lanes: Why we build it | How it works | How we run it
stage: PRFAQ or one-pager
  lane: Why we build it
  icon: doc
  purpose: States the customer and the need before any design work starts.
  owner: Author
  artifact: One-pager
stage: Design doc
  lane: How it works
  icon: design
  purpose: A narrative that gives the problem, options, decision and risks, reviewed before build.
  owner: Author, with reviewer
  artifact: Narrative design document
  link: 09-templates/design-document-template.md
stage: ADRs and API specs
  lane: How it works
  icon: code
  purpose: Record each significant decision and keep a machine-readable contract for every API.
  owner: Decision owner and API owner
  artifact: ADRs and API specs
stage: Runbooks
  lane: How we run it
  icon: run
  purpose: Every alarm that pages has a runbook with symptoms, impact, diagnosis, mitigations and escalation.
  owner: On-call team
  artifact: Runbooks
stage: Dashboards, ORR and COE records
  lane: How we run it
  icon: chart
  purpose: Evidence of launch readiness and lessons from incidents sit beside the runbooks.
  owner: Service owner
  artifact: ORR record and COEs
stage: README
  lane: How we run it
  icon: check
  purpose: The entry point that links purpose, owner, build and deploy steps, dashboards, runbooks and design docs.
  owner: Service team
  artifact: README at the repo root
```

The table below lists each document's owner, location and review cadence.

| Document | Purpose | Owner | Location | Review cadence |
|---|---|---|---|---|
| README | Entry point to the service | Service team | Repo root | On change; audit yearly |
| Design doc | Problem, options, decision, risks | Author, with reviewer | Docs repo or wiki, linked from repo | At review and before major change |
| ADR | One decision and its reason | Decision owner | `docs/adr/` or ADR log | Immutable; superseded not edited |
| Runbook | Operate and recover | On-call team | Repo `runbooks/` | Every 6 months and after use |
| API spec | Contract with consumers | API owner | Repo, published to catalog | With every API change |
| ORR record | Launch readiness evidence | Service owner | Linked from README | Annually and on major change |
| COE | Learn from incidents | Incident owner | COE tracker | Closed with actions |

### Narrative over slides

Narratives force complete thoughts. Sentences and paragraphs expose gaps that bullets hide. A good narrative design doc has a one-page summary, the customer problem, tenets, the proposed design and alternatives considered, risks, and an explicit statement of one-way versus two-way doors. Use the [Template: Design Document (Narrative)](../09-templates/design-document-template.md). Reviews start with silent reading time (about 20 minutes) so everyone has the same context; then discuss.

A narrative earns a Bar Raiser's trust when it contains: numbers (traffic, latency, cost, error budget), what was rejected and why, how it fails, and how it is rolled back.

### Architecture decision records

An ADR is short (one page): context, decision, status, consequences. Number them, never edit history, and supersede instead. Use the [Template: ADR](../09-templates/adr-template.md) and register decisions with cross-team impact in the [ADR Log](../06-architecture-governance/adr-log.md).

```markdown
# ADR-0131 (example number): Use DynamoDB for session state
Status: Accepted (supersedes ADR-0017)
Context: Session reads are 12k rps with 5 ms p99 target; relational store saturates at 3k rps.
Decision: Store sessions in DynamoDB with TTL; on-demand capacity.
Consequences: Loses ad hoc joins; adds hot-key risk, mitigated by random suffix on session IDs.
```

### Runbooks that work at 3 a.m.

A runbook starts from the alarm, not from the architecture. Structure: what the alarm means; customer impact; first three diagnostic commands with expected output; mitigation options ordered by safety (rollback, scale out, fail over); when to escalate and to whom; links to dashboards. Write steps as commands with copy-pasteable queries. Test it: have someone who did not write it follow it during a game day. If a step requires judgment, say how to decide.

### Keeping docs fresh

Staleness is the default; fight it with mechanisms. Put docs in the repo and require the PR checklist to ask "does this change a documented behavior?". Add a freshness job that comments on docs not reviewed in 6 months and files a ticket on the owner. Prefer generated docs where the truth is in code: API reference from OpenAPI, dependency graphs from IaC, dashboards from code. Delete obsolete docs; a wrong document is worse than none. Mark archived pages clearly.

### Writing standards

- State the conclusion first, then the evidence.
- Use precise words and numbers. Replace "fast", "large", "soon" with figures.
- Define acronyms on first use. Prefer plain language.
- Avoid weasel words ("should be fine", "probably", "might"); say what is known, what is unknown, and how you will find out.
- One idea per paragraph; keep to short sentences.
- Link instead of copying, so there is one source of truth.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|---|---|---|---|
| Wiki (Confluence) | Narratives, cross-team reading, decision records | Content that must change in lockstep with code | Drifts from code; needs owners |
| Docs-as-code in repo | Runbooks, API specs, READMEs, ADRs | Non-engineer audiences | Needs rendering and discovery |
| Generated docs | Reference material | Explaining reasoning | Tool upkeep |
| Slides | Presenting a finished decision | Making the decision | Hides gaps; low information density |
| Diagrams as code | Architecture diagrams that change | One-off sketches | Learning curve; reviewable diffs |

## Anti-patterns

> **Anti-pattern:** Write-once documentation. A large doc is produced at launch to satisfy a gate and never touched again. Within a quarter it misleads more than it informs.

- **Wiki sprawl**: five pages describing the same system, none authoritative.
- **Docs without owners** or with "the team" as owner.
- **Runbooks written by the author of the system**, assuming context nobody else has.
- **Design docs written after the code**, to document rather than decide.
- **Copying text** instead of linking, creating divergent versions.
- **Diagrams as images with no source**, impossible to update.
- **Treating the doc as the deliverable** rather than the clarity it produces.

## Worked example

A team wants to move a queue consumer from EC2 to Lambda. They write a four-page narrative: the customer problem (processing lag at peak), tenets (operational simplicity, cost under TBD per million messages), the design (SQS event source, batch size 10, partial batch response, reserved concurrency 50), alternatives (ECS, keep EC2), and a rollback plan (route percentage of queue via a second consumer). The ADR records "Use Lambda for stateless consumers under 5 minutes runtime" with consequences. The runbook is rewritten around the three alarms: queue age, DLQ depth, and Lambda throttles. In review, silent reading surfaces a missed idempotency issue; the design is changed before any code is written. The doc review took 90 minutes; fixing the issue in production would have cost far more.

## Review questions a Bar Raiser will ask

- Where would a new on-call engineer start, and could they restore service using only what is written?
- Which documents here are authoritative, and who owns each one?
- When was the runbook last executed by someone other than its author?
- What alternatives did you consider, and why did you reject them?
- Is the API specification verified against the running service?
- How do you find out a document has gone stale?

## Related pages

- [Production Readiness Review (ORR)](production-readiness-review.md)
- [On-Call and Incident Response](on-call-and-incident-response.md)
- [Code Quality and Review](code-quality-and-review.md)
- [Design Review Process](../06-architecture-governance/design-review-process.md)
- [ADR Log](../06-architecture-governance/adr-log.md)
- [Template: Design Document (Narrative)](../09-templates/design-document-template.md)
- [Template: ADR](../09-templates/adr-template.md)
- [API Design](../02-system-design/api-design.md)
