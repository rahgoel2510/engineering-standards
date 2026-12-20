---
title: Multi-Cloud Portability and Vendor Risk
labels: system-design, multi-cloud, vendor-risk, portability, lock-in
status: draft
owner: TBD
---

Every technology choice binds you to a vendor to some degree. Multi-cloud is often proposed as the cure, but it is an expensive cure that is rarely the right one for the disease. This page explains when multi-cloud is and is not worth the cost, how to think about lock-in as a one-way or two-way door, how to write an exit plan that is real, and what abstraction layers actually cost. It comes up in strategy discussions, vendor negotiations, acquisitions of teams on another cloud, and any design review where someone says "we should stay cloud-agnostic".

> **Tenet:** Lock-in is a price you pay for speed and capability. Decide the price consciously, cap it where the downside is large, and never pay for portability you will not use.

## In 60 seconds

- **Why it matters:** One company ordered "cloud agnostic" designs. Delivery slowed by a third and on-call load tripled. Two years later, no workload had moved.
- **What you do:**
    1. List each provider-specific service and mark it a two-way or one-way door.
    2. Write an exit plan for each one-way dependency on a Tier 1 or Tier 2 system (service-criticality tiers 0 to 3; Tier 0 and 1 are the most critical; see [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)).
    3. Get an approved business case before using more than one cloud.
    4. Use open standards at the edges, such as SQL, HTTP and OCI containers.
    5. Test a data export in an open format at least yearly.
- **Start with:** [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md), to classify each dependency correctly.
- **Where it fits:** Use it when you state the door classification in the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a leadership team mandates that all new systems must be "cloud agnostic" after a vendor price increase. Teams avoid managed databases, queues and identity services, and instead run open-source equivalents on virtual machines so that they could move. Delivery slows by a third, on-call load triples, and security patching becomes the team's job. Two years later no workload has moved, because the real obstacles (data gravity, identity integration, network design, team skills) were never addressed by running the same software. The company paid the portability premium every day and never collected the benefit.

The opposite failure is also real: a regulator, a customer contract or an acquisition forces a workload onto a different provider in six months, and the architecture has no seam where it can be cut.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Designs state the dependency on provider-specific services and classify each as a two-way door (replaceable in under one quarter) or a one-way door (months of work or data migration to leave) | Design review gate; ADR |
| Must | Every one-way provider dependency on a Tier 1 or Tier 2 system (service-criticality tiers, defined in [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)) has a written exit plan covering data export, replacement options, estimated effort and cost, and a named owner; it is reviewed at least annually | Exit plan register; architecture review |
| Must | Multi-cloud or multi-provider architecture requires an approved business case naming the specific risk it mitigates, the measured cost and the team that will operate it | ARC decision record |
| Should | Business logic, data formats and interfaces use open standards (SQL, HTTP, OpenAPI, OCI containers, Parquet, OpenTelemetry) at the edges so a provider-specific service can be swapped behind a seam | Architecture review; dependency scan |
| Should | Critical data is exportable in an open format on demand and the export is tested at least annually | Export test record |

## Core concepts

- **Lock-in.** The cost, in time, money and risk, of changing a provider or product. It has several kinds: technical (APIs and services), data (volume and format), contractual (commitments, minimum spend), skill (team knowledge), and operational (tooling, processes).
- **Portability.** The ability to run the same workload elsewhere with acceptable effort. It is a spectrum, not a switch.
- **Multi-cloud.** Using more than one public cloud provider. Distinct from hybrid (cloud plus own data centre) and multi-region (one provider, many regions).
- **Cloud-agnostic.** Designed to run unchanged on any provider. Rarely achievable for anything beyond compute and storage primitives.
- **Concentration risk.** The risk that one vendor's outage, price change, policy change or legal issue harms the business disproportionately.
- **Exit plan.** A documented, costed, rehearsed route out of a dependency.

## When multi-cloud is worth it

Be honest about the reason. Most stated reasons fall into a few groups.

