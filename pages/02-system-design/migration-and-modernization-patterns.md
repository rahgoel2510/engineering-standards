---
title: Migration and Modernization Patterns
labels: system-design, migration, modernization, strangler-fig
status: draft
owner: TBD
---

Most engineering organizations spend more time changing existing systems than building new ones. This page is the design-time companion to the governance process in the [Migration Playbook](../06-architecture-governance/migration-playbook.md): it compares eight modernization strategies (retire, rehost, replatform, repurchase, refactor, re-architect, rewrite, retain), explains the strangler fig pattern, data migration and parallel run, and shows how to pick a path and size the risk. It comes up when a system is nearing end of support, when costs or reliability force a rethink, and when an acquisition or cloud move creates a deadline. Phases, cutover criteria, rollback rules and communication plans are defined in the playbook and are not repeated here.

> **Tenet:** Migrate in small, reversible steps behind a seam, prove parity with real traffic, and turn the old system off. A migration that never finishes is two systems to run forever.

## In 60 seconds

- **Why it matters:** A team rewrote a ten-year-old order system from scratch. At month 14 it covered 70 percent of behavior. Leadership could neither cancel nor launch.
- **What you do:**
    1. Name the strategy, the business driver and the deadline that sets the pace.
    2. Move in small steps behind a seam, with a rollback at every step.
    3. Plan data reconciliation and a tested reversal path before any production cutover.
    4. Run high-risk changes in parallel and compare results on real traffic.
    5. Set a decommission date and owner; the migration is not done until then.
- **Start with:** [Migration Playbook](../06-architecture-governance/migration-playbook.md), for the proposal, go criteria and rollback rules.
- **Where it fits:** Use it when you plan the cutover steps in the design document for an EWP, the plan that answers an EWR, and again before launch; see [Validation and Launch Readiness](../00-delivery-workflow/validation-and-launch-readiness.md).

## Why this matters

Scenario: a team decides to rewrite a ten-year-old order system from scratch. The plan is 12 months; the old system keeps changing during that time, so the target moves. At month 14 the rewrite handles 70 percent of behavior; the remaining 30 percent is the undocumented edge cases that made the old system valuable. Leadership cannot cancel (sunk cost) or launch (not ready). A different team takes a similar system, puts a routing facade in front, and moves one capability every two weeks. After a year, 60 percent is migrated, every step was reversible, and the old system is shrinking on a schedule. The destination was the same; the path made the difference.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | A modernization design states the chosen strategy (one of the eight in the table below: retire, rehost, replatform, repurchase, refactor, re-architect, rewrite, retain), the alternatives considered, the business driver and the deadline or trigger that sets the pace | Design review gate; migration proposal |
| Must | Migrations of live customer-facing systems proceed incrementally behind a seam (routing facade, feature flag, per-tenant or percentage-based traffic shift) with a defined rollback at every step | Migration proposal review; rehearsal log |
| Must | Every data migration has a reconciliation plan (counts, checksums, sampled semantic comparison), a mismatch threshold and a tested reversal or re-sync path before any production cutover | Reconciliation report |
| Should | High-risk migrations run the new path in parallel (shadow or dual-run) and compare results on production traffic before the new path serves customers | Parallel-run comparison report |
| Must | The design defines the end state: which components and data are decommissioned, by when, and who owns the removal; the migration is not complete until that is done | Decommission tracker |

Governance obligations (proposal, tiering, go and rollback criteria, decommission date) are owned by the [Migration Playbook](../06-architecture-governance/migration-playbook.md); this page defines the design patterns that satisfy them.

## Core concepts

