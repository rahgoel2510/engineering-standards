---
title: Azure Security and Network Baselines
labels: azure, network, security, key-vault, encryption
status: draft
owner: TBD
---

This page sets the baseline every Azure workload inherits: how networks are shaped (hub-spoke or Virtual WAN), how services are reached privately (Private Link and private endpoints), how traffic is filtered (network security groups and Azure Firewall), how secrets and keys are held (Key Vault and managed identities), how data is encrypted, and how internet traffic enters (Front Door and WAF). It mirrors [Security and Network Baselines](../04-aws-cloud-enforcement/security-and-network-baselines.md) in the AWS section. Baselines are defaults delivered by the landing zone, so a team gets them by doing nothing and has to ask to leave them.

> **Tenet:** Private by default, identity over secrets, encrypted everywhere. A team should have to write a justification to expose something, not to protect it.

## In 60 seconds

- **Why it matters:** Most serious incidents trace to an open data service, a stored credential, an open management port or an over-broad role. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Put an NSG (network security group, a port filter) on every subnet, deny inbound.
    2. Never allow SSH, RDP or WinRM from Any or the internet.
    3. Reach data services through private endpoints; disable public access in Corp.
    4. Send outbound traffic through the hub firewall using UDRs (custom routing rules).
    5. Keep secrets in Key Vault and use managed identities.
- **Start with:** [Azure Preventive Guardrails](preventive-guardrails.md) - Policy that enforces these baselines automatically.

## Why this matters

Most Azure incidents with a customer-visible blast radius share a short list of causes: a data service reachable from the internet, a credential in a config file, a management port open to any source, an over-broad role. A baseline removes the entire list for every team at once. It also makes design review short: reviewers stop asking "is this storage account public?" and start asking whether this workload needs an exception to the answer.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Networks use one of two approved topologies: hub-spoke with a shared connectivity subscription, or Virtual WAN. Workload VNets peer to the hub; no workload VNet peers directly to another workload VNet without an ADR. | Resource Graph query of VNet peerings; Policy audit on peering; topology diagram checked into the landing-zone repo |
| Must | Address space is allocated from a central plan (IPAM) with no overlaps between VNets or with on-premises ranges. | IPAM record compared with Resource Graph VNet inventory in CI; vending pipeline allocates ranges |
| Must | Data services (Storage, SQL, Cosmos DB, Key Vault, Service Bus, Event Hubs, Container Registry, and others on the list owned by Security) are reached through private endpoints in Corp landing zones, with public network access disabled. | Policy deny on `publicNetworkAccess` (see [Azure Preventive Guardrails](preventive-guardrails.md)); Defender for Cloud recommendations |
| Must | Private endpoint DNS uses the central private DNS zones linked to the hub, created by Policy `DeployIfNotExists`, and not per-workload private zones. | Policy compliance on private DNS zone group deployment; DNS resolution test in the pipeline |
| Must | Every subnet has a network security group, and the default for inbound is deny. No NSG rule allows management ports (SSH, RDP, WinRM) from Any or from the Internet. | Policy `Deny` on NSG rules matching those conditions; Defender for Cloud recommendation; Activity Log alert on NSG changes |
| Must | Management access to virtual machines uses Azure Bastion or just-in-time access, not public IPs. | Policy deny on public IP on network interfaces in Corp; Defender for Servers JIT status |
| Must | Outbound internet traffic from workload subnets is routed through Azure Firewall (or an approved network virtual appliance) in the hub with user-defined routes; default outbound access for new subnets is disabled where the platform supports it. | Policy audit on route tables; UDR in IaC; firewall logs in the central workspace. Verify default outbound behaviour against current Azure documentation. |
| Must | Firewall rules are managed as code through Azure Firewall Policy, with application rules by FQDN or FQDN tag for egress, and each rule has an owner and a reason. | Firewall Policy in Git; weekly report of rules without owner metadata |
| Must | Internet-facing HTTP workloads sit behind Azure Front Door (or Application Gateway where Front Door does not fit) with a WAF policy in Prevention mode using the current managed rule set. | Policy requiring a WAF policy association; WAF logs in Log Analytics; quarterly rule review |
| Must | TLS 1.2 or higher is required for all endpoints; certificates are managed (Key Vault integration, Front Door managed certificates) with automatic renewal. | Policy for minimum TLS version per service; Key Vault certificate expiry alert at 30 days |
| Must | DDoS protection is enabled for public IPs in production according to the platform decision (DDoS Network Protection or IP Protection, verify current options and pricing). | Policy audit on VNets with public IPs; Defender for Cloud recommendation |
| Must | Secrets, keys and certificates live in Azure Key Vault with the Azure RBAC permission model, soft delete and purge protection enabled, public access disabled and diagnostic logs on. | Policy definitions for Key Vault settings; Defender for Key Vault alerts |
| Must | Workloads authenticate to Azure services with managed identities. User-assigned identities are used where several resources share an identity or a lifecycle matters; system-assigned otherwise. | Policy audit on resources with connection string or key use; code scan |
| Must | Data at rest is encrypted. Platform-managed keys are the default; customer-managed keys in Key Vault or Managed HSM are required for Confidential and Restricted data classifications. | Policy requiring CMK on data services tagged with those classifications; Defender for Cloud recommendations |
| Must | Virtual machine disks use encryption at host or platform-managed disk encryption as chosen by the platform, never unencrypted disks. | Policy audit on disk encryption; Defender for Servers |
| Must | Production data stores have backups configured with a retention period matching the tier, stored in a separate vault or account with soft delete, tested by restore at least once a year. | Azure Backup or native backup Policy; restore test record. Retention values owned by [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md). |
| Should | Flow logs (VNet flow logs, as the successor to NSG flow logs) are enabled for production networks with traffic analytics where the cost is justified. Verify current retirement dates for NSG flow logs. | Policy `DeployIfNotExists` for flow logs; cost review |
| Must | Workloads are zone-redundant where the service supports it, in line with the workload tier. | Policy audit on zone redundancy for tiered services; architecture review |
| Should | Container images come from the approved Azure Container Registry with vulnerability scanning and image signing enabled where supported. | Registry Policy; Defender for Containers findings |
| Must | Service endpoints are not used as the primary private connectivity mechanism for new designs; private endpoints are. Exceptions are an ADR. | Policy audit on service endpoint configuration |

