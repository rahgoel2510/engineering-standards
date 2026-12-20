---
title: Azure Service Selection Guide
labels: azure, service-selection, compute, data, messaging
status: draft
owner: TBD
---

Choosing a service is the most expensive technical decision a team makes in its first week, and the least reviewed. This guide gives a default and a decision path for the common Azure workload categories (compute, data, messaging), explains when the default is wrong, and maps AWS services to their nearest Azure equivalents so engineers who know one cloud can reason about the other. It mirrors the [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md). Azure is not Cubic's default cloud; this guide applies once a design has chosen Azure and recorded why.

> **Tenet:** Choose the most managed service that meets the requirement. Every layer you operate yourself is a layer you page for.

## In 60 seconds

- **Why it matters:** Teams pick a service by familiarity, then carry its patching and on-call work for years. Temporary or permanent: to confirm, because this page does not say. See [Azure to AWS Migration](../11-azure-to-aws-migration/_index.md).
- **What you do:**
    1. Record in an ADR why Azure was chosen over the AWS default.
    2. Pick the most managed service that meets the need.
    3. Try App Service, Container Apps or Functions before AKS (managed Kubernetes) or VMs.
    4. Avoid preview features and retiring services in production.
    5. Record an exit path for data or messaging services that are costly to move.
- **Start with:** [Azure Security and Network Baselines](security-and-network-baselines.md) - rules your chosen services must meet.

## Why this matters

Teams pick a compute platform by familiarity, and it follows them for years: a Kubernetes cluster for a three-container app, a virtual machine for a cron job. The cost is not the hosting bill; it is the patching, the on-call rotation and the platform skill the team must keep. Pick the least operational burden that satisfies scale, isolation, latency and compliance, then change it only when a measured requirement forces you.

The service catalog is also unstable. Products are renamed, tiers are retired and features move between SKUs. Where this guide names a product, verify its current status, tiers and regional availability against current Azure documentation, and check the [Technology Radar](../06-architecture-governance/technology-radar.md) for the Cubic position.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | A design that targets Azure states why Azure was chosen over the AWS default and records the decision in an ADR. | Design review checklist; ADR log lookup |
| Must | Compute, data and messaging services are chosen from the default or alternative lists below. A service outside the lists needs a design review and an ADR. | Technology radar status; design review record; Policy allow list of resource types in Landing Zones (TBD scope) |
| Must | Production workloads use services in a tier with an availability SLA that matches the workload tier and are zone-redundant where the service supports it. | Policy audit on SKU and zone settings; architecture review. Verify the current SLA for each service. |
| Must | Production workloads do not use preview features, preview services or services scheduled for retirement without an approved exception. | Resource Graph query for resource types on the retirement watchlist; Azure Service Health retirement notices reviewed monthly |
| Should | New compute workloads default to a managed platform (App Service, Container Apps or Functions) unless a requirement listed below justifies AKS or virtual machines. | Design review checklist |
| Must | Every data store has a named owner, data classification, backup and recovery design and a tested restore, per [Azure Security and Network Baselines](security-and-network-baselines.md). | Policy for backup configuration; restore test record |
| Must | Messaging choices are justified against delivery semantics (ordering, at-least-once, duplicates, retention, replay) in the design document. | Design review checklist; [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md) |
| Should | Workloads avoid hard coupling to Azure-only constructs where a portable alternative has equal cost, and record exits for any data store or messaging service that would be expensive to move. | ADR field "exit path"; one-way door review |
| Must | The platform team publishes the supported-services list (owner TBD), including retirement dates, and reviews it quarterly. | List in the landing-zone repository; quarterly review record |
| Should | Any new Azure workload with a user-facing component has a documented cost estimate and capacity plan using the sizing guidance in [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md). | Design document section; design review |

## How it works

### Compute decision path

```diagram
title: Azure compute decision path
stages: Event or short task? ~ Functions | HTTP app, standard runtime? ~ App Service | Containers, no cluster skills? ~ Container Apps | Need Kubernetes API or custom scheduling? ~ AKS | Anything else ~ Virtual Machines or Scale Sets
band: Start from the left and stop at the first yes
```