- **The 6 Rs.** Common modernization vocabulary: rehost, replatform, repurchase, refactor (or re-architect), retire, retain. Names vary between providers and consultancies; use the ideas, not the labels. The table below uses eight strategies because it splits refactor from re-architect and adds rewrite, which the usual six do not list.
- **Seam.** A place where you can redirect behavior without editing both sides: an API, a queue, a module boundary, a DNS or gateway route.
- **Strangler fig.** Incrementally replace a system by routing more behavior to the new implementation until the old one can be removed.
- **Parallel run.** Operating old and new simultaneously on the same inputs and comparing outputs.
- **Shadow traffic.** Copying production requests to the new system without using its responses.
- **Cutover.** The moment authority for a function or data set moves from old to new.
- **Rollback.** The pre-agreed way back, with criteria and an owner.
- **Data gravity.** Data is the hardest part to move; applications and data move at different speeds.

## Strategy: which of the eight

| Strategy | What changes | Effort | Benefit | Risk | Fits when |
|----------|--------------|--------|---------|------|-----------|
| Retire | Switch it off | Lowest | Saves all running cost | Hidden consumers | Usage data shows little or no use |
| Rehost (lift and shift) | Move as-is to new infrastructure (VMs to cloud VMs) | Low | Exit a data centre fast, deadline met | Carries old problems and often higher cost | Hard deadline, no time to change, plan to improve later |
| Replatform (lift, tinker and shift) | Small changes to use managed services (managed database, containers) | Low to medium | Less operating burden, modest cost win | Version and compatibility surprises | Good code, expensive operations |
| Repurchase (replace with SaaS) | Adopt a commercial product | Medium | Offload commodity capability | Fit gaps, vendor dependence, data migration | Non-differentiating domain; see [Multi-Cloud Portability and Vendor Risk](multi-cloud-portability-and-vendor-risk.md) |
| Refactor | Improve internals, keep external behavior | Medium | Maintainability, performance | Needs strong tests | Code is the problem, architecture is acceptable |
| Re-architect | Change the structure (monolith to services, relational to event-driven) | High | Scalability, team autonomy, new capabilities | Highest cost and risk | Business needs the new capability and the old shape blocks it |
| Rewrite from scratch | Build anew | Highest | Clean slate | Most migrations that fail are rewrites; lost behavior, moving target | Almost never; prefer strangler |
| Retain | Leave it | Zero | No risk | Debt compounds | Low value, low risk, planned end-of-life |

The cards below show the eight strategies with their fit and risk; the table above has effort and benefit.

```compare
title: Choose a migration strategy
caption: Pick the smallest change that meets the driver, and treat a rewrite as the last resort.
option: Retire | Switch it off. | Usage data shows little or no use; saves all running cost | Hidden consumers
option: Rehost | Move as-is to new infrastructure. | A hard deadline with no time to change | Carries old problems and often costs more
option: Replatform | Small changes to use managed services. | Good code with expensive operations; less operating burden | Version and compatibility surprises
option: Repurchase | Replace with a commercial product. | Non-differentiating domains; offloads a commodity capability | Fit gaps, vendor dependence and data migration
option: Refactor | Improve internals and keep external behavior. | Code is the problem and the architecture is acceptable | Needs strong tests
option: Re-architect | Change the structure of the system. | The business needs a new capability that the old shape blocks | Highest cost and risk
option: Rewrite from scratch | Build anew. | A clean slate, almost never; prefer the strangler fig | Most migrations that fail are rewrites
option: Retain | Leave it alone. | Low value, low risk or a planned end-of-life | Debt compounds
```

The decision method below says how to choose between them.

Decision method:

1. **Start with the driver.** End of support date, cost, reliability, speed of change, compliance, acquisition. Different drivers imply different strategies.
2. **Classify the system.** Business criticality, change rate, size, quality of tests, number of consumers, data volume.
3. **Pick the smallest change that meets the driver.** Rehost first when time is short, but record the follow-up as funded work or the debt stays forever. See [Technical Debt Management](../01-engineering-practices/technical-debt-management.md).
4. **Estimate and range it.** Use ranges and explicit assumptions; add contingency of at least 30 to 50 percent for undocumented behavior unless you have evidence otherwise (TBD by owning tech lead with a record of past accuracy).