## How it works

### Network topology

```diagram
title: Hub-spoke network
stages: Internet ~ Front Door and WAF | Hub VNet ~ Azure Firewall, Bastion, private DNS | Spoke VNet ~ app subnets and NSGs | Private endpoints ~ data services
band: On-premises or other clouds connect to the hub through ExpressRoute or VPN gateways
cols: Corp spokes: private only | Online spokes: public ingress through Front Door | Platform subscriptions: shared services
```

| Topology | Use when | Avoid when |
|----------|----------|-----------|
| Hub-spoke with your own hub VNet | Moderate number of spokes, a team that can run the hub, specific NVA needs | Large global estate with many branches |
| Virtual WAN | Many sites, many Regions, branch connectivity, a wish for managed routing | Small estate where the managed hub is more than you need |

Both are one-way doors. Pick one per Region group in the first design, record the ADR, and do not mix them casually. Verify capabilities and limits of the current Virtual WAN and Azure Firewall SKUs against Azure documentation at design time.

Rules for either topology:

- Spokes talk through the hub, and the hub firewall inspects east-west traffic that crosses a trust boundary.
- Keep the hub small and dull. No workloads in the hub.
- Use Azure Firewall Premium where TLS inspection or intrusion detection is a requirement, otherwise Standard. Verify features per SKU in current documentation.
- Allocate a spoke VNet per landing zone subscription. Avoid giant shared VNets that tie unrelated workloads together.

### Private Link, private endpoints and DNS

Private endpoints give a service a private IP address inside your VNet. The common failure is DNS: if the name still resolves to the public address, the client either goes out to the internet or fails when public access is disabled.

1. Create the private endpoint in the workload spoke.
2. Register it in the central private DNS zone for that service (for example the `privatelink` zones documented per service), through a Policy `DeployIfNotExists` that adds the DNS zone group.
3. Link the private DNS zones to the hub VNet, and have spokes and on-premises resolvers use the hub's DNS resolver or Azure DNS Private Resolver.
4. Disable public network access on the service after you confirm the private path with a test.

Test DNS resolution from the workload subnet in the pipeline. Many outages from "turning on Private Link" are DNS, not networking.

### NSGs and Azure Firewall

NSGs are the distributed, stateful, L3 and L4 filters on every subnet or NIC. The hub Azure Firewall is the central filter for egress and cross-spoke traffic. They do different jobs:

| Control | Scope | Use for |
|---------|-------|---------|
| NSG | Subnet or NIC | Allow only the ports and sources a tier needs; segmentation inside a spoke; use application security groups to avoid IP lists |
| Azure Firewall Policy | Hub | Egress control by FQDN, threat intelligence, east-west inspection, central logging |
| WAF on Front Door or Application Gateway | Edge | HTTP threats, bot protection, rate limiting |

An example NSG rule that Policy should reject, so reviewers recognise it:

```bicep
// Example of what NOT to deploy: management port open to the internet
securityRules: [
  {
    name: 'allow-rdp-any'
    properties: {
      priority: 100
      direction: 'Inbound'
      access: 'Allow'
      protocol: 'Tcp'
      sourceAddressPrefix: '*'
      sourcePortRange: '*'
      destinationAddressPrefix: '*'
      destinationPortRange: '3389'
    }
  }
]
```

### Key Vault and managed identities

- One Key Vault per workload and environment, not a shared vault for a subscription. This keeps RBAC and the blast radius clean. Use a central vault only for platform-owned secrets.
- Use the Azure RBAC permission model, not legacy access policies, and assign roles to managed identities at vault scope. Applications get `Key Vault Secrets User` or the narrower built-in role that matches their need.
- Enable soft delete and purge protection. Purge protection is irreversible for the retention period, so choose it deliberately (the Policy default requires it).
- Prefer references that resolve at runtime (App Service and Functions Key Vault references, Container Apps secret references, CSI driver on AKS) over copying secrets into configuration.
- Prefer no secret at all: managed identity authentication to SQL, Storage, Service Bus, Cosmos DB and Key Vault.
- Rotate automatically where the service supports it; alert on expiry.

