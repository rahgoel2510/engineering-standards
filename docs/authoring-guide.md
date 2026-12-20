# Authoring Guide

This is the contract for every page in `pages/`. The publisher (`tools/publish.py`) turns each Markdown file into one Confluence page.

**Rules of record:** [`intent.md`](../../intent.md) at the repo root. Where this guide and `intent.md` disagree, `intent.md` wins. Before any edit or new draft, re-read `intent.md` and run its section 16 checklist. Section 9 lists the minimum content each domain page must carry, section 10 the role matrix, section 14 the single values for contested rules (use those values; do not invent new ones).

## Migration status (touched pages first)
- **New and touched pages** use the intent blueprint below and carry `blueprint: intent-v1` in front matter. `validate` enforces the blueprint on those pages.
- **Legacy pages** (not yet converted) keep the older shape and have no `blueprint` line. They are converted when they are touched for a fix or a rewrite, or in the final sweep.
- A page is "touched" when you change its meaning, not when you fix a typo.

## File rules
- One Markdown file = one Confluence page. A folder's `_index.md` is that folder's parent page; every other `.md` in the folder (and each subfolder) is a child.
- Start each file with front matter:
  ```
  ---
  title: Load Balancing
  labels: scaling, aws
  status: draft
  owner: Staff Engineer, Platform
  blueprint: intent-v1
  ---
  ```
  `title` is required and must be unique in the whole handbook. `labels` is a comma list (lowercase, hyphenated). `status` is `draft` or `approved`. `toc: false` turns off the auto table of contents. `owner` should be a role, not `TBD`, on blueprint pages. `blueprint: intent-v1` opts the page in to the checks below.
- Do not write an H1. Confluence shows the title. The first thing on the page is the WIIFM section.
- Link to other pages with relative `.md` paths, e.g. `[Load Balancing](../03-scaling-and-reliability/load-balancing.md)`. The publisher resolves them to Confluence page links, and `validate` fails on broken ones. External links use full https URLs.
- Allowed Markdown: headings, paragraphs, bullet and numbered lists, task lists (`- [ ]`), tables, fenced code blocks (with a language tag; use `text` for ASCII diagrams), bold, italic, inline code, links, blockquotes.
- Callouts: a blockquote starting with `**Tenet:**`, `**Note:**` or `**Tip:**` renders as a blue info panel. `**Warning:**`, `**Anti-pattern:**` or `**Caution:**` renders as a yellow warning panel.
- No raw HTML. No images (use ASCII or tables). No emoji.

## Voice
Simple, crisp, engineer-to-engineer. Direct and practical. No corporate fluff, no passive filler.
- Lead with the action: "Open a PR under 400 lines", not "PRs should ideally be kept small".
- One idea per sentence. Short paragraphs. Tables for comparisons.
- Numbers and thresholds wherever they exist. If you do not know a number, write `TBD` and name who decides.
- Explain why in one or two sentences, then say what to do.
- Do not invent company facts (names, headcounts, current tool choices). Use `TBD` with an owner role.

## The page blueprint (`intent-v1`)
Every blueprint page has these `##` sections, in this order. `validate` checks the headings, the roles line and the checklist.

| # | Section heading (exact start) | Must contain |
|---|---|---|
| 1 | `What's in it for you?` | Two or three sentences: the time saved, pain removed or clarity gained. Then, each as its own paragraph (blank line between, so they do not merge into one line), `**Applies to:**` listing the roles (see roles below), a line `**Lifecycle stage:**` naming where the page sits in the spec-driven loop (Govern, Spec, Plan, Build, Test, Deploy, Operate, Evaluate; one or more), and optionally `**Principles served:**` (Clarity first, Alignment, Traceability, Change with control). |
| 2 | `The standard` | Guardrails (enforced) as a table `ID \| Level \| Statement \| Enforced by`. Then team patterns (recommended), clearly separate. Every Must names an automated mechanism that exists or is tracked on a backlog item. |
| 3 | `Step by step` (add `(AI-SDLC)` when it applies) | Numbered, actionable steps. For technical pages use the AI-SDLC loop: spec, scaffold, test, security validation, runbook, with the human gate named at each step. |
| 4 | `Starter boilerplate` | Copy-paste material: Kiro spec or steering snippet, CDK or Terraform template, ADR/ORR template, or CI config. If none applies, say why in one line. |
| 5 | `Role responsibilities` | Table `Role \| Does \| Approves`. Use only the roles that matter on this page. |
| 6 | `Adoption and verification checklist` (**last section**) | At least one `- [ ]` item a team can run today. Prefer commands and queries to opinions. |