### Rehost versus replatform versus re-architect, by example

| Aspect | Rehost | Replatform | Re-architect |
|--------|--------|-----------|--------------|
| Compute | Same VM shape on cloud VMs | Containers on managed service | Services, functions or cells |
| Database | Self-managed on VM | Managed database, same engine | New engine or per-service stores |
| Time to first value | Weeks to a few months | Months | Many months to years |
| Cost trend | Often flat or higher at first | Lower operating cost | Lower or higher; depends on scale |
| Reliability change | None | Moderate | Large if designed for it |
| Compute options | See [Compute Models, Containers and Serverless](compute-models-containers-and-serverless.md) | Same | Same |

## Strangler fig

The strangler fig replaces a system piece by piece behind a routing facade.

```diagram
title: Strangler fig migration
caption: The facade shifts traffic capability by capability, with rollback at every step
stages: Clients ~ unchanged | Routing facade ~ gateway or proxy, flags | New capabilities ~ built and verified | Legacy system ~ shrinking, then removed
band: Shared observability compares old and new, reconciliation checks data parity
```

The flow below walks one slice through the strangler fig, then loops back for the next slice.

```flow
title: One strangler fig slice
caption: Each slice follows the same path, and the loop repeats until the legacy system is gone. Click a stage for details.
lanes: Routing facade | New system | Legacy system
stage: Install the facade
  lane: Routing facade
  icon: cloud
  purpose: Put a gateway, reverse proxy or application-level router in front of the legacy system; at first it forwards everything.
  detail: Verify it adds no more than a few milliseconds and is itself highly available.
stage: Pick a first slice
  lane: New system
  icon: plan
  purpose: Choose a capability that is small, self-contained, valuable and low risk; read-only endpoints are a good start.
  detail: Avoid starting with the hardest piece.
stage: Build it behind the seam
  lane: New system
  icon: build
  purpose: Implement the slice in the new system and keep data synchronization explicit.
stage: Shadow, then canary
  lane: Routing facade
  icon: test
  purpose: Mirror traffic to the new slice and compare, then route 1, 10, 50 and 100 percent, or by tenant.
  gate: Automated rollback on error-rate or parity thresholds
stage: Retire the old slice
  lane: Legacy system
  icon: flag
  purpose: Remove the legacy code path and data after a defined soak period, and leave no dead code.
stage: Repeat and re-plan
  lane: New system
  icon: learn
  purpose: Re-plan after every slice with real velocity data, then decide whether to keep or remove the facade.
```

The facade can become the permanent gateway or be removed; decide that in the plan.

Variations: an anti-corruption layer translates between the legacy model and the new domain model so the new system is not polluted with legacy concepts (see [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md)); event interception streams legacy changes into the new system (see [Event-Driven Architecture and CQRS](event-driven-and-cqrs.md)); branch by abstraction swaps implementations inside one codebase behind an interface.

Failure modes: facade as bottleneck or single point of failure; data sync becoming permanent; the last 10 percent never migrated because it is hard; team capacity split between feature work and migration with no protected time; the legacy continuing to receive new features, which doubles the work. Freeze new features in migrated areas, or require them in the new system.

## Data migration

Data is the long pole. Plan it before the code.

| Approach | Description | Downtime | Best for | Watch for |
|----------|-------------|----------|----------|-----------|
| Big bang copy | Stop writes, copy, switch | Hours to days | Small data, tolerant business | Copy time at production scale (rehearse); no rollback after writes start |
| Snapshot plus change replication | Initial bulk copy, then continuous replication until cutover (for example AWS DMS, native replication, Azure Database Migration Service) | Minutes | Same or compatible engines, large data | Replication lag, schema differences, large objects, sequences and identity columns |
| Dual write | Application writes to both stores | None | Gradual migration with verification | Inconsistency when one write fails; needs reconciliation and an ordering rule; prefer outbox or CDC over naive dual write |
| Read old, write new (expand and contract) | Schema change in phases: add new, backfill, switch reads, remove old | None | Schema changes inside a system | Backfill load, long tail of readers |
| Event replay | Rebuild new store by replaying history from a log | None | Event-sourced or log-based systems | Retention, ordering, schema evolution of events |
| Per-tenant migration | Move one tenant at a time | Per tenant, short | Multi-tenant systems | Needs per-tenant routing; see [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md) |

