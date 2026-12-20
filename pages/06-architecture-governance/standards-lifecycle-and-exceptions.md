---
title: Standards Lifecycle and Exceptions
labels: governance, standards, exceptions
status: draft
owner: TBD
---

Standards are mechanisms, not decoration. A standard that is never reviewed becomes obsolete; a standard with no way to deviate becomes ignored or circumvented. This page defines the lifecycle of a standard from proposal to retirement, who approves each step, the quarterly review, and the exception process that lets teams deviate openly, for a limited time, with eyes open about the risk. Exceptions to the cloud Must statements in section 04 follow the same principles but use their own rule set (durations, approvers, technical controls) in [Cloud Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md).

> **Tenet:** Every standard needs a way to be verified and a way to be challenged. A rule without a check is a wish; a rule without an exception path is a trap.

## In 60 seconds

- **Why it matters:** With no exception path, a team quietly switches a check off. Nobody sees the risk, and nobody plans the fix.
- **What you do:**
    1. Give every standard an owner, a level and a way to verify it.
    2. Request exceptions in writing, with risk, controls and a remediation plan.
    3. Limit each exception to 6 months at most (cloud exceptions use their own limits on the cloud page).
    4. Get sign-off from the named authority; security cases also need the security owner.
    5. Review standards yearly; the Architecture Committee (ARC) samples them each quarter.
- **Start with:** [How to Propose a Change](../how-to-propose-a-change.md), to raise a new or changed standard.

## Why this matters

A standard requires TLS 1.2 or newer on all internal endpoints. A team with a legacy device integration cannot comply for six months. With no exception path, the team quietly disables the check; nobody knows the endpoint is exposed, and nobody plans to fix it. With a time-boxed exception, the risk is visible, owned, mitigated (a network allow-list) and expires on a date when someone will be asked what happened.

Conversely, a standard written three years ago for a technology no longer used still blocks teams, and those teams learn to ignore the whole catalog. Lifecycle management keeps the catalog small, current and trusted.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every standard has a unique ID, a level (Must, Should, May), a named owner, a verification mechanism and a status in the lifecycle below. | Standards register validation; publisher check on ID format |
| Must | A new Must standard is approved by the ARC after a review of at least 10 business days and a consultation with affected teams. | ARC register; change record |
| Must | Every Must and Should standard states how compliance is verified (CI rule, SCP, Config rule, review gate, dashboard). A standard with no verification is demoted to May or rewritten. | Quarterly standards review |
| Must | Standards are reviewed at least annually, and the full catalog is sampled every quarter by the ARC. | Review log; staleness report |
| Must | An exception is requested in writing using the required fields, approved by the named authority, time-boxed to a maximum of 6 months and recorded in the exception registry. | Registry; exception audit |
| Must | No exception has an open-ended expiry; renewal requires a new request with evidence of progress and may be granted at most twice before escalating to engineering leadership (TBD). | Registry expiry report |
| Should | The number of open exceptions per standard and per team is reported monthly; a standard with exceptions from more than 20 percent of teams is reviewed for fitness. | Standards adoption dashboard |
| Must | Security-related exceptions require sign-off from the security owner (TBD) in addition to the standard owner. | Approver fields in the registry |

## How it works

### Lifecycle states

The flow below follows a standard from a one-page proposal to retirement, including the review loop that can send an approved standard back to draft.

```flow
title: The life of a standard
caption: A standard moves forward only when its entry requirement is met; data can send it back for review. Click a state for details.
lanes: Proposer and owner | Architecture Committee
stage: Proposed
  lane: Proposer and owner
  icon: doc
  purpose: Any engineer files a one-page proposal with the problem, evidence, proposed rule, verification and cost of compliance.
  owner: Any engineer
  artifact: One-page proposal
  gate: ARC secretary accepts it for triage
stage: Draft
  lane: Proposer and owner
  icon: plan
  purpose: An owner writes the draft statement with its level and verification, and a consultation plan.
  owner: Assigned owner
  gate: ARC chair approves moving on
stage: Approved
  lane: Architecture Committee
  icon: check
  purpose: Review is complete and a migration or adoption plan exists; the effective date for a Must is at least 30 days out.
  owner: ARC for Must, domain owner for Should, ARC chair for May
  gate: Effective date reached
stage: Active
  lane: Architecture Committee
  icon: shield
  purpose: The standard is in force, its verification mechanism is live and adoption is tracked.
  artifact: Adoption data
stage: Under review
  lane: Architecture Committee
  icon: review
  purpose: Data such as exceptions, an incident or a technology change triggers a review ticket with a named reviewer.
  owner: ARC secretary
  detail: An approved or under-review standard can return to Draft to be revised.
stage: Deprecated
  lane: Architecture Committee
  icon: flag
  purpose: The standard is superseded or no longer needed, but is still honored for existing systems until the sunset date.
  owner: ARC
  gate: Replacement identified and sunset date set
stage: Retired
  lane: Architecture Committee
  icon: check
  purpose: The standard is removed from the catalog, verification is removed and the ID is never reused.
  owner: ARC secretary
```