Optional sections go between 5 and 6 and use these names when they apply: `Trade-offs and decisions`, `Anti-patterns`, `Worked example`, `Review questions a Bar Raiser will ask`, `Related pages`.

### Spec-driven mood
Governance here is spec-driven (`intent.md` section 18): write the spec first, make it checkable, trace everything to it, change it under control. For pages this means:
- Declare the lifecycle stage and principles in the WIIFM section.
- Show one ASCII diagram of where the page sits in the loop (Govern, Spec, Plan, Build, Test, Deploy, Operate, Evaluate) or how its mechanism flows.
- Use tables as "cards": artifacts, roles, metrics. Add a spec-driven versus alternative comparison where there is a choice.
- Cite standard IDs and name the artifact (requirements, design, tasks, interface spec, traceability matrix) a team produces.
- End the standard section with short best-practice bullets.

### Guardrails versus autonomy
- **Guardrail:** non-negotiable, enforced by a machine (SCP, Config rule, CI gate, branch protection, template). If you cannot name the machine, it is a pattern, not a guardrail; or it is a backlog item with an owner.
- **Team pattern:** a recommended way of working. Teams may choose another way and write down why in an ADR.
- Prefer a paved road over a mandate: ship the template or pipeline step first, then the rule.
- Prefer fewer, sharper guardrails. Each new Must needs an owner role, a verifier and a removal path.

### Roles (use these names)
Junior SDE, Senior SDE, Staff or Principal Engineer, Tech Lead, DevOps/SRE, QA, Security, Product or Program Manager (PM/TPM), Engineering Manager (EM).

### Standard IDs
`STD-<AREA>-NNN`. Areas: CODE, TEST, CICD, SEC, OBS, OPS, DOC, ORR, DEBT, DES, API, DATA, SCALE, RES, DR, CAP, AWS, GOV, AI, MET. Add new areas only with a note in the Governance page. Each ID is defined on exactly one page; other pages link to it.

### AWS and Kiro by default
- Use AWS services in examples, and Kiro as the default way to build and maintain: Kiro specs (requirements, design, tasks), steering files in `.kiro/steering/`, hooks, and `AGENTS.md`. Say plainly when something is a principle versus an AWS or Kiro implementation.
- Kiro file names, fields and CLI behaviour change quickly. Check current Kiro documentation before you publish a snippet, and mark anything unchecked `(to confirm)` in a note. The open list is in `reviews/ai-kiro.md`.
- Human-in-the-loop: name the verification gate wherever AI generates code, tests, config or runbooks.

### Cross-org clarity
- One owner page per rule (exceptions, ARC, design review, tiers, vulnerability SLA, on-call load, COE). Other pages link to the owner and do not restate numbers.
- If a team boundary is involved, say who decides, who is consulted, and where the decision is recorded.

## Length
Aim for the shortest page that teaches and decides. Typical page: 100 to 250 lines including boilerplate. Index pages and templates can be shorter. Cut anything the reader cannot act on.

## Legacy page shape (until converted)
Legacy pages follow the earlier shape: intro, `**Tenet:**`, Why this matters, The standard, How it works, Trade-offs, Anti-patterns, Worked example, Review questions, Related pages. Do not create new pages in this shape.