Rules:

- **Rehearse at production scale.** A 5 percent sample gives a misleading duration, as the playbook's scenario shows. Measure full copy time, replication lag at peak and rollback time.
- **Reconcile, not trust.** Compare row counts, aggregate checksums and a sample of semantically compared records; define the acceptable mismatch rate before starting.
- **Know who owns the truth.** At every moment exactly one system is authoritative for each entity. Dual-authority windows are where data corruption lives.
- **Plan for reversal.** Keep the old store writable or re-syncable until the soak ends; write the reverse replication path before cutover.
- **Handle the nasty parts.** Time zones and encodings, null versus empty, identity sequences, large objects, soft-deleted rows, referential integrity gaps, data that the old application tolerated but the new engine rejects.
- **Cleanse deliberately.** Migrating is a chance to fix data, but mixing cleaning with moving makes parity checks impossible. Move first, clean later, or move cleaned data under a documented mapping.
- Consistency during the transition follows the rules in [Consistency and Distributed Transactions](consistency-and-transactions.md).

## Parallel run

A parallel run proves the new path produces the same answers on real traffic.

| Mode | How | Cost | Use for |
|------|-----|------|---------|
| Shadow (mirror) | Copy requests to the new system; discard its responses; compare offline | Moderate; double compute for the mirrored slice | Read paths, calculations, pricing, search |
| Dual-run with compare | Both process each request; old response served; differences logged | Moderate | Business logic with deterministic output |
| Canary | Serve a small share of real traffic from the new system | Low | Final validation, performance and error behavior |
| Reconciliation batch | Run both on the same day's data and diff outputs | Low | Financial and reporting systems |

Cautions: shadowing writes needs isolated or idempotent targets so there are no duplicate side effects (emails, charges, shipments); define in advance which differences are expected (timestamps, ordering, rounding) and which fail the check; budget the dual-run duration and cost (a playbook requirement). Set an end date: dual-running forever is the most expensive way to fail.

## Choosing and sequencing

| Heuristic | Why |
|-----------|-----|
| Start with the edge, then the core | Edges (read APIs, reporting, notifications) are low risk and teach the pattern |
| Move by business capability or tenant, not by technical layer | Layer-by-layer leaves everything half-done and coupled |
| Migrate the data last for each slice unless the slice owns it | Avoid shared data stores spanning old and new |
| Keep the number of simultaneous moving parts small | Change one dimension at a time (platform, then database engine, then architecture) |
| Protect migration capacity | Reserve a fixed fraction of team time, and say no to scope growth |
| Measure progress by retired components, not by code written | The old system's footprint is the truth |
| Define the finish line up front | Decommission date, with owner |

## Worked example

A retailer's 12-year-old order management monolith on self-managed VMs and a self-managed database is out of vendor support in 14 months; the business also wants faster delivery of new fulfilment options.