Quarterly, the ARC reviews adoption, exceptions and incidents to decide which standards enter review.

| State | Meaning | Required to enter | Who approves |
|-------|---------|-------------------|--------------|
| Proposed | An idea with a problem statement | One-page proposal: problem, evidence (incident, audit, cost), proposed rule, verification, cost of compliance | Any engineer proposes; ARC secretary accepts for triage |
| Draft | Being written and consulted on | Owner assigned; draft statement with level and verification; consultation plan | ARC chair |
| Approved | Agreed, awaiting effective date | Review completed; migration or adoption plan; effective date at least 30 days out for Must | ARC (Must), domain owner (Should), ARC chair (May) |
| Active | In force; measured | Verification mechanism live; adoption tracked | n/a |
| Under review | Triggered by data (exceptions, incident, technology change) | Review ticket with named reviewer | ARC secretary |
| Deprecated | Superseded or no longer needed; still honored for existing systems until a date | Replacement identified and sunset date set | ARC |
| Retired | Removed from the catalog; ID never reused | Verification removed; communication sent | ARC secretary |

### Level assignment

| Level | Meaning | Deviation | Verification expectation |
|-------|---------|-----------|--------------------------|
| Must | Non-negotiable baseline; violations are defects | Only through an approved exception | Automated or gated wherever possible; failure blocks or alarms |
| Should | Strong default; deviation needs a documented reason | Reason recorded in the design or ADR; no registry entry unless repeated | Review gate or dashboard |
| May | Optional good practice or an allowed pattern | None needed | Informational |

New standards start at Should unless they address a security, safety, legal or serious reliability risk; promotion to Must needs adoption above a TBD threshold and a verification mechanism that is already live. Demotion follows evidence that the rule costs more than it saves.

### Who approves what

| Change | Approver | Consulted | Notice period |
|--------|----------|-----------|----------------|
| New Must standard | ARC, with Bar Raiser review | Affected teams, security, SRE | 30 days before effective |
| New Should standard | Domain owner and ARC chair | Affected teams | 14 days |
| New May standard or guidance | Domain owner | None required | None |
| Promote Should to Must | ARC | Teams with exceptions | 60 days |
| Retire or deprecate | ARC | Affected teams | 30 days |
| Exception (non-security, under 3 months) | Standard owner | Team lead | None |
| Exception (non-security, 3 to 6 months) | Standard owner and engineering manager sponsor | Team lead, affected teams | None |
| Exception (security-related, any duration) | Standard owner and security owner; ARC chair informed | Risk owner, affected teams | None |
| Exception (service tier 1 system or customer-facing impact, any duration) | ARC | Executive risk owner | None |

If more than one row applies, the stricter approver applies.

### Quarterly review

The ARC holds a standards review each quarter (30 minutes inside a regular meeting, plus preparation) with this agenda:

1. **Adoption.** Compliance rate per standard from the [Standards Adoption Tracking](../08-operating-rhythm-and-metrics/standards-adoption-tracking.md) data.
2. **Exceptions.** New, expiring, expired, renewed; patterns by standard and by team.
3. **Incidents.** Which incidents trace to missing or poorly written standards? Which standards would have prevented them?
4. **Friction.** Teams report standards that cost more than they deliver.
5. **Verification gaps.** Standards with no check or with checks that never fire.
6. **Changes.** Proposals, promotions, demotions, retirements.

Output: a short decision log and updated catalog, owned by the ARC secretary.

### Exception request

An exception is a time-boxed, owned acceptance of a risk, not a permanent carve-out.

**Which page applies.** This page owns exceptions to standards in general. Exceptions to the cloud (AWS) Must statements in section 04 follow [Cloud Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md), which owns that rule set (its own durations, risk-based approvers and ID format `EXC-YYYY-NNN`). The examples on the two pages are separate. Whether both kinds share one registry is TBD.

| Field | Description | Required |
|-------|-------------|----------|
| Exception ID | `EXC-NNNN` assigned by registry | Yes |
| Standard(s) | The page title and the statement text | Yes |
| Requestor and owning team | Named individual accountable | Yes |
| System or scope | Service, account, repository, data class | Yes |
| Reason | Why compliance is not possible now; link to the design or ticket | Yes |
| Risk statement | What could go wrong, likelihood, impact, data classes involved | Yes |
| Compensating controls | What reduces the risk in the meantime | Yes |
| Remediation plan | Steps, owners, dates, funded or not | Yes |
| Duration and expiry date | At most 6 months | Yes |
| Approvers | Standard owner, security owner where applicable, risk owner | Yes |
| Customer or regulatory impact | Whether customers, audits or contracts are affected | Yes |
| Review checkpoint | Date at which progress is reviewed (typically at midpoint) | Yes |
| Renewal history | Previous request IDs | If applicable |
| Closure evidence | Proof of remediation | At closure |

### Time-boxing rules

