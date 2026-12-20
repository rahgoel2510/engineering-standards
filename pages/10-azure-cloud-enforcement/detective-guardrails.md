---
title: Azure Detective Guardrails
labels: azure, defender, sentinel, monitoring, findings
status: draft
owner: TBD
---

Preventive controls cannot cover everything: some configurations are legitimate in one context and dangerous in another, and some risks, such as a leaked credential or an unusual sign-in, are only visible in behavior. Detective guardrails continuously evaluate resources and activity, raise findings with a severity, and bind each severity to a deadline and an owner. This page defines the Azure detection stack (Defender for Cloud, Azure Policy compliance, the Activity Log, Azure Monitor with Log Analytics, and Microsoft Sentinel), the automatic remediations, and how alerts reach a person. It mirrors [Detective Guardrails and Findings SLAs](../04-aws-cloud-enforcement/detective-guardrails.md) in the AWS section, and the SLA numbers are owned there.

> **Tenet:** A finding without an owner and a deadline is noise. Every finding routes to a team, carries a severity SLA, and is measured as a number leadership reviews weekly.

## In 60 seconds

- **Why it matters:** Thousands of open findings with no owner hide the five that matter. An auditor can read the backlog age as negligence. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Enable Defender for Cloud with CSPM (continuous checks of your settings) on every subscription.
    2. Send the Activity Log and resource logs to the central workspace.
    3. Route every finding to an owner team with a deadline by severity.
    4. Page a human within 5 minutes for Critical and High alerts.
    5. Test the alert route monthly with a synthetic alert.
- **Start with:** [Azure Preventive Guardrails](preventive-guardrails.md) - the rules that stop problems before they appear.

## Why this matters

A Defender for Cloud dashboard with thousands of open recommendations is a liability, not a control. Nobody knows which five matter, and an auditor can read the backlog age as evidence of negligence. The fix is mechanical: collect signals in one place, route each finding by the owner tag on the subscription or resource, set an SLA per severity, auto-remediate the high-volume boring classes, and escalate on breach. Azure adds a wrinkle: signals live in several products with overlapping names (Defender for Cloud recommendations, Policy compliance states, Defender plan alerts, Sentinel incidents, Azure Monitor alerts). If you do not decide which is the system of record for which question, teams will argue about which dashboard is right.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Defender for Cloud is enabled on every subscription with the foundational CSPM capability, and with the Defender plans described under Baseline Defender plans below for the resource types the subscription uses. | Policy `DeployIfNotExists` for Defender plans; Defender for Cloud environment settings exported and compared with the repo |
| Must | Every subscription exports the Activity Log, and every resource that supports diagnostic settings sends logs and metrics to the central Log Analytics workspace, via Policy. | Policy compliance on the diagnostic settings initiative; coverage target 98 percent, reported weekly |
| Must | The Microsoft cloud security benchmark initiative is assigned at the Cubic root, and compliance state is reviewed per team weekly. | Policy compliance export in Log Analytics; weekly findings report |
| Must | Microsoft Sentinel is enabled on the central workspace with the connectors for Entra ID, Azure Activity, Defender for Cloud and Microsoft 365 Defender (where licensed) and a maintained analytic rule set held as code. | Sentinel repositories sync from Git; connector health query; monthly rule review |
| Must | Findings are remediated within the SLAs in [Detective Guardrails and Findings SLAs](../04-aws-cloud-enforcement/detective-guardrails.md) measured from first detection; Azure severities map to those SLAs per the mapping below. | Weekly findings-age report; SLA breach pages the subscription owner and the director |
| Must | Every alert and finding carries an owner derived from the subscription registry; unowned subscriptions alert the platform on-call. | Alert processing rules and action groups built from the registry; weekly count of unrouted alerts (expected zero) |
| Must | Critical and High alerts reach a human through the on-call tool within 5 minutes. Medium and Low go to a ticket queue or digest. | Action group to paging integration tested monthly with a synthetic alert; delivery latency recorded |
| Must | Security-relevant Activity Log events trigger alerts: Policy assignment or exemption changes, role assignment writes outside the pipeline, diagnostic setting deletion, Key Vault policy or network changes, network security rule changes with source any, and subscription creation. | Alert rules in IaC; quarterly test by performing each action in a canary subscription |
| Must | Activity Log and security logs are retained in an immutable store for the period set by Security and Legal (TBD), separate from the working Log Analytics retention. | Storage account with immutability policy on the Management subscription; Policy check of the setting |
| Should | Low-risk, high-volume findings are auto-remediated using Policy remediation tasks or Logic Apps and Automation runbooks, with owner notification on every fix. | Remediation tasks listed in the Policy repo; weekly remediation count by type |
| Must | Break-glass sign-ins and permanent privileged role assignments raise high-severity alerts. | Sentinel analytic rules in the repo; tested at each break-glass test |
| Should | Each team has a Log Analytics workbook or dashboard showing its open findings by severity, count past SLA, median age and auto-remediation rate. | Workbooks as code; links in the team scorecard |
| Must | Log Analytics workspace access follows least privilege: resource-context access for teams to their own logs, workspace-wide access only for security and platform roles. | Workspace access control mode in IaC; RBAC audit |
| Should | Detection rules have a documented false-positive rate and an owner; rules that exceed a noise threshold (TBD) are tuned or removed within one month. | Sentinel rule metadata; monthly review |
| Must | Cost of ingestion is monitored: daily ingestion per workspace is budgeted and alerts on growth. | Log Analytics usage queries and an alert; see [Azure Tagging and Cost Governance](tagging-and-cost-governance.md) |

