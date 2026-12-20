---
title: Cloud Exceptions Process
labels: aws, exceptions, risk, governance
status: draft
owner: TBD
---

Standards that never bend break the teams that must ship; standards that bend silently stop being standards. The cloud exceptions process is the controlled release valve: a team that cannot meet a Must statement files a time-boxed request, names compensating controls, gets a named approver, and is tracked in a registry that expires on a date. Exceptions are a mechanism for honest risk acceptance, not a way around review. This page defines the request, approval, expiry, registry and how exceptions are enforced technically.

**Which page applies.** This page owns exceptions to the cloud (AWS) Must statements in this section, including the 90, 180 and 365-day limits below. Exceptions to any other standard in the handbook follow [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md), which owns the standards-exception rules (maximum 6 months, two renewals). If a request fits both, use this page and note the standard owner in the request. Whether the two kinds share one registry is TBD.

> **Tenet:** Every exception has an owner, an expiry date and a compensating control. No expiry, no exception.

## In 60 seconds

- **Why it matters:** A bucket opened "for a week" and never recorded can hold customer exports a year later, with no owner for the risk.
- **What you do:**
    1. File a request before any deviation from a Must rule reaches production.
    2. Name the justification, risk owner, narrow scope and compensating controls.
    3. Build and verify compensating controls before approval takes effect.
    4. Get approval from someone who is not the requester.
    5. Set an expiry: 90 days by default, 365 at most, no auto-renewal.
- **Where it fits:** Use it at EWP design when a design cannot meet a rule, and while you operate until expiry; it applies now to new AWS work and to exceptions during a migration (see [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md)).
- **Start with:** [Preventive Guardrails (SCPs and IAM)](preventive-guardrails.md): see which rules an exception would relax.

## Why this matters

A team needs an S3 bucket readable by a partner and flips Block Public Access off "for a week". Nobody records it. A year later the bucket holds customer exports, the original engineer has moved teams, and the finding is suppressed because "it is known". An exception process would have forced three decisions at the start: a narrower design (presigned URLs or a cross-account role), a compensating control (access logging and an alarm), and an end date. The goal is not to say no; it is to ensure that when the answer is yes, someone is accountable and the risk is visible.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Any deviation from a Must statement in this section requires an approved exception recorded in the registry before the deviation reaches production. | Security Hub suppression automation rejects suppressions without a valid exception ID tag; SCP exemption lists reference exception IDs |
| Must | Every exception has a maximum duration: 90 days default, 180 days for Medium risk with a funded remediation plan; no more than 365 days; no automatic renewal. | Registry field validation; expiry job |
| Must | Each request names a business justification, risk assessment, scope (accounts, resources), compensating controls, remediation plan with milestones, and a risk owner. | Request form schema (required fields) |
| Must | Approval authority scales with risk: Low by the engineering manager and a security reviewer; Medium by the director and Platform Security; High by the VP and CISO delegate; Critical or any exception to Security-pillar Musts affecting Restricted data requires the security risk board. | Registry approval workflow; approver must differ from requester |
| Must | Compensating controls are implemented and verified before approval takes effect, not promised. | Reviewer checklist with evidence links; Security Hub automation rule reopens if the control resource is missing |
| Must | Exceptions are scoped to the narrowest resource set (resource ARNs, tags or one account) and tagged `exception-id` on the affected resources. | Config `required-tags` extended for `exception-id`; registry scope checked against tags weekly |
| Must | Expiry triggers automatically: notice at 30 and 7 days; on expiry findings reopen, SLAs resume, and the resource is flagged. Renewal is a new request with a new review. | Scheduled job; Security Hub finding workflow state reset |
| Must | The registry is the single source of truth and is reviewed monthly by Platform Security and quarterly by the architecture committee, with counts by category, owner and age. | Registry dashboard; committee minutes |
| Should | A pattern of 3 or more similar exceptions in 2 quarters triggers a review of the standard itself (relax it, improve the tooling, or enforce). | Quarterly roll-up; see [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md) |
| Must | Emergency exceptions during an incident may be verbally approved by the on-call director, then documented within 1 business day and expire in 7 days unless regularized. | Incident ticket link required in the retroactive request |

## How it works

### Lifecycle

The flow below follows one cloud exception from the request to its expiry, including the scoped relaxation of a service control policy (SCP) or a Config rule that the registry entry makes possible.