| Reason | Verdict | Notes |
|--------|---------|-------|
| Regulatory or sovereignty requirement for a second provider, or a specific provider in a specific country | Often valid | Cite the actual requirement and its scope; it may apply to one workload, not the whole estate |
| Customer demand (customers require deployment in their cloud) | Valid for the product tier that needs it | Design the deployable unit (containers, IaC modules) for portability; keep control plane in one place |
| Acquisition or inherited estate | Valid, temporary or permanent | Plan convergence or deliberate coexistence, with an owner |
| Best-of-breed capability in another cloud (for example a specific analytics or AI service) | Sometimes valid | Isolate behind an interface; count the data transfer and security cost |
| Negotiating leverage | Weak alone | A credible, tested ability to move one meaningful workload helps; a slide deck does not |
| Avoiding an outage of one provider | Usually poor value | Multi-region in one provider gives most of the benefit at far lower complexity; true active-active across clouds is among the hardest designs to run |
| "Avoiding lock-in" in general | Not a reason | Quantify the exit cost instead |

If the case rests on provider outage protection, compare against [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md): most outages are regional or service-specific, which multi-region design and a warm secondary handle. Whole-provider failures are rare; verify against current public incident history rather than anecdote.

### What multi-cloud costs

| Cost | Detail |
|------|--------|
| Lowest common denominator | You use the intersection of features, forgoing managed services that differentiate each cloud |
| People | Skills and on-call coverage for two sets of consoles, APIs, IAM models, networking and failure modes |
| Duplicate controls | Two security baselines, two landing zones, two compliance evidence sets |
| Data gravity and transfer | Moving data between clouds costs money and time; egress charges apply (verify current pricing) |
| Identity and networking | Federation, address plans, connectivity, DNS and observability across providers |
| Testing | Every release verified on each target |
| Slower adoption of new features | Teams wait for parity |

A useful rule: if multi-cloud will add less than the risk it removes, do not do it. A rough planning figure often quoted by practitioners is a double-digit percentage increase in engineering and operations effort; measure your own rather than trusting a generic number.

## Lock-in as a one-way or two-way door

Not all dependencies are equal. Classify each, using the framework in [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md).

| Dependency | Typical door | Why |
|------------|--------------|-----|
| Virtual machines, containers (OCI images), object storage with S3-compatible interface | Two-way | Standard artifacts, many substitutes |
| Managed relational database with a standard engine (PostgreSQL, MySQL) | Two-way to moderate | Dump and restore or replication works; provider extensions add friction |
| Managed message queue with a standard protocol | Moderate | Protocol support varies; application code tied to the SDK |
| Proprietary NoSQL data model with provider-specific query and key design (DynamoDB, Cosmos DB API variants) | One-way | Access patterns and keys shaped around the service; migration is a redesign |
| Proprietary analytics or warehouse features, stored procedures | One-way | Logic and SQL dialect in the platform |
| Serverless workflow and event glue (Step Functions, EventBridge, Logic Apps, Event Grid) | Moderate to one-way | Orchestration logic lives in provider-specific definitions |
| Identity provider and authorization model | One-way | Touches every service and every user |
| Network design and address plan | One-way | Hard to change with many connected networks |
| Data volume at petabyte scale | One-way (data gravity) | Transfer time and cost dominate |
| Committed spend contracts | Contractual | Reversible only at term end |

Two-way doors can be taken fast. For one-way doors write a narrative, state what you gain, and write the exit plan. Often the right answer is to accept the lock-in knowingly: a proprietary key-value store may be the best engineering choice for a given workload, and the exit plan is "rebuild the data layer behind the repository interface, eight engineer-months".

## Abstraction costs

Abstraction layers are the usual proposed shield against lock-in. They have costs that are easy to underestimate.

| Abstraction | Benefit | Cost |
|-------------|---------|------|
| In-house wrapper over a provider SDK | Seam for tests and replacement | Maintaining a thin shim is cheap; a rich generic one hides features and rots |
| Kubernetes as the portability layer | Same API across clouds | Still need to handle storage classes, load balancers, identity, networking per cloud; you now operate Kubernetes |
| Terraform or OpenTofu across providers | One tool and workflow | Resource definitions remain provider-specific; modules do not port |
| Cross-cloud service abstraction products | Uniform API | Another vendor to depend on; lowest-common-denominator features |
| Open-source self-run equivalents (Kafka, PostgreSQL, Redis on VMs) | Portable software | You run it: upgrades, backups, scaling, on-call, security |
| Hexagonal architecture (ports and adapters) | Business logic isolated from infrastructure | Discipline and a little code; benefits also in testing |