| Service | Use when | Avoid when | Notes |
|---------|----------|-----------|-------|
| Azure Functions | Event-driven, short-running work, glue code, queue and timer triggers | Long-running work, heavy startup, strict latency without a premium plan | Hosting plans differ in cold start, scaling and networking features; verify current plans against documentation |
| Azure App Service | Web apps and APIs in supported runtimes, with built-in deployment slots and autoscale | Needs a custom OS or sidecar-heavy architecture | Mature, low operational burden. Choose a plan tier that supports VNet integration and zone redundancy as required |
| Azure Container Apps | Containerized microservices, background workers, scale-to-zero, event-driven scaling (KEDA based), Dapr when wanted | You need the full Kubernetes API, custom operators or node-level control | Managed environment built on Kubernetes; no cluster to run |
| Azure Kubernetes Service (AKS) | You need Kubernetes APIs, operators, multi-tenant clusters, GPU scheduling, or portability with existing manifests | Fewer than a handful of services and no platform team | Requires a platform team, upgrade cadence, node image patching and policy add-on. Decide between Automatic and Standard mode with the platform team |
| Virtual Machines and Scale Sets | Lift-and-shift, licensing constraints, specialized agents, kernel-level control | A managed alternative exists | You own the OS patching: use Azure Update Manager and image pipelines |
| Azure Container Instances | Single short-lived container, burst tasks | Services that need scaling policies, ingress or service discovery | Simple; limited features |
| Batch and HPC | Large parallel jobs | General services | Specialized |

Defaults:

- **Stateless web or API in a supported language:** App Service.
- **Containerized services without Kubernetes needs:** Container Apps.
- **Event glue and small tasks:** Functions.
- **Platform with many teams and a mature platform group:** AKS, with the platform team owning the cluster, the Policy add-on and the upgrade pipeline.

Moving between these is a two-way door for stateless services if the container is the unit of deployment, and a one-way door once the app depends on platform-specific features such as deployment slots or Dapr components.

### Data decision path

| Need | Default | Alternatives | Notes |
|------|---------|--------------|-------|
| Relational, general OLTP | Azure SQL Database or Azure Database for PostgreSQL Flexible Server | Azure SQL Managed Instance for SQL Server feature compatibility; Azure Database for MySQL Flexible Server | Pick PostgreSQL where the team already uses it. Use Entra ID authentication and private endpoints. Verify high-availability options and failover behaviour per service and tier |
| Globally distributed, low-latency key-value or document | Azure Cosmos DB | Table storage for simple key-value | Partition key design is a one-way door. Choose the consistency level deliberately and model request-unit cost. See [Data Storage and Modeling](../02-system-design/data-storage-and-modeling.md) |
| Objects and files | Azure Storage (Blob) | Data Lake Storage Gen2 (hierarchical namespace) for analytics; Azure Files for SMB or NFS shares | Choose redundancy (LRS, ZRS, GRS and variants) per tier; verify current options |
| Caching and session state | Azure Cache for Redis or its managed successor | In-process cache with a short TTL | Verify the current product naming, tiers and retirement notices before choosing; the Redis offering has been changing. See [Caching](../03-scaling-and-reliability/caching.md) |
| Search | Azure AI Search | Database full-text search for small scale | Check current naming and tier; confirm index rebuild strategy |
| Analytics | Microsoft Fabric or Azure Synapse and Data Factory, per the data platform standard (TBD) | Databricks where chosen by the data team | Data platform ownership sits with the data team (TBD) |

Rules: one primary store per bounded context; sharing a database between services is not allowed (see [Service Boundaries and Domain Design](../02-system-design/service-boundaries-and-domain-design.md)). Consistency expectations are decided before the engine is chosen, not after (see [Consistency and Distributed Transactions](../02-system-design/consistency-and-transactions.md)).