## How it works

### The detection stack

The flow below shows how a signal travels from an Azure source to a fixed finding, and how the weekly findings-age report closes the loop.

```flow
title: From signal to fixed finding
caption: Every alert carries an owner, and the weekly report shows how old the findings are. Click a stage for details.
lanes: Azure sources | Central workspace | People
stage: Generate signals
  lane: Azure sources
  icon: cloud
  purpose: The Activity Log, resource logs, Entra ID and Defender plans produce the raw signals.
  owner: Azure platform
stage: Collect
  lane: Central workspace
  icon: doc
  purpose: Diagnostic settings send logs and metrics to the central Log Analytics workspace.
  owner: Platform team
stage: Detect
  lane: Central workspace
  icon: shield
  purpose: Policy compliance, Defender for Cloud and Sentinel rules turn signals into findings and incidents.
  owner: Platform security
stage: Route
  lane: Central workspace
  icon: flag
  purpose: Alert processing rules and action groups send each finding to its owner from the subscription registry.
  owner: Platform team
  gate: Critical and High alerts reach a human within 5 minutes
stage: Fix
  lane: People
  icon: build
  purpose: The owner works a ticket, the finding is auto-remediated, or it is escalated.
  owner: Owning team
stage: Report
  lane: People
  icon: chart
  purpose: A weekly findings-age report goes to the business review.
  owner: Platform team
  link: 08-operating-rhythm-and-metrics/weekly-business-review.md
```

The table below says which product answers which question.

| Product | Answers the question | System of record for |
|---------|----------------------|----------------------|
| Azure Policy compliance | Does this resource match the rule we wrote? | Configuration compliance against our initiatives |
| Defender for Cloud | What is the security posture and what threats are active? | Recommendations, secure score, regulatory compliance views, workload threat alerts |
| Activity Log | Who did what to which resource and when (control plane)? | Audit of management operations |
| Resource logs in Log Analytics | What did the service do (data plane, application, network)? | Investigation and detection queries |
| Microsoft Sentinel | Do signals across sources add up to an incident? | Security incidents and their lifecycle |
| Azure Monitor alerts | Is a metric or log query out of range? | Operational alerts |

The rule: configuration questions go to Policy compliance, threat and posture questions to Defender for Cloud, incidents to Sentinel, operational health to Azure Monitor. Do not copy findings between systems by hand.

### Baseline Defender plans

Enable the foundational posture capability everywhere. Enable the paid Defender plans for the resource types actually in use in the subscription (for example servers, storage, databases, containers, Key Vault, App Service, resource manager). Plan names, scope and pricing change; the platform owner verifies the current list and pricing against Azure documentation each quarter and records the decision. The Defender CSPM paid capability is chosen explicitly, not by default.

### Severity mapping

Defender for Cloud and Sentinel use High, Medium and Low (and Informational) severities. The SLA table in the AWS section has four tiers, so Azure needs a mapping rule.

| Azure severity | Cubic severity | Rule |
|----------------|----------------|------|
| High | Critical or High | Critical if there is confirmed data exposure, active credential compromise, or a threat alert from a Defender plan with attack evidence; otherwise High |
| Medium | Medium | Default |
| Low | Low | Default |
| Informational | none | Not tracked as findings |

Security reviews the mapping each quarter. Clock rules, escalation chain and exception pausing are the same as in the AWS section and are not restated here.

### Activity Log and diagnostic settings

- The Activity Log retains events only for a limited time by default (verify the current period). Export it to the central workspace and to the immutable archive at subscription level, with a Policy that deploys the diagnostic setting.
- Deploy the diagnostic settings initiative with `DeployIfNotExists`, and add a `DenyAction` assignment so workload principals cannot delete the setting. See [Azure Preventive Guardrails](preventive-guardrails.md).
- Prefer resource-specific log tables where supported, over the legacy shared table, to keep queries and cost manageable. Verify support per resource type.
- Send only what you will use. Ingesting every log category from every resource is the quickest way to a surprising invoice. Decide per resource type: security-relevant categories to the workspace, high-volume operational logs to cheaper storage tiers or archive. The platform team keeps the category list in the Policy repo.