```flow
title: Life of a cloud exception
caption: No expiry, no exception: every exception ends in remediation or a new review. Click a stage for details.
lanes: Requester | Platform Security and approvers | Automation
stage: Request
  lane: Requester
  icon: inbox
  purpose: The requester files a pull request or form, with the justification, risk, narrow scope and compensating controls, before the deviation reaches production.
  owner: Requester
  artifact: Request with exception ID
stage: Triage
  lane: Platform Security and approvers
  icon: review
  purpose: The request is triaged within 2 business days.
  owner: Platform Security
stage: Risk review
  lane: Platform Security and approvers
  icon: shield
  purpose: Reviewers check the risk rating and that compensating controls are implemented and verified, not promised.
  gate: Controls verified with evidence
stage: Approval
  lane: Platform Security and approvers
  icon: check
  purpose: An approver who is not the requester signs, with authority that scales with risk; turnaround is 2 business days for Low, 5 for Medium and 10 for High.
  owner: Approver by risk rating
stage: Registry entry
  lane: Automation
  icon: doc
  purpose: The exception is recorded with its exception-id and expiry date, and the affected resources are tagged.
  artifact: Registry entry
stage: Apply scoped relaxation
  lane: Automation
  icon: cloud
  purpose: The narrowest relaxation is applied, such as an SCP exemption, a Config rule exclusion or a suppression with an expiry.
  gate: The registry entry is unexpired
stage: Active and monitored
  lane: Automation
  icon: run
  purpose: Reminders go to the requester at 30 and 7 days before expiry.
stage: Expire
  lane: Requester
  icon: flag
  purpose: On expiry findings reopen and the resource is flagged; the requester remediates, or files a new request that gets a new review.
  owner: Requester
  gate: Renewal is a new request, not an extension
```

Target turnaround: Low in 2 business days, Medium in 5, High in 10. An exception request that sits unreviewed is a platform failure, tracked as a metric.

### Request fields

| Field | Required content |
|-------|------------------|
| Exception ID | Generated: `EXC-YYYY-NNN` |
| Standard violated | The page title and the exact statement of the standard |
| Requester, team, service | Names from the account registry; `owner` tag value |
| Scope | Account IDs, resource ARNs or tag selector; Regions |
| Business justification | Customer or delivery impact of complying; what happens if refused |
| Alternatives considered | At least 2, with why each was rejected |
| Risk assessment | Likelihood, impact, data classification, exposure, risk rating (Low, Medium, High, Critical) |
| Compensating controls | Specific, verifiable controls (see below) with evidence links |
| Remediation plan | Milestones with dates, owner, Jira epic |
| Requested duration | Days, up to the limits; explicit expiry date |
| Approvers | Per risk rating |
| Review cadence | Interim check at half the duration for exceptions over 90 days |

### Compensating controls: examples

| Violation | Acceptable compensating controls |
|-----------|-----------------------------------|
| Public bucket for partner downloads | CloudFront with OAC and signed URLs, WAF rate limit, object-level logging, bucket contains only public-classified data, alarm on unexpected key patterns |
| Instance type outside approved list (GPU job) | Budget cap with alert and action, scheduled shutdown, tag `expiry`, restricted to a Sandbox-class account |
| Temporary SSH access to a host | Time-limited security group rule from corporate egress only, session recorded, rule removed automatically by Lambda at expiry |
| IAM user with access key for a third party that cannot use roles | Key restricted by IP and by narrowly scoped policy, rotated every 30 days, Secrets Manager rotation, alarm on use from other IPs |
| Delayed encryption migration of a legacy volume | Network isolation (no ingress except from one SG), snapshot encryption for backups, dated migration milestone |

A control that is a promise ("we will review logs") is not a control. A control is a resource, an alarm, a policy or a recurring job that can be checked.

### Technical enforcement of an exception

Exceptions are implemented by the narrowest possible relaxation and always carry the ID.

1. SCP exemption: add the specific role ARN to the `ArnNotLike` list with a comment and the exception ID; the SCP repo CI rejects an exemption without an unexpired registry entry.
2. Config: exclude the resource from the rule through a tag-based scope or an exclusion list generated from the registry, not by deleting the rule.
3. Security Hub: an automation rule suppresses the finding and sets a note `EXC-2026-014 expires 2027-03-15`; a scheduled job reopens it at expiry or when the ID is not in the registry.
4. IaC: suppression comments in cdk-nag and Checkov must contain the exception ID (see [Infrastructure as Code Standards](infrastructure-as-code.md)); CI parses the ID and queries the registry.