### Messaging decision path

| Need | Use | Why | Avoid when |
|------|-----|-----|-----------|
| Reliable enterprise messaging with queues, topics, sessions, dead-lettering, transactions | Azure Service Bus | Ordering per session, duplicate detection, dead-letter queues, delayed delivery | Massive telemetry streaming |
| Reactive event routing between Azure services and apps (something happened) | Azure Event Grid | Push delivery, filtering, many sources, serverless-friendly | You need ordering, replay or very high throughput streaming |
| High-throughput event streaming, telemetry, log pipelines, replay | Azure Event Hubs | Partitioned log, consumer groups, retention, Kafka-compatible endpoint (verify tiers that include it) | Per-message transactional workflows |
| Simple queue, very large backlog, low cost | Azure Queue Storage | Cheap and simple | Need topics, ordering, dead-lettering semantics |

Decision rule of thumb: commands and work items go to Service Bus; notifications and reactions go to Event Grid; streams go to Event Hubs. Every consumer must be idempotent because delivery is at least once in each of them. Design details, including outbox and idempotency, are in [Asynchronous Messaging and Streaming](../03-scaling-and-reliability/async-messaging.md) and [Event-Driven Architecture and CQRS](../02-system-design/event-driven-and-cqrs.md).

### AWS to Azure mapping

Equivalent does not mean identical. Use this table to orient, then read the Azure documentation for semantics, limits and pricing before you design.

| Category | AWS service | Nearest Azure service | Main difference to check |
|----------|-------------|-----------------------|--------------------------|
| Organization | AWS Organizations, OUs, SCPs | Management groups, Azure Policy, RBAC | Policy both prevents and reports; RBAC scope hierarchy differs |
| Accounts | AWS account | Subscription (inside an Entra ID tenant) | Identity is tenant-wide; subscription is billing and quota boundary |
| Identity | IAM Identity Center, IAM roles | Entra ID, Azure RBAC, PIM, managed identities | Identity directory and resource roles are separate systems |
| Landing zone | Control Tower | Azure Landing Zones, subscription vending | Reference architecture and accelerators rather than a single product |
| Compute (VM) | EC2, Auto Scaling | Virtual Machines, Virtual Machine Scale Sets | Availability zones and scale set orchestration modes |
| Compute (PaaS web) | Elastic Beanstalk, App Runner | App Service | Plan-based pricing |
| Containers (managed) | ECS Fargate, App Runner | Container Apps | Built-in KEDA scaling and Dapr |
| Containers (Kubernetes) | EKS | AKS | Control plane, add-ons and upgrade model |
| Functions | Lambda | Azure Functions | Hosting plans and triggers differ |
| Object storage | S3 | Blob Storage, Data Lake Storage Gen2 | Storage account as a unit; redundancy options |
| Block storage | EBS | Managed Disks | Disk types and performance tiers |
| File storage | EFS, FSx | Azure Files, Azure NetApp Files | Protocol and performance options |
| Relational DB | RDS, Aurora | Azure SQL Database, Azure Database for PostgreSQL and MySQL | HA and replica features differ per engine |
| NoSQL | DynamoDB | Cosmos DB | Throughput and partition models differ |
| Cache | ElastiCache | Azure Cache for Redis or managed Redis successor | Verify current product naming |
| Queue | SQS | Service Bus queues, Queue Storage | Semantics for ordering and dead-lettering |
| Pub/sub | SNS | Service Bus topics, Event Grid | Push versus broker semantics |
| Event bus | EventBridge | Event Grid | Source and filtering models |
| Streaming | Kinesis, MSK | Event Hubs | Kafka endpoint support varies by tier |
| Workflows | Step Functions | Logic Apps, Durable Functions | Code-first versus designer-first |
| API gateway | API Gateway | API Management | Tiers and gateway deployment models |
| CDN and edge | CloudFront, WAF | Front Door, WAF | Combined edge and routing product |
| Load balancing | ALB, NLB | Application Gateway, Azure Load Balancer | L7 and L4 split differs |
| DNS | Route 53 | Azure DNS, Traffic Manager, Front Door | Health routing is a separate product |
| Networking | VPC, PrivateLink, Transit Gateway | VNet, Private Link, Virtual WAN or hub-spoke | See [security baselines](security-and-network-baselines.md) |
| Secrets and keys | Secrets Manager, KMS | Key Vault, Managed HSM | Secrets, keys and certificates in one service |
| Security posture | Security Hub, GuardDuty, Config | Defender for Cloud, Sentinel, Policy | See [detective guardrails](detective-guardrails.md) |
| Audit | CloudTrail | Activity Log, diagnostic settings, Entra ID logs | Control plane versus data plane split |
| Monitoring | CloudWatch | Azure Monitor, Log Analytics, Application Insights | Query language is KQL |
| IaC | CDK, CloudFormation | Bicep, deployment stacks, ARM templates | See [Azure IaC](infrastructure-as-code.md) |
| Cost | Budgets, Cost Explorer | Cost Management | See [tagging and cost](tagging-and-cost-governance.md) |
| Container registry | ECR | Azure Container Registry | Geo-replication tiers |
| Backup | AWS Backup | Azure Backup, Backup vaults | Vault model |

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|-----------|------|
| Most managed service (App Service, Container Apps, Functions) | Default | Needs a capability the platform does not offer | Less control; fewer pages |
| AKS | Platform team exists, Kubernetes is a requirement | Few services | Cluster operations and upgrade work |
| Virtual machines | Lift-and-shift, special licensing | Greenfield | Patching and image pipelines |
| Cosmos DB | Global, low-latency, flexible schema | Relational workloads needing joins and constraints | RU cost modeling; partition key one-way door |
| Azure SQL or PostgreSQL | Relational | Extreme write fan-out | Familiar, scale-up first |
| Service Bus | Reliable work queues | Streaming | Higher per-message cost than Queue Storage |
| Event Hubs | High volume streams | Business commands | Consumer partition management |

