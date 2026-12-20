---
title: Identity and Network Migration
labels: migration, identity, network, dns, federation
order: 6
status: draft
owner: TBD
---

Identity answers "who is this?". Network answers "how do they reach it?". Both must work in two clouds at once while the move is under way. This page covers how people and workloads get access on AWS, how the two clouds talk during coexistence, and how traffic is moved at cutover.

Product behaviour changes. Verify each service and feature against current AWS and Microsoft documentation before design.

> **Tenet:** Coexistence is a planned state with a start and an end. Every bridge we build between the clouds has an owner and a removal date.

## In 60 seconds

- **Why it matters:** A call to an unplanned Azure service gets opened to the internet "for a day" and stays open. Long-lived keys leak into logs.
- **What you do:**
    1. Sign people in through IAM Identity Center, federated to the corporate identity provider.
    2. Give workloads IAM roles; create no long-lived access keys.
    3. Join the clouds only by private links or encrypted tunnels.
    4. List every bridge in a register with an owner and a removal date.
    5. Lower the DNS TTL (cache time) early, then shift traffic in steps.
- **Start with:** [Application Refactoring and CI/CD Port](application-refactoring-and-cicd-port.md) - how code and pipelines change for the move.

## Why this matters

A team moves its API to AWS. It still calls a service on Azure that is open only to Azure addresses. The call fails in production because no one planned the path. In a hurry, someone opens the Azure service to the public internet "for a day". Three months later it is still open.

Or a team creates long-lived AWS access keys for a pipeline because Entra ID app registrations do not exist on AWS. Keys leak in a log. Plan identity and network early so these shortcuts are not needed.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Human access to AWS is through IAM Identity Center federated to the corporate identity provider, with group-based assignments. No IAM users for people. | IAM user report (expected zero for humans); [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md) |
| Must | Workloads on AWS use IAM roles with short-lived credentials. Long-lived access keys are not created for migrated workloads. | IAM credential report; Config rule on access keys |
| Must | Each Entra ID group, app registration and role assignment used by a workload is listed and mapped to an AWS role or permission set, with least privilege reviewed. Permissions are not copied one to one. | Access mapping table in the design; Security review |
| Must | Coexistence connectivity between Azure and AWS uses private links or encrypted tunnels only. No service is opened to the public internet to bridge the clouds. | Network review; [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md) checks |
| Must | Address ranges for AWS networks are planned with no overlap with Azure ranges in use, before the first VPC is created. The plan is recorded. | IP address plan in the programme records |
| Must | Every coexistence bridge (link, tunnel, trust or shared secret) is listed in a register with an owner and a removal date, and is removed at wave exit. | Bridge register; wave exit checklist |
| Must | Traffic cutover uses a pre-agreed method (DNS, weighted routing, or load balancer change), with TTL lowered at least one TTL period before the change and a tested way back. | Cutover runbook; DNS change log |
| Should | Secrets and certificates are issued fresh on AWS, not exported from Azure. | Secrets Manager and ACM records; review |

## How it works

### Identity: people

On Azure, the identity provider is Entra ID. On AWS, AWS IAM Identity Center is the standard way to give people access to accounts. The usual approach is to keep the corporate identity provider as the source of truth and federate it to IAM Identity Center. Then people keep their login, and access is granted by group.

Steps:

1. Decide which identity provider stays authoritative. This is an ADR and a one-way door for the programme (see [One-Way and Two-Way Doors](../06-architecture-governance/one-way-and-two-way-doors.md)).
2. Connect it to IAM Identity Center and sync groups.
3. Build permission sets by job role, such as read-only, developer or operator. Follow the account model in [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md).
4. Map each Entra ID group to an AWS group and permission set. Review for least privilege rather than copying.
5. Test sign-in, session time and break-glass access.

### Identity: workloads

On Azure, workloads often use managed identities or app registrations. On AWS, workloads use IAM roles, assumed by the running service. Pipelines assume a role using short-lived tokens, not stored keys. For customer sign-in, Amazon Cognito or a federation to the existing customer identity provider are options; this is a design decision, not a default. Verify current federation and token features in the documentation.

Handle these cases:

| Case | Azure side | AWS approach |
|------|------------|--------------|
| Service calls another service | Managed identity | Role per service with a narrow policy |
| Pipeline deploys infrastructure | Service connection | Role assumed with short-lived credentials from the pipeline tool |
| App needs a secret | Key Vault reference | Secrets Manager read through the role |
| Cross-cloud call during coexistence | Token from Entra ID | Agree a trust method per bridge; time-box it; record it |