## Page tree (fixed; keep these paths and titles)
```
pages/_index.md                                   Engineering Handbook
pages/engineering-tenets.md                       Engineering Tenets
pages/how-to-propose-a-change.md                  How to Propose a Change

pages/01-engineering-practices/_index.md          Engineering Practices
  code-quality-and-review.md                      Code Quality and Review
  testing-strategy.md                             Testing Strategy
  ci-cd-and-deployment-safety.md                  CI/CD and Deployment Safety
  security-engineering.md                         Security Engineering
  observability-and-slos.md                       Observability and SLOs
  on-call-and-incident-response.md                On-Call and Incident Response
  documentation-standards.md                      Documentation Standards
  production-readiness-review.md                  Production Readiness Review (ORR)
  technical-debt-management.md                    Technical Debt Management

pages/02-system-design/_index.md                  System Design Fundamentals
  requirements-and-estimation.md                  Requirements and Capacity Estimation
  architecture-styles.md                          Architecture Styles
  service-boundaries-and-domain-design.md         Service Boundaries and Domain Design
  api-design.md                                   API Design
  data-storage-and-modeling.md                    Data Storage and Modeling
  consistency-and-transactions.md                 Consistency and Distributed Transactions
  event-driven-and-cqrs.md                        Event-Driven Architecture and CQRS

pages/03-scaling-and-reliability/_index.md        Scaling and Reliability
  load-balancing.md                               Load Balancing
  scaling-patterns.md                             Scaling Patterns
  caching.md                                      Caching
  async-messaging.md                              Asynchronous Messaging and Streaming
  resilience-patterns.md                          Resilience Patterns
  availability-and-disaster-recovery.md           Availability and Disaster Recovery
  capacity-planning-and-cost.md                   Capacity Planning and Cost
  performance-and-load-testing.md                 Performance and Load Testing

pages/04-aws-cloud-enforcement/_index.md          AWS Cloud Enforcement
  account-strategy-and-landing-zone.md            Account Strategy and Landing Zone
  preventive-guardrails.md                        Preventive Guardrails (SCPs and IAM)
  detective-guardrails.md                         Detective Guardrails and Findings SLAs
  infrastructure-as-code.md                       Infrastructure as Code Standards
  security-and-network-baselines.md               Security and Network Baselines
  tagging-and-cost-governance.md                  Tagging and Cost Governance
  well-architected-reviews.md                     Well-Architected Reviews
  exceptions-process.md                           Cloud Exceptions Process
  aws-service-selection-guide.md                  AWS Service Selection Guide

pages/05-reference-architectures/_index.md        Reference Architectures
  url-shortener.md                                Reference: URL Shortener
  notification-system.md                          Reference: Notification System
  rate-limiter.md                                 Reference: Rate Limiter
  feed-timeline.md                                Reference: News Feed and Timeline
  payments-ledger.md                              Reference: Payments and Ledger
  file-upload-pipeline.md                         Reference: File Upload and Processing Pipeline
  search-system.md                                Reference: Search System

pages/06-architecture-governance/_index.md        Architecture Governance and Bar Raising
  one-way-and-two-way-doors.md                    One-Way and Two-Way Doors
  design-review-process.md                        Design Review Process
  bar-raising.md                                  Bar Raising
  adr-log.md                                      ADR Log
  technology-radar.md                             Technology Radar
  migration-playbook.md                           Migration Playbook
  standards-lifecycle-and-exceptions.md           Standards Lifecycle and Exceptions

pages/07-ai-engineering/_index.md                 AI Engineering
  ai-sdlc.md                                      AI-SDLC
  ai-adoption-policy.md                           AI Adoption Policy
  llm-application-engineering.md                  LLM Application Engineering and Evals
  agent-and-tool-guardrails.md                    Agent and Tool Guardrails
  ai-pilots-and-innovation.md                     AI Pilots and Innovation Process

pages/08-operating-rhythm-and-metrics/_index.md   Operating Rhythm and Team Metrics
  weekly-business-review.md                       Weekly Business Review
  weekly-status-report.md                         Weekly Status Report
  biweekly-project-update.md                      Bi-weekly Project Update
  architecture-committee.md                       Architecture Committee (ARC)
  team-scorecard.md                               Team Scorecard
  metric-definitions.md                           Metric Definitions
  standards-adoption-tracking.md                  Standards Adoption Tracking
  team-health-and-engagement.md                   Team Health and Engagement

pages/09-templates/_index.md                      Templates
  design-document-template.md                     Template: Design Document (Narrative)
  adr-template.md                                 Template: ADR
  rfc-template.md                                 Template: RFC
  coe-template.md                                 Template: Correction of Errors (COE)
  orr-template.md                                 Template: Operational Readiness Review
  migration-proposal-template.md                  Template: Migration Proposal
  ai-pilot-template.md                            Template: AI Pilot Proposal
```
New pages from the council report are added under the closest section; record each new page in this tree when you create it.
