---
title: Technology Radar
labels: governance, technology, radar
status: draft
owner: TBD
---

The Technology Radar is the Architecture Committee's shared, living opinion on which technologies teams should use for new work. It balances two forces: the freedom of teams to pick the right tool and the cost to the organization of an unbounded technology estate (hiring, security patching, on-call knowledge, licensing and integration). The radar does not forbid choice; it makes the cost of choosing off-radar explicit and puts evidence behind the recommended defaults.

> **Tenet:** Standardize the undifferentiated, experiment on purpose. Every new technology must earn its place by paying for its operational and cognitive cost.

## In 60 seconds

- **Why it matters:** Unchecked tool choices pile up. On-call engineers cannot cover each other's systems, and patching one niche component waits for one person.
- **What you do:**
    1. Pick technologies from the Adopt or Trial rings for new production systems.
    2. For Assess, Hold or unlisted tools, file an ADR (Architecture Decision Record) and get approval from the Architecture Committee (ARC).
    3. Give each Trial entry an exit criterion and a time box of 2 quarters at most.
    4. Name a steward for every entry.
- **Start with:** [ADR Log](adr-log.md), because off-radar choices need an ADR.

## Why this matters

A 300-engineer organization ends up running five message brokers, four languages for services, and three observability agents, because each choice was locally sensible. On-call engineers cannot cover each other's systems, security patching takes quarters, and a single vulnerability in a niche component sits unpatched because only one person understands it. The radar prevents this sprawl without freezing innovation, by defining how technologies enter, graduate and leave.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | New production systems choose technologies in the Adopt or Trial rings. Choosing Assess or Hold, or an unlisted technology, requires an ADR and ARC approval (R1). | Design review gate; dependency scan against radar list |
| Must | Each radar entry has a named steward, a ring, a rationale, a date of last review and a link to its ADR or evaluation. | Radar data validation; quarterly sweep |
| Must | The radar is reviewed by the ARC every quarter; entries older than 12 months without review are flagged. | ARC agenda; staleness report |
| Should | Trial entries carry a written exit criterion and a time box of at most 2 quarters before promotion, extension with reasons, or move to Hold. | Radar record fields |
| Should | Hold entries have a migration target or a policy stating existing usage is tolerated until a named date. | Radar record; migration tracker |
| Must | Any engineer may propose a radar change through the process in [How to Propose a Change](../how-to-propose-a-change.md); the ARC decides within 2 meeting cycles. | ARC register |
| Should | Dependency and container inventories are compared monthly against the radar to measure drift. | Software composition analysis report (TBD) |

## How it works

### The four rings

| Ring | Meaning | New production use | Typical evidence required to be here |
|------|---------|--------------------|--------------------------------------|
| Adopt | Proven, supported, the default for its category | Yes, preferred | Multiple production systems; operational runbooks; patching path; staffed expertise |
| Trial | Promising, in production with limited scope under a sponsor | Yes, for non-critical or bounded use with sponsor and exit criterion | Successful pilot; owner; known operational model |
| Assess | Worth exploring; not yet for production | No; prototypes and spikes only | A named evaluator and a question to answer |
| Hold | Do not start new work; existing use is managed | No, without ARC approval | Documented reason (security, cost, support, redundancy) |

Radar entries are classified by quadrant to help navigation: languages and frameworks, data stores and messaging, platforms and infrastructure, and tools and practices.

### How a technology moves

```diagram
stages: Assess ~ proposal enters here | Trial | Adopt | Hold ~ then retired
band: Can drop to Hold at any stage
```

| Move | Criteria | Decider |
|------|----------|---------|
| Proposal to Assess | A named sponsor, a problem statement, a question and a time box (typically 4 to 8 weeks) | ARC chair (fast) |
| Assess to Trial | Written evaluation: fit, security review, operational model, cost, exit plan; at least one production workload candidate | ARC |
| Trial to Adopt | At least 2 production workloads over 2 quarters with no unresolved Sev 1 attributable to the technology; runbooks and patching process; 2 or more teams with on-call competence | ARC with Bar Raiser |
| Any ring to Hold | Security risk, end of support, cost rise, better alternative adopted, or low usage | ARC; security may expedite |
| Hold to retired | No known production usage; contracts ended | ARC secretary after migration tracker confirms |
| Adopt to Trial (demotion) | Material concerns found; used to signal reassessment | ARC |

### Evaluation criteria for entry

| Criterion | Questions |
|-----------|-----------|
| Fit | Does it solve a real, recurring problem better than existing Adopt options? |
| Operability | Who runs it? What are SLOs, upgrades, backups, failure modes? Is it managed (AWS-native or other)? |
| Security | Patching cadence, vulnerability history, identity and encryption support |
| Ecosystem | Community and vendor health; hiring pool |
| Lock-in | Open protocols? Exit path? See [One-Way and Two-Way Doors](one-way-and-two-way-doors.md) |
| Cost | Run cost at expected scale; licensing; people cost |
| Redundancy | Does it duplicate an Adopt entry? Why is the existing one insufficient? |
| Compliance | Data residency, auditability, regulated data support |

For AWS, a managed service is typically preferred over a self-managed equivalent unless a documented requirement (latency, portability, feature) cannot be met. This is a default, not a rule; see [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md).

### Review cadence