| Duration | Rule |
|----------|------|
| Up to 3 months | Standard owner approves |
| 3 to 6 months | Standard owner plus security (if relevant) plus engineering manager sponsor |
| Renewal (first) | New request; must show progress against the plan |
| Renewal (second) | ARC approves; leadership informed |
| Longest total | 6 months plus two renewals of up to 6 months each is at most 18 months. |
| Beyond second renewal | Not allowed. Fix it, change the standard, or escalate to engineering leadership (TBD) for a documented risk acceptance |

The registry sends reminders to the owner and approvers at 30, 14 and 3 days before expiry. An expired exception becomes a finding: detective controls re-enable, and the owner reports to the ARC.

### Exception registry

The registry is the single source of truth (system TBD). It needs:

- A unique exception ID and status: Requested, Approved, Active, Expiring, Expired, Closed, Rejected.
- Links to the standard, the system, the ADR and the remediation tickets.
- A dashboard of open exceptions by standard, team, age and risk.
- Machine-readable records so that detective controls (for example AWS Config rules, SCP conditions) can suppress known exceptions only until expiry.
- A monthly report to the ARC and a quarterly report to engineering leadership (TBD).

Example record:

```text
id: EXC-0014 (EXAMPLE)
standard: <page title and statement> (EXAMPLE)
scope: legacy-device-gateway, account TBD
reason: Device firmware cannot negotiate TLS 1.2 until firmware release TBD
risk: Eavesdropping on device telemetry; data class: low-sensitivity
compensating-controls: private network path, IP allow-list, 24h alarm on TLS downgrade
remediation: firmware update by TBD; owner TBD
expires: 6 months from approval
approvers: standard-owner TBD, security-owner TBD
review: midpoint
```

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Strict Must with rare exceptions | Security, data protection, safety | Practice is still maturing | Teams blocked; exception volume rises |
| Should by default | Adoption is uneven | Failure is severe | Compliance drifts without checks |
| Automated enforcement | Rule is objective and testable | Rule needs judgment | Effort to build; false positives |
| Gated review enforcement | Needs human judgment | High volume | Reviewer load |
| Short exceptions (3 months) | Fix is near-term | Large remediation | Frequent renewals |
| Long exceptions (6 months) | Hardware or vendor dependency | Convenience | Risk persists; require compensating controls |
| Retire early | Standard no longer pays | Residual risk exists | Possible regression |

## Anti-patterns

> **Anti-pattern:** The permanent exception. An exception that is renewed every quarter with no progress is a decision to ignore the standard without admitting it.

- **Rules without verification.** The catalog is aspirational and compliance is unmeasured.
- **Exceptions in chat.** An approval buried in a thread is invisible to auditors and the registry.
- **Self-approval.** The requestor or their manager approving their own exception.
- **Catalog bloat.** Hundreds of standards nobody can recall; unfocused and widely ignored.
- **Retroactive exceptions.** Seeking approval after the violation was discovered. These are findings, not exceptions, and require a postmortem.
- **No sunset.** Deprecated standards that stay in force by inertia.
- **Treating exception count as shame.** Teams hide issues. Treat the metric as a signal about the standard, not a score on the team.

## Worked example

Team Zeta (TBD) cannot meet the multi-AZ deployment rule (EXAMPLE) for a legacy batch system because the licensed software supports only a single node.

1. Zeta files EXC-0021 (EXAMPLE) with scope, risk (outage of up to 4 hours if the AZ fails; batch can be re-run), compensating controls (automated restore to another AZ from hourly snapshot, tested monthly with a recovery time under 45 minutes), remediation (replace with a clustered alternative; funded; due in 5 months) and a 6-month expiry.
2. The standard owner and the engineering manager sponsor approve (6 months, so the sponsor is needed; no security impact, so the security owner is not required). Because the system supports a customer-visible report, the ARC also approves, as the approvals table requires.
3. At the midpoint review, the registry shows remediation 40 percent complete. The team presents a chart of the milestones; it continues.
4. The replacement ships at month 5. The team files closure evidence; the exception is closed a month early and the detective rule is re-enabled.
5. In the quarterly standards review, the ARC notes that three other teams filed similar exceptions for single-node licensed software, and proposes a Technology Radar Hold entry for that product category.

## Review questions a Bar Raiser will ask

- Which standards does this design deviate from, and where are the exceptions?
- Does each exception have an expiry, compensating controls and a funded remediation plan?
- Who approved it, and are they independent of the requesting team?
- How is each Must verified, and when did that check last fire?
- Which standards produced the most exceptions this quarter, and what does that say about them?
- Are any standards unverified or stale, and what is the plan?

## Related pages

- [Bar Raising](bar-raising.md)
- [Design Review Process](design-review-process.md)
- [One-Way and Two-Way Doors](one-way-and-two-way-doors.md)
- [ADR Log](adr-log.md)
- [Technology Radar](technology-radar.md)
- [Cloud Exceptions Process](../04-aws-cloud-enforcement/exceptions-process.md)
- [Standards Adoption Tracking](../08-operating-rhythm-and-metrics/standards-adoption-tracking.md)
- [How to Propose a Change](../how-to-propose-a-change.md)