Guidance:

- **Abstract at the seam of your own domain**, not around the whole provider. A repository or gateway interface for storage, queue and identity access is cheap and testable. A generic cloud abstraction layer is expensive and rarely used.
- **Pick standards at the edges**: SQL, HTTP and OpenAPI, OCI images, OpenTelemetry, Parquet, OAuth and OpenID Connect, S3-compatible object API where practical. They cost little and shrink exit cost.
- **Use managed services deliberately.** A managed PostgreSQL service is far less lock-in than a proprietary database engine, with most of the operating benefit.
- **Count the people.** Portability that requires running a service yourself transfers cost from the provider to your team.

## Exit plans

An exit plan is an engineering document, not a legal clause. For each one-way dependency on a Tier 1 or Tier 2 system:

1. **Inventory.** The provider services used, the data held, the volume and the rate of growth.
2. **Triggers.** What would make you leave: price change beyond a threshold, service end-of-life, sustained reliability failure, regulatory change, security event, vendor acquisition.
3. **Target options.** At least one realistic replacement, named, with a note on feature gaps.
4. **Data export.** The mechanism, format (open where possible), time to export at current volume, and the cost, including egress charges (verify current provider terms and pricing). Test it.
5. **Application changes.** What code must change, estimated in engineer-months, with the seam where it changes.
6. **Run both.** Migration pattern and dual-run budget; see [Migration and Modernization Patterns](migration-and-modernization-patterns.md) and [Migration Playbook](../06-architecture-governance/migration-playbook.md).
7. **Time and cost.** Calendar time and cost to exit, and the largest unknowns.
8. **Contract.** Termination terms, data return commitments, notice periods and minimum commitments.
9. **Owner and review.** A named owner and an annual review, or on any material change in the dependency.

An exit plan that has never been rehearsed is a hypothesis. At minimum, test the data export and restore into an independent environment once a year. For deeper rehearsal, move one non-critical workload end-to-end.

## Reducing vendor risk without multi-cloud

| Tactic | What it buys |
|--------|--------------|
| Multi-region within one provider, tested failover | Most of the availability benefit |
| Backups in a separate account and separate provider or immutable storage | Protection against account compromise and provider-side disasters |
| Open formats for data at rest and in export | Cheap data portability |
| Containerized workloads and IaC modules per provider | Ability to relocate compute in weeks |
| Contract terms | Price protections, termination assistance, data return |
| Dependency inventory and spend visibility | Early warning and negotiating facts |
| Selective multi-provider for the highest-risk component | For example DNS or email delivery with a second provider |
| Regular architecture review of concentration | Catch silent growth of one-way dependencies |

## Decision guide

| Question | If yes | If no |
|----------|--------|-------|
| Is there a specific regulation or customer requirement for another provider? | Scope multi-cloud to that workload and design the seam | Stay single-cloud |
| Does the dependency touch data you cannot export in an open format? | One-way door; write an exit plan | Two-way; proceed |
| Would switching require rewriting access patterns or business logic? | One-way; justify the capability gain | Fine |
| Is the primary motive outage protection? | Prefer multi-region and tested DR first | Evaluate other motives |
| Do you have people to operate two clouds to the same standard? | Feasible | Do not start |
| Is the abstraction layer cheaper than the exit it prevents? | Build it | Skip it |

## Worked example

A payments-adjacent platform on AWS is asked by an enterprise customer to offer a deployment on Azure, and by leadership to "reduce dependence on a single provider".