### Alerts that must exist

An example Azure Monitor alert on the Activity Log, as Bicep, to adapt. It fires on Policy exemption writes outside the pipeline.

```bicep
resource exemptionAlert 'Microsoft.Insights/activityLogAlerts@2020-10-01' = {
  name: 'alert-policy-exemption-write'
  location: 'global'
  properties: {
    enabled: true
    scopes: [ subscription().id ]
    condition: {
      allOf: [
        { field: 'category', equals: 'Administrative' }
        { field: 'operationName', equals: 'Microsoft.Authorization/policyExemptions/write' }
      ]
    }
    actions: {
      actionGroups: [ { actionGroupId: securityActionGroupId } ]
    }
  }
}

param securityActionGroupId string
```

Filter out the pipeline identity by routing through an alert processing rule or by correlating in Sentinel, rather than by hiding the event. The point is to see every change and judge it.

### Alert routing

1. **Action groups** define who is notified and how (paging integration, email, webhook, Logic App). Create one per owning team, from the registry, in the vending pipeline.
2. **Alert processing rules** attach action groups to alerts by scope or tag, suppress during planned maintenance, and add the default route for unowned subscriptions.
3. **Sentinel automation rules** assign incidents to an owner, set severity and run playbooks.
4. **Logic Apps playbooks** create tickets, post to team channels and, for the safe classes, remediate.
5. **Escalation**: unacknowledged High or Critical alerts escalate at the times defined by the on-call policy. See [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md).

Test the route end to end monthly with a synthetic alert. A pager that has not been tested is a rumor.

### Auto-remediation guidelines

Auto-remediate when the fix is safe, idempotent and reversible: re-enable a diagnostic setting, set a missing tag, turn on secure transfer. Do not auto-remediate when the fix can break traffic or lose data: removing a public IP from a running service, changing firewall rules, rotating a key that a consumer still uses. Those get a ticket and a human. Notify the owner on every automatic fix; a silent fix hides a pipeline that keeps creating the problem. If the same resource is fixed three times in seven days, open a ticket against the owning team's IaC.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| One central workspace | Security needs cross-subscription queries; small and medium estates | Strict regional data residency or very large volume | Single blast radius for access control; needs resource-context RBAC |
| Several workspaces by Region or business unit | Residency or volume reasons | Convenience | Cross-workspace queries and duplicated rules |
| Sentinel on top of the central workspace | You need correlation, incident management and automation | You only need posture reporting | Ingestion-based cost; analytic rule maintenance |
| Defender for Cloud only, no Sentinel | Small estate with limited security staff | Multiple log sources need correlation | Weaker cross-source detection |
| Azure Monitor alert for operational issues | Metric or log thresholds | Security incidents needing triage workflow | Alert fatigue if unowned |

## Anti-patterns

> **Anti-pattern:** Turning on every Defender plan and every regulatory standard on every subscription and hoping teams will triage. Volume without routing and SLAs produces learned helplessness, and a large bill.

- Measuring "recommendations closed" instead of age against SLA; teams close the easy ones and let the High ones rot.
- An action group that emails a distribution list nobody reads.
- Disabling a noisy detection instead of tuning it, so the gap is invisible.
- Forwarding Activity Log only to the workload's own workspace, where a compromised owner can delete it.
- Treating secure score as a goal. It is a trend indicator, not a safety measure.
- Auto-remediating network rules without a canary.

## Worked example

A developer in `partner-integration-nonprod` creates a storage account with shared key access enabled. Policy audit flags it in Corp as non-compliant within the evaluation cycle and Defender for Cloud raises a recommendation. The alert processing rule routes it to the owning team's action group using the subscription registry, a Medium finding is created with a 30 day SLA, and the weekly report shows it by team. Two days later, a Sentinel rule detects a sign-in to that storage account from an unfamiliar location. That correlates with the existing finding and the incident is raised as High, paged to on-call within five minutes, and the key is rotated and shared key access disabled. Both the finding and the incident are closed in the same retrospective.

## Review questions a Bar Raiser will ask

- Where does a misconfiguration in this workload show up, and who gets paged?
- When was the route from alert to a human last tested, end to end?
- What is the age distribution of open findings for this subscription against SLA?
- Which logs can a compromised Owner on this subscription delete?
- What do we ingest, what does it cost per day, and what would we do if it doubled?
- Which detections have fired in the last 90 days, and which have never fired?

## Related pages

- [Azure Preventive Guardrails](preventive-guardrails.md)
- [Azure Infrastructure as Code](infrastructure-as-code.md)
- [Azure Exceptions Process](exceptions-process.md)
- [Detective Guardrails and Findings SLAs (AWS)](../04-aws-cloud-enforcement/detective-guardrails.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
- [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md)