A managed identity example in Bicep, to adapt:

```bicep
resource id 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-partner-integration-prod'
  location: location
}

resource kvRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(vault.id, id.id, 'kv-secrets-user')
  scope: vault
  properties: {
    principalId: id.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '<key-vault-secrets-user-guid>')
  }
}
```

The GUID is a placeholder. Look up the built-in role definition ID in current documentation.

### Encryption

| Layer | Default | Stronger option | When required |
|-------|---------|-----------------|---------------|
| At rest, platform | Platform-managed keys on Azure storage and database services | Customer-managed keys in Key Vault or Managed HSM | Confidential and Restricted data |
| At rest, VM disks | Server-side encryption with platform-managed keys, encryption at host | Customer-managed keys | Same |
| In transit | TLS 1.2 or higher | Mutual TLS at the edge for partner APIs | Partner contracts |
| Application-level | None | Client-side or field-level encryption | Restricted data with a specific design requirement |

Customer-managed keys create an availability dependency: if the vault or key is lost, the data is unreadable. Pair CMK with purge protection, key backup and a tested recovery procedure. Check which services support CMK and with which key types in current documentation.

### Internet ingress: Front Door and WAF

Front Door gives global entry, TLS termination and WAF. Standard patterns:

- Origins are private where possible (Private Link to the origin on the premium tier; verify support for each origin type) or locked to Front Door through the service tag and header check.
- WAF in Prevention mode with the current managed rule sets; run new rule sets in Detection mode first and tune. Custom rules for rate limiting.
- Application Gateway with WAF fits regional, VNet-internal ingress, or cases Front Door does not support.
- Do not expose origin endpoints directly. A WAF that can be bypassed by calling the origin is theatre.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Private endpoints everywhere | Corp workloads, sensitive data | Cost-sensitive dev with no sensitive data | Per endpoint charge plus DNS operations |
| Service endpoints | Legacy designs only | New designs | Weaker isolation than private endpoints |
| Azure Firewall Standard | Egress control, central logging | Tiny single-spoke estates | Fixed hourly cost plus data processing; verify pricing |
| Azure Firewall Premium | TLS inspection, IDPS required | No such requirement | Higher cost |
| Platform-managed keys | Default | Regulatory CMK requirement | Low |
| Customer-managed keys | Restricted data | Everything else by default | Key lifecycle and availability risk |
| Front Door | Global, internet-facing HTTP | Internal-only apps | Per-request and data transfer charges; verify |

## Anti-patterns

> **Anti-pattern:** Disabling public network access on a service before DNS for its private endpoint resolves. The service is now unreachable by everyone, including the person fixing it.

- NSG rules written by IP address for services whose IPs change. Use service tags and application security groups.
- Per-team private DNS zones for the same service, producing split-brain resolution.
- One Key Vault for the whole subscription with Contributor access for the team (Contributor can grant itself data access on legacy access-policy vaults; use RBAC).
- Customer-managed keys everywhere "for safety" with no key recovery test.
- WAF in Detection mode permanently because tuning is hard.
- Public IPs on virtual machines for administration, rather than Bastion.

## Worked example

A team stands up an internal order API on Container Apps in a Corp spoke. The vending baseline already gave them a spoke VNet, a subscription-level NSG policy and central private DNS zones. They deploy a Cosmos DB account and a Key Vault with private endpoints; Policy adds the DNS zone groups automatically. The app uses a user-assigned managed identity with data-plane roles on Cosmos DB and Key Vault, so there are no keys in configuration. Outbound calls to a partner go through the hub firewall, which allows exactly one FQDN. The only thing the team asks the platform for is a firewall rule, via a pull request that records the owner and reason.

## Review questions a Bar Raiser will ask

- Which of your resources have a public endpoint, and why does each need one?
- How does a name resolve to your private endpoint, from your subnet and from on-premises?
- What secrets does this workload hold, where, and how are they rotated?
- Who can read these keys, and what happens to the data if the key is lost?
- What does the WAF block today, and when did you last review its rule exclusions?
- What is the egress allow list for this workload and who owns each rule?
- Is this workload zone-redundant, and have you tested a zone failure?

## Related pages

- [Azure Preventive Guardrails](preventive-guardrails.md)
- [Azure Detective Guardrails](detective-guardrails.md)
- [Azure Infrastructure as Code](infrastructure-as-code.md)
- [Azure Service Selection Guide](service-selection-guide.md)
- [Security and Network Baselines (AWS)](../04-aws-cloud-enforcement/security-and-network-baselines.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Availability and Disaster Recovery](../03-scaling-and-reliability/availability-and-disaster-recovery.md)
- [Load Balancing](../03-scaling-and-reliability/load-balancing.md)