1. **Separate the requests.** The customer wants a deployable product on Azure. Leadership wants lower concentration risk. They have different answers and different costs.
2. **Classify dependencies.** Containers on managed compute (two-way), PostgreSQL-compatible managed database (two-way to moderate), object storage with standard API usage (two-way), an event pipeline built on provider-specific workflow and event services (one-way-ish), identity federation (one-way), a DynamoDB-based ledger index (one-way).
3. **Decide the scope.** Offer the Azure deployment only for the tenant tier that requires it, as a silo cell (see [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md)). Do not make the whole platform multi-cloud.
4. **Seams.** Introduce ports for object storage, queue and secret access; keep the ledger index behind a repository interface and document an exit plan estimated at 10 engineer-months with a defined export format.
5. **Business case.** Estimate extra cost: a second landing zone, one more on-call skill set, duplicated controls and an incremental test matrix. Compare with contract value. If the contract does not cover the cost, decline or price accordingly.
6. **Concentration risk answer.** Tested multi-region failover, cross-account immutable backups in a second provider, an annual data export test, and exit plans for three one-way dependencies. The ARC records the decision as an ADR.
7. **Result.** One regulated tier runs on Azure; the rest stays on AWS. Concentration risk is addressed at a fraction of the cost of full multi-cloud.

```diagram
title: Scoped multi-cloud with seams
caption: One tier on a second provider, all behind our own interfaces
stages: Core platform on provider A ~ managed services | Ports and adapters ~ storage, queue, secrets, identity | Silo cell on provider B ~ only where required
band: Open formats, OCI images, IaC modules and an annual exit test across both
```

## Trade-off table

| Strategy | Resilience gain | Cost and complexity | Fits when |
|----------|-----------------|---------------------|-----------|
| Single cloud, multi-region | High | Low to medium | Most systems |
| Single cloud with tested exit plans | Medium (concentration) | Low | Default for most organizations |
| Scoped multi-cloud (one product or tier) | Targeted | Medium to high | Customer or regulatory requirement |
| Full multi-cloud active-active | Highest in theory | Very high | Rare; a few very large operators with the staff to run it |
| Self-run open-source everywhere | Portability in theory | High operating burden | Strong platform team, specific need |

## Numbers to know

| Item | Value |
|------|-------|
| Exit plan review | At least yearly, and on material change |
| Export test | At least yearly, restoring into an independent environment |
| Two-way door definition | Replaceable in under one quarter by one team |
| Data egress pricing | Varies by provider and volume; verify against current documentation |
| Provider commitment discounts | Typically 1 or 3 year terms; verify current terms |
| Multi-cloud operating overhead | Measure for your organization; do not adopt a generic figure |

## Anti-patterns

> **Anti-pattern:** Cloud-agnostic by decree. Teams forgo managed services, run everything themselves, and still cannot move because data, identity and networking were never made portable.

- **Portability without a trigger.** Paying an abstraction tax every day for a move nobody has planned.
- **Exit plan on a shelf.** Written for an audit, never tested, owner left.
- **Hidden one-way doors.** Provider-specific features spreading through code with no record.
- **Multi-cloud as a DR plan.** Two clouds, neither tested, both fragile.
- **Counting only license cost.** Ignoring the staff time to operate what was "free".
- **Wrapper everything.** A homegrown cloud SDK that reproduces the provider's API poorly.
- **Ignoring data gravity.** Planning compute moves while the petabytes cannot follow.
- **Silent commitment.** Large committed-spend contracts signed without architecture review of the lock-in they imply.

## Review questions a Bar Raiser will ask

- Which provider-specific services does this design depend on, and which are one-way doors?
- What is the exit plan for each one-way dependency, what would it cost, and when was the export last tested?
- What specific risk does a multi-cloud choice mitigate, and why not multi-region in one provider?
- Who will operate each provider, to the same security and reliability standard?
- Where are the seams in the code, and are they tested?
- Which standards and open formats are used at the edges?
- What does the contract say about termination, data return and price changes?
- What would trigger a re-evaluation, and who owns it?

## Related pages

- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Technology Radar](../06-architecture-governance/technology-radar.md)
- [Compute Models, Containers and Serverless](compute-models-containers-and-serverless.md)
- [Migration and Modernization Patterns](migration-and-modernization-patterns.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