1. **Driver.** A hard end-of-support date (14 months) and a secondary goal of delivery speed. This implies rehost or replatform first, with incremental re-architecture afterwards, not a rewrite.
2. **Phase 1, replatform (months 0 to 5).** Move the database to a managed engine of the same family with snapshot-plus-replication cutover (minutes of downtime, rehearsed twice at full scale: copy 9 hours, lag under 30 seconds at peak); run the monolith in containers on a managed platform. The end-of-support risk is gone.
3. **Phase 2, strangler (months 4 to 14).** Put a gateway in front. First slice: order status reads (read-only, 60 percent of traffic) into a new service with its own read model fed by CDC; shadowed for two weeks with a 0.1 percent mismatch threshold, then canaried 1, 10, 50, 100 percent.
4. **Next slices.** Fulfilment options (new capability, built only in the new system), then promotions, then returns. Each slice has rollback criteria and an owner.
5. **Data.** Each new service owns its data; the monolith's tables for that slice are made read-only, then dropped after a 30 day soak. Order history moves per tenant (region) rather than all at once.
6. **Risks managed.** Undocumented behavior found by shadow comparison (twelve differences found, nine intended-by-business, three bugs); contingency 40 percent; feature freeze on migrated areas.
7. **Finish.** Decommission plan: legacy VMs and licenses removed within 90 days of the last slice; tracked on the decommission board. Governance artifacts follow the [Migration Playbook](../06-architecture-governance/migration-playbook.md).

(Durations and mismatch figures are illustrative.)

## Trade-off table

| Decision | Benefit | Cost |
|----------|---------|------|
| Rehost first | Meets the deadline | Defers benefits; risk of never improving |
| Strangler over rewrite | Incremental, reversible, value early | Long coexistence; facade and sync to run |
| Dual write | No downtime | Consistency risk; prefer CDC or outbox |
| Big bang data cutover | Simple, short coexistence | High risk, no easy rollback |
| Parallel run | Evidence of parity | Compute cost and comparison tooling |
| Per-tenant migration | Limits blast radius | Routing complexity, longer overall duration |

## Numbers to know

| Item | Value |
|------|-------|
| Contingency on estimates for legacy migration | At least 30 to 50 percent unless evidenced otherwise (owner: tech lead) |
| Rehearsal | At production scale within 30 days before cutover |
| Decommission | Within 90 days of cutover completion |
| Consumer notice for breaking change | At least 6 months external, 3 months internal (see API Design) |
| Traffic ramp | 1, 10, 50, 100 percent with automated rollback is a common starting ladder |
| Facade added latency | Target a few milliseconds; measure |
| Database migration tool limits and supported engine pairs | Verify against current provider documentation |

## Anti-patterns

> **Anti-pattern:** The big-bang rewrite. A parallel build with a moving target and a single cutover is the highest-risk path and the usual source of cancelled programmes.

- **Lift and shift, and forget.** Rehosted forever, paying more than before with no follow-up funded.
- **Permanent dual write.** Two sources of truth with a nightly script to reconcile.
- **Migrating layer by layer.** UI first, then services, then data, nothing usable until the end.
- **No decommission.** Old system kept "just in case" for years.
- **Sample-scale testing.** Rehearsing on 5 percent of the data and trusting the duration.
- **Features in both.** Continuing to build in the legacy system while migrating it.
- **Cleaning and moving together.** Parity cannot be checked when both data and shape changed.
- **Hero cutover weekend.** No rollback criteria, everyone exhausted, decisions made at 3 a.m.

## Review questions a Bar Raiser will ask

- What is the driver and the deadline, and which strategy is the smallest change that meets it?
- Where is the seam, and what happens to a request if the new path fails?
- What is the first slice, and why is it low risk?
- How is data moved, who is authoritative at each moment, and how is parity proven?
- What did the full-scale rehearsal show for copy time, replication lag and rollback time?
- What are the rollback criteria, who owns the decision and how fast can you revert?
- What behavior of the old system is undocumented, and how will you discover it?
- When is the old system turned off, and who owns that date?

## Related pages

- [Migration Playbook](../06-architecture-governance/migration-playbook.md)
- [Architecture Styles](architecture-styles.md)
- [Service Boundaries and Domain Design](service-boundaries-and-domain-design.md)
- [Compute Models, Containers and Serverless](compute-models-containers-and-serverless.md)
- [Data Platforms and Analytics Architecture](data-platforms-and-analytics-architecture.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
- [Technical Debt Management](../01-engineering-practices/technical-debt-management.md)
