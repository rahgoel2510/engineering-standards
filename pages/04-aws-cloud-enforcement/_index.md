---
title: AWS Cloud Enforcement
labels: aws, enforcement, governance
status: draft
owner: TBD
---

Cubic runs on AWS. This section defines how AWS usage is enforced: which accounts exist, which actions are impossible, which misconfigurations are detected and how fast they must be fixed, and how infrastructure reaches production. Every standard here names the mechanism that verifies it (an SCP, a Config rule, a Security Hub control, a CI check). A standard without a mechanism is a wish, and wishes do not scale past a handful of teams.

> **Tenet:** Good intentions do not scale; mechanisms do. If a rule matters, a machine must enforce it before the change lands or detect it within hours after.

## How enforcement is layered

```text
 Layer 1  PREVENT   SCPs, permission boundaries, IaC policy gates   (cannot be done)
 Layer 2  DETECT    Config, Security Hub, GuardDuty, Access Analyzer (found within minutes)
 Layer 3  REMEDIATE SSM Automation, Lambda, ticket + SLA             (fixed within SLA)
 Layer 4  GOVERN    Well-Architected reviews, exceptions registry    (decided, dated, owned)
```

Prefer a higher layer when the cost of a false positive is acceptable. Prevent what is never legitimate; detect what is sometimes legitimate; review what needs judgment.

## Pages in this section

| Page | What it decides |
|------|-----------------|
| [Account Strategy and Landing Zone](account-strategy-and-landing-zone.md) | OU and account structure, Control Tower, account vending, identity |
| [Preventive Guardrails (SCPs and IAM)](preventive-guardrails.md) | Example SCPs, permission boundaries, IAM and session standards |
| [Detective Guardrails and Findings SLAs](detective-guardrails.md) | Config, Security Hub, GuardDuty, CloudTrail, severity SLAs |
| [Infrastructure as Code Standards](infrastructure-as-code.md) | CDK and Terraform standards, state, drift, policy-as-code, pipeline gate |
| [Security and Network Baselines](security-and-network-baselines.md) | VPC design, endpoints, egress, WAF, TLS, KMS, secrets, backup |
| [Tagging and Cost Governance](tagging-and-cost-governance.md) | Required tags, tag policies, budgets, anomaly detection, FinOps cadence |
| [Well-Architected Reviews](well-architected-reviews.md) | Six-pillar review triggers, scoring, remediation tracking |
| [Cloud Exceptions Process](exceptions-process.md) | Time-boxed exceptions, compensating controls, registry |
| [AWS Service Selection Guide](aws-service-selection-guide.md) | Default and alternative services by workload category |

## Standard ID map

All standards in this section use `STD-AWS-NNN`. Ranges are reserved per page so IDs stay stable.

| Range | Page |
|-------|------|
| 001-010 | Account Strategy and Landing Zone |
| 011-025 | Preventive Guardrails |
| 026-040 | Detective Guardrails |
| 041-055 | Infrastructure as Code |
| 056-075 | Security and Network Baselines |
| 076-090 | Tagging and Cost Governance |
| 091-100 | Well-Architected Reviews |
| 101-110 | Exceptions Process |
| 111-120 | Service Selection |

## Related sections

- [Security Engineering](../01-engineering-practices/security-engineering.md) for application-level security practice.
- [CI/CD and Deployment Safety](../01-engineering-practices/ci-cd-and-deployment-safety.md) for pipeline design.
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md) for multi-AZ and multi-Region design.
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md) for sizing and unit economics.
- [Standards Lifecycle and Exceptions](../06-architecture-governance/standards-lifecycle-and-exceptions.md) for how standards change.