| Cadence | Activity | Owner |
|---------|----------|-------|
| Continuous | Anyone can propose changes or raise a concern | Any engineer |
| Bi-weekly | Fast-track of Assess proposals and security-driven Hold moves | ARC chair |
| Quarterly | Full radar review: staleness, drift measurement, promotions and demotions, entries without a steward | ARC |
| Annually | Strategic review against product and platform strategy (TBD) | ARC and engineering leadership (TBD) |

Publish a radar snapshot after each quarterly review with a short changes narrative: what moved, why, and what teams need to do.

### Initial radar (illustrative only)

The table below is an example of the format. It is not an endorsement and does not describe any real Cubic decision. Entries, rings and stewards must be set by the ARC after evaluation.

| Technology (EXAMPLE) | Quadrant | Ring (EXAMPLE) | Steward | Rationale (EXAMPLE) | Last reviewed |
|----------------------|----------|----------------|---------|---------------------|---------------|
| Managed relational database | Data and messaging | Adopt | TBD | Default for transactional workloads; managed backups | TBD |
| Managed key-value store | Data and messaging | Adopt | TBD | Predictable latency at scale; operational simplicity | TBD |
| Managed message queue and pub/sub | Data and messaging | Adopt | TBD | Well-understood async pattern | TBD |
| Managed event streaming | Data and messaging | Trial | TBD | Needed for ordered, replayable streams; evaluate cost | TBD |
| Self-managed distributed database | Data and messaging | Hold | TBD | High operations burden; duplicates managed options | TBD |
| Container orchestration (managed) | Platforms | Adopt | TBD | Standard compute for long-running services | TBD |
| Serverless functions | Platforms | Adopt | TBD | Event-driven, bursty workloads | TBD |
| Infrastructure as code (declarative) | Tools and practices | Adopt | TBD | Required by cloud standards | TBD |
| OpenTelemetry instrumentation | Tools and practices | Trial | TBD | Vendor-neutral telemetry; pilot in two services | TBD |
| Service mesh | Platforms | Assess | TBD | Possible benefit for mTLS and traffic control; unproven cost | TBD |
| LLM-assisted code generation | Tools and practices | Trial | TBD | Bounded pilot under AI policy | TBD |
| Primary service language A | Languages | Adopt | TBD | Existing expertise; hiring pool | TBD |
| Primary service language B | Languages | Trial | TBD | New domain fit; one team | TBD |
| Legacy RPC framework | Languages and frameworks | Hold | TBD | Unsupported; migrate per playbook | TBD |

For AI technologies, ring decisions also follow the AI governance pages; see [AI-SDLC](../07-ai-engineering/ai-sdlc.md).

## Trade-offs and decisions

| Choice | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Strict radar (off-radar needs approval) | Operational cost and security risk dominate | Rapid exploration needed | Slower start for new tech |
| Advisory radar (guidance only) | Small organization, high trust | Large estate, security-regulated | Sprawl returns |
| Few Adopt options per category (1 to 2) | Pain from fragmentation | Genuinely different workloads | Teams use wrong tool |
| Time-boxed Trial with exit criterion | Reducing zombie pilots | Pilots need long data | Occasional premature conclusion |
| Allow tolerated Hold | Costly migration | Security risk is high | Technical debt persists |

## Anti-patterns

> **Anti-pattern:** The shelf radar. A beautiful visualization that nobody updates and no design review consults.

- **Resume-driven development.** Choosing a technology to learn it rather than to solve a customer problem.
- **Permanent Trial.** Pilots that never graduate or die, because there is no time box.
- **Radar as a veto.** The ARC rejects proposals for taste reasons without applying the evaluation criteria.
- **No stewardship.** Entries without an owner become wrong quickly.
- **Hold without a path.** Telling teams to stop without funding the migration.
- **Ignoring managed services.** Self-hosting commodity infrastructure and calling it flexibility.

## Worked example

Team Delta (TBD) wants a graph database for fraud-pattern analysis. It is not on the radar.

1. The sponsor files a one-page proposal: problem (multi-hop relationship queries over 200 million edges), question (can it meet a 100 ms p99 for 3-hop traversals), time box 6 weeks. The ARC chair accepts it into Assess.
2. After 6 weeks the evaluation reports 70 ms p99 in a prototype but notes that backup tooling is immature and no on-call competence exists.
3. The ARC moves it to Trial for one bounded, non-customer-facing workload, with exit criteria: a restore rehearsal, a patching runbook, two engineers trained, cost under TBD per month.
4. Two quarters later criteria are met on one workload only. The ARC extends Trial for a second quarter, with a request for a second workload. The ADR records the decision and revisit trigger.

## Review questions a Bar Raiser will ask

- Is every technology in this design in Adopt or Trial, and where is the ADR if not?
- If this is Trial, who is the sponsor and what is the exit criterion?
- Does the technology duplicate something already in Adopt? Why is that insufficient?
- Who is on call for it, and do they have competence?
- What does the exit path look like if we have to leave in a year?
- What is the patch and upgrade cadence, and who owns it?

## Related pages

- [ADR Log](adr-log.md)
- [One-Way and Two-Way Doors](one-way-and-two-way-doors.md)
- [Migration Playbook](migration-playbook.md)
- [Standards Lifecycle and Exceptions](standards-lifecycle-and-exceptions.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
- [Architecture Styles](../02-system-design/architecture-styles.md)
- [Template: RFC](../09-templates/rfc-template.md)