### Federation during coexistence

For a period, some services on Azure call services on AWS and the reverse. Each call needs an identity both sides trust. Keep it simple.

- Prefer one trust direction per bridge. Avoid circular trust.
- Use short-lived tokens issued by the identity provider or the cloud, not shared secrets.
- Log every cross-cloud call with source, target and identity.
- List the bridge in the register with a removal date.

### Network: connectivity during coexistence

```diagram
title: Coexistence network
caption: A temporary private path between the clouds
stages: Plan ~ address ranges with no overlap | Link ~ private connection or encrypted tunnel | Route ~ only the paths each wave needs | Watch ~ latency, loss, throughput alarms | Remove ~ tear down at wave or programme exit
band: Every route is listed in the bridge register with an owner and a removal date
cols: No public bridging | Least-open routes | Log flows | Test failure paths
```

The common building blocks are a private dedicated link such as AWS Direct Connect, or an encrypted VPN, joined to AWS Transit Gateway or a VPC. On the Azure side the corresponding pieces are ExpressRoute or VPN Gateway and the virtual network. Service names and features should be verified. The design choice depends on bandwidth and latency needs, and those figures are TBD per programme.

Rules of thumb:

- Open only the routes a wave needs. Do not join entire networks "to be safe".
- Expect extra latency between clouds. Chatty calls across the link are a design smell.
- Data transfer between clouds usually has a cost. Track it in the [cost page](cost-and-finops-during-migration.md).
- Test failure: what happens when the link is down? Decide before cutover.

### DNS and traffic cutover

DNS is the main switch. Plan it in advance.

1. **Inventory names.** List every name pointing to the workload, including internal ones and ones in other teams' config.
2. **Lower TTL.** Lower the time-to-live at least one old TTL period before the change, so clients refresh quickly. Restore it after stability.
3. **Prepare the target.** The AWS endpoint serves traffic correctly on a test name first. Certificates are in place.
4. **Shift gradually.** Use weighted routing or a staged load balancer change, such as 1, 10, 50, then 100 percent, with checks between steps. Percentages are an example; set real ones in the wave plan.
5. **Keep a way back.** The Azure endpoint stays live and tested. Switching back is one change, rehearsed.
6. **Clean up.** After the rollback window, remove old records and the Azure endpoint.

Front Door and API Management carry routing and policy logic. Their AWS equivalents differ; see the [service mapping](azure-to-aws-service-mapping.md). Compare rules one by one before you shift traffic.

## Worked example

A team has a web API behind Front Door that calls an internal Azure service. Plan: build the AWS stack with IAM roles; set up a private tunnel with narrow routes between the two networks (the route is listed in the bridge register, removal date TBD); federate people via IAM Identity Center. Two days before cutover they lower the DNS TTL. Cutover uses weighted routing at 1 percent, then 10, then 50, then 100, each with a short watch. The Azure endpoint stays live for the rollback window. After exit, they delete the tunnel routes and the old DNS records and close the register lines.

## Try it

1. List every identity your workload uses on Azure: people groups, managed identities, app registrations.
2. For each, write the AWS equivalent and the narrowest permission it needs.
3. List every DNS name that points at the workload and the TTL of each.

## Anti-patterns

> **Anti-pattern:** Opening an Azure service to the internet "just for the migration".

- Long-lived access keys for pipelines.
- Copying Entra ID roles into AWS policies one to one.
- Overlapping address ranges discovered after the link is up.
- Bridges with no owner or end date.
- Raising the TTL back up before the rollback window ends.
- Forgetting internal DNS names held by other teams.

## Review questions

- Which identity provider is the source of truth and where is the ADR?
- Which workload identities exist and what is each one allowed to do?
- What does each coexistence bridge carry, and when does it go?
- What is the DNS plan, TTL and way back?
- What happens to our service if the link between clouds drops?

## Related pages

- [Azure to AWS Migration](_index.md)
- [Account Strategy and Landing Zone](../04-aws-cloud-enforcement/account-strategy-and-landing-zone.md)
- [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md)
- [Networking and Edge Design](../02-system-design/networking-and-edge-design.md)
- [Security Architecture and Zero Trust](../02-system-design/security-architecture-and-zero-trust.md)
- [Cutover, Rollback and Decommission](cutover-rollback-and-decommission.md)