## Anti-patterns

> **Anti-pattern:** AKS for a small team's three services "so we can move to another cloud later". You pay the operational cost of Kubernetes now for a portability option you will probably never exercise.

- Choosing a service by what the last project used.
- Using Event Grid as a work queue, or Service Bus as a telemetry pipe.
- A Cosmos DB container whose partition key is the tenant ID for a single huge tenant. One hot partition, one big bill.
- Building on a preview feature in production.
- Ignoring service retirement notices until the retirement month.
- Treating the mapping table as proof that a design transfers between clouds.

## Worked example

A team needs to ingest partner order events, validate them, and write them to a ledger with an audit trail. Requirements: at-least-once delivery, per-partner ordering, dead-lettering for bad messages, and a relational store. They choose Service Bus topics with sessions keyed by partner, a Container Apps worker with scale rules on queue length, and Azure Database for PostgreSQL Flexible Server in the Corp landing zone. Event Grid handles a reaction to completed orders for downstream notification. The ADR records why Azure rather than the AWS default (a partner constraint), the exit path (message schema and relational store are portable; Service Bus sessions are the lock-in), and the cost estimate. The Bar Raiser asks how the worker behaves when a poison message arrives and what the maximum delivery count is set to.

## Review questions a Bar Raiser will ask

- Why this compute service and not a more managed one?
- What is the exit path if this data store or messaging service must move, and what would it cost?
- What are the delivery semantics, and where is the idempotency key?
- Which services in this design are in preview or have a retirement notice?
- What is the SLA of each dependency, and what is the composed availability?
- Which decisions here are one-way doors, and where are the ADRs?

## Related pages

- [Azure Cloud Enforcement](_index.md)
- [Azure Security and Network Baselines](security-and-network-baselines.md)
- [Azure Well-Architected Reviews](well-architected-reviews.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
- [Architecture Styles](../02-system-design/architecture-styles.md)
- [Technology Radar](../06-architecture-governance/technology-radar.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