Registry entry as code (kept in a repo with required reviewers, or in a Jira project with automation):

```yaml
- id: EXC-2026-014
  standard: <page title and statement> (EXAMPLE)
  summary: Public read on partner-downloads bucket
  owner_team: partner-integrations
  risk: Medium
  scope:
    account: TBD-ACCOUNT-ID
    resources: ["arn:aws:s3:::cubic-partner-downloads-TBD"]
  compensating_controls:
    - CloudFront OAC with signed URLs (evidence: link)
    - WAF rate-based rule 1000/5min (evidence: link)
    - Data classification public, verified by weekly Macie job
  approvals: [director-TBD, platform-security-TBD]
  approved_on: 2026-12-15
  expires_on: 2027-03-15
  remediation:
    plan: Replace with presigned URL service
    jira: TBD-1234
  status: active
```

### Governance and metrics

- Monthly review: Platform Security reviews new, expiring and renewed exceptions; the registry shows total active, average age, percent expiring within 30 days, renewals per exception, and exceptions per standard.
- Quarterly: the architecture committee reviews standards with the highest exception counts. Healthy signals are exceptions that end (fixed) rather than renew; unhealthy signals are repeated renewals and any exception older than 365 days (automatically escalated to the director and then closed or promoted to a standard change).
- Reporting: active High exceptions are visible on the weekly business review. See the operating-rhythm section of the handbook.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Time-boxed exception | A real constraint with a plan to remove it | The need is permanent | Review effort, tracking |
| Change the standard | Pattern recurs across teams | One-off situation | Standards lifecycle process |
| Isolated Exceptions OU or sandbox account | Risky experiments, GPU or odd services | Production data | Separate account overhead |
| Compensating control only (no remediation) | Legacy system retiring on a known date | Systems with no end date | Ongoing operational burden |
| Emergency verbal approval | Active incident, minutes matter | Anything planned | Needs retroactive record in 1 day |

Exceptions are two-way doors only if they truly end. A permanent exception is a policy decision wearing a disguise; change the standard instead.

## Anti-patterns

> **Anti-pattern:** The renewal conveyor belt: the same exception renewed every 90 days with the same text. After the second renewal, escalate or fix the standard.

- Approvals by the requester's own manager alone with no independent security review.
- "Compensating control: increased monitoring" with no alarm, no owner, no evidence.
- Wildcard scopes (all buckets in the account) for a single-resource need.
- Suppressing findings in Security Hub without registry linkage; the number looks good while risk grows.
- Treating exceptions as shameful so teams hide deviations instead of declaring them. Make filing easy and unremarkable; make not filing the problem.
- No expiry job. Without automated reopen, the registry is a graveyard.

## Worked example

A product team needs to run a one-off ML training job on `p4d.24xlarge`, blocked by `DenyUnapprovedInstanceTypes` in the NonProd OU. They file EXC-2026-021 with scope one account, justification (a model retrain tied to a customer deadline in 3 weeks), alternatives (use an approved g5 family at 3x longer, rejected for deadline; run in Sandbox, rejected because training data is internal classification), risk Low (cost only, no data exposure), and compensating controls: a USD 6,000 budget with auto-stop action, a scheduled terminate at day 10, and `expiry` tag. The engineering manager and a Platform Security reviewer approve in 1 business day. Platform adds the one role ARN to the SCP exemption list with the ID in a pull request that CI validates against the registry. On day 10 the instance is terminated by the scheduled job, on day 14 the exception expires, the SCP exemption is auto-removed by a registry-driven PR, and the closed entry records actual cost and outcome for the quarterly review.

## Review questions a Bar Raiser will ask

- Why can this team not meet the standard, and what is the cheapest path to meet it?
- What exactly breaks the day this exception expires, and who will notice?
- Which compensating control would catch the failure this exception creates, and where is the evidence it works?
- How many exceptions to this standard are active, and what does that say about the standard?
- Who accepted the risk, and do they have the authority to accept it for the data involved?

## Related pages

- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md)
- [Preventive Guardrails (SCPs and IAM)](preventive-guardrails.md)
- [Detective Guardrails and Findings SLAs](detective-guardrails.md)
- [Infrastructure as Code Standards](infrastructure-as-code.md)
- [Well-Architected Reviews](well-architected-reviews.md)
- [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)
