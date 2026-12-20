---
title: Glossary
labels: glossary, reference
status: draft
owner: TBD
---

Use this page to look up any short name or technical term you meet in the handbook. On the published site, hover over a term to see its plain meaning, or click the link to read the page that explains it.

## In 60 seconds

- **Why it matters:** Unexplained jargon is the fastest way to lose a new reader. One shared set of plain meanings keeps everyone talking about the same thing.
- **What you do:**
  1. Find the term in the table below, in alphabetical order.
  2. Read the plain meaning, then open the linked page if you need depth.
  3. If a term is missing or wrong, propose a fix through the change process.
- **Start with:** [Delivery Workflow Glossary](00-delivery-workflow/workflow-glossary.md) for company terms such as EWR, EWP and UMB, or [Engineering Tenets](engineering-tenets.md) for the thinking behind the rules.

Company short names (EWR, SA, SE, TPM, UMB) are not expanded here because their long forms are not yet confirmed. Cloud and AI product facts marked (verify) need a check against current vendor documentation.

| Term | Plain meaning | Where it appears |
|------|---------------|------------------|
| ABAC | Attribute-based access control: access is decided by tags on people and resources, such as "team=payments", not by fixed role lists. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| ACID | Four promises a database transaction makes: all-or-nothing, valid, isolated from others, and saved once committed. | [Consistency and Transactions](02-system-design/consistency-and-transactions.md) |
| ADR | Architecture decision record. A short note that records one design decision, the options considered and why one won. | [ADR Log](06-architecture-governance/adr-log.md) |
| AKS | Azure Kubernetes Service. Microsoft's managed Kubernetes. | [Compute Models](02-system-design/compute-models-containers-and-serverless.md) |
| ALB | Application Load Balancer (AWS). It spreads web requests across servers and can route by URL path. | [Load Balancing](03-scaling-and-reliability/load-balancing.md) |
| API | Application programming interface. The agreed way one program asks another for data or actions. | [API Design](02-system-design/api-design.md) |
| ARC | The Architecture Committee. It reviews designs that contain one-way doors. | [Architecture Committee](08-operating-rhythm-and-metrics/architecture-committee.md) |
| ARN | Amazon Resource Name. The unique address of any AWS resource, used in permission policies. | [Infrastructure as Code](04-aws-cloud-enforcement/infrastructure-as-code.md) |
| ASG | Auto Scaling group (AWS). A set of servers that grows and shrinks with demand. | [Scaling Patterns](03-scaling-and-reliability/scaling-patterns.md) |
| Azure Policy | Microsoft Azure's rule engine. It blocks or flags resources that break company rules, such as a missing tag. | [Preventive Guardrails (Azure)](10-azure-cloud-enforcement/preventive-guardrails.md) |
| Backpressure | A way for a busy part of a system to tell the sender to slow down, instead of letting work pile up until something breaks. | [Asynchronous Messaging and Streaming](03-scaling-and-reliability/async-messaging.md) |
| Bake time | The waiting period after a release, watching dashboards, before widening it to more users. | [Build and Quality Gates](00-delivery-workflow/build-and-quality-gates.md) |
| Bar Raiser | A trained reviewer who checks designs against the quality bar. A practice borrowed from industry; here the handbook uses it for design review. | [Bar Raising](06-architecture-governance/bar-raising.md) |
| Bicep | Microsoft's language for describing Azure resources as code. | [Infrastructure as Code](04-aws-cloud-enforcement/infrastructure-as-code.md) |
| Blast radius | How much breaks if one change goes wrong. Small blast radius means a bad release hurts few users. | [CI/CD and Deployment Safety](01-engineering-practices/ci-cd-and-deployment-safety.md) |
| Boilerplate estimate | A quick, standard-shaped estimate. The exact format is still to be confirmed. | [Design Documents and ROM Estimates](00-delivery-workflow/design-documents-and-rom-estimates.md) |
| Bulkhead | Walling off parts of a system so one overloaded part cannot sink the rest, like ship compartments. | [Resilience Patterns](03-scaling-and-reliability/resilience-patterns.md) |
| Cache-aside | Check the cache first. On a miss, read the database and then store the result in the cache. | [Caching](03-scaling-and-reliability/caching.md) |
| Canary | Release to a tiny slice of users first. If the numbers stay healthy, widen it. | [CI/CD and Deployment Safety](01-engineering-practices/ci-cd-and-deployment-safety.md) |
| Capability | A home for related engineering work. UMB is one example. | [Capabilities and Work Items](00-delivery-workflow/capabilities-and-work-items.md) |
| Carry-over | Committed work that did not finish in the quarter and moves to the next. | [Quarterly Cadence and PI Planning](00-delivery-workflow/quarterly-cadence-and-pi-planning.md) |
| CD | Continuous delivery or deployment. Every change that passes checks can be released automatically. | [CI/CD and Deployment Safety](01-engineering-practices/ci-cd-and-deployment-safety.md) |
| CDC | Change data capture. Reading a database's change log to copy each change elsewhere as it happens. | [Data Platforms and Analytics Architecture](02-system-design/data-platforms-and-analytics-architecture.md) |
| CDK | AWS Cloud Development Kit. Lets you define cloud resources using a normal programming language. | [Infrastructure as Code](04-aws-cloud-enforcement/infrastructure-as-code.md) |
| CDN | Content delivery network. Copies of your content stored close to users so pages load faster. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| Chaos testing | Breaking things on purpose, such as killing a server, to prove the system recovers. | [Testing Strategy](01-engineering-practices/testing-strategy.md) |
| CI | Continuous integration. Every code change is built and tested automatically when pushed. | [CI/CD and Deployment Safety](01-engineering-practices/ci-cd-and-deployment-safety.md) |
| CIDR | A compact way to write a range of IP addresses, such as 10.0.0.0/16. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| Circuit breaker | A switch that stops calling a failing service for a while so the failure does not spread. | [Resilience Patterns](03-scaling-and-reliability/resilience-patterns.md) |
| CMK | Customer-managed key. An encryption key your team controls instead of the cloud default. | [Security and Network Baselines](04-aws-cloud-enforcement/security-and-network-baselines.md) |
| COE | Correction of errors. A written review of an incident: what happened, why, and what will change. An Amazon-style practice borrowed from industry; see the handbook template. | [COE Template](09-templates/coe-template.md) |
| Consistent hashing | A way to spread data or requests across servers so that adding or removing a server moves only a small share of them. | [Scaling Patterns](03-scaling-and-reliability/scaling-patterns.md) |
| Control Tower | AWS service that sets up and governs a multi-account environment with ready-made guardrails (verify against current AWS documentation). | [Account Strategy and Landing Zone](04-aws-cloud-enforcement/account-strategy-and-landing-zone.md) |
| CORS | Cross-origin resource sharing. Browser rules about which websites may call your API. | [API Design](02-system-design/api-design.md) |
| CPU | Central processing unit. The part of a computer that does the computing work. | [Scaling Patterns](03-scaling-and-reliability/scaling-patterns.md) |
| CQRS | Command query responsibility segregation. Use one model for changes and a separate one for reading, so each can be tuned. | [Event-Driven and CQRS](02-system-design/event-driven-and-cqrs.md) |
| CRDT | Conflict-free replicated data type. Data that merges edits from many places without conflicts, like shared documents. | [Consistency and Transactions](02-system-design/consistency-and-transactions.md) |
| CSPM | Cloud security posture management. A tool that scans cloud settings and flags risky ones. | [Detective Guardrails (Azure)](10-azure-cloud-enforcement/detective-guardrails.md) |
| Cutover | The moment traffic switches from the old system to the new one. | [Cutover, Rollback and Decommission](11-azure-to-aws-migration/cutover-rollback-and-decommission.md) |
| CYyy Qn | A quarter name. CY26 Q4 means calendar year 26, quarter 4. | [Quarterly Cadence and PI Planning](00-delivery-workflow/quarterly-cadence-and-pi-planning.md) |
| Dapr | Open-source toolkit that gives microservices ready-made building blocks such as messaging and state (verify). | [Compute Models](02-system-design/compute-models-containers-and-serverless.md) |
| DAST | Dynamic application security testing. Attacks a running app from outside to find weaknesses. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| DB | Database. A system that stores data so it can be found again. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| DDD | Domain-driven design. Shaping software around the real business areas and their words. | [Service Boundaries and Domain Design](02-system-design/service-boundaries-and-domain-design.md) |
| Dead-letter queue | See DLQ. | [Async Messaging](03-scaling-and-reliability/async-messaging.md) |
| Definition of done | The checklist that says work is finished. | [Capabilities and Work Items](00-delivery-workflow/capabilities-and-work-items.md) |
| Definition of ready | The checklist that says work is clear enough to start. | [EWR Intake and Triage](00-delivery-workflow/ewr-intake-and-triage.md) |
| Design document | A short written plan of what will be built and why. | [Design Documents and ROM Estimates](00-delivery-workflow/design-documents-and-rom-estimates.md) |
| DevEx | Developer experience. How easy or painful it is to get work done as an engineer. | [DevEx and DX Core 4](08-operating-rhythm-and-metrics/devex-and-core-4.md) |
| DLQ | Dead-letter queue. A holding area for messages that failed processing, so they can be inspected and retried. | [Async Messaging](03-scaling-and-reliability/async-messaging.md) |
| DMS | Database Migration Service (AWS). Copies a database to a new home with little downtime. | [Migration and Modernization Patterns](02-system-design/migration-and-modernization-patterns.md) |
| DNS | Domain name system. The internet's phone book that turns names like example.com into addresses. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| DORA | DevOps Research and Assessment. Four research-backed measures of delivery speed and stability. | [DORA Metrics Explained](08-operating-rhythm-and-metrics/dora-metrics-explained.md) |
| DR | Disaster recovery. The plan to restore service after a major failure such as losing a region. | [Availability and Disaster Recovery](03-scaling-and-reliability/availability-and-disaster-recovery.md) |
| DX Core 4 | A balanced set of four developer-productivity measures: speed, effectiveness, quality and business impact. | [DevEx and DX Core 4](08-operating-rhythm-and-metrics/devex-and-core-4.md) |
| EARS | Easy approach to requirements syntax. A sentence pattern that makes requirements precise and testable, such as "When X, the system shall Y". | [Kiro Spec-Driven Development](07-ai-engineering/kiro-spec-driven-development.md) |
| EBS | Elastic Block Store (AWS). Disk storage attached to a virtual server. | [AWS Service Selection Guide](04-aws-cloud-enforcement/aws-service-selection-guide.md) |
| EC2 | Elastic Compute Cloud (AWS). Virtual servers you rent. | [AWS Service Selection Guide](04-aws-cloud-enforcement/aws-service-selection-guide.md) |
| ECR | Elastic Container Registry (AWS). A store for container images. | [Compute Models](02-system-design/compute-models-containers-and-serverless.md) |
| ECS | Elastic Container Service (AWS). Runs containers without you managing Kubernetes. | [Compute Models](02-system-design/compute-models-containers-and-serverless.md) |
| EKS | Elastic Kubernetes Service (AWS). Managed Kubernetes for running containers. | [Compute Models](02-system-design/compute-models-containers-and-serverless.md) |
| Error budget | The amount of failure a target allows. A 99.9 percent target leaves about 43 minutes a month to spend on risk. | [Observability and SLOs](01-engineering-practices/observability-and-slos.md) |
| Eventual consistency | Copies of data may disagree briefly, but they agree if you wait. | [Consistency and Transactions](02-system-design/consistency-and-transactions.md) |
| EWP | Engineering work plan. Each EWR is broken down into one. | [EWP: Engineering Work Plan](00-delivery-workflow/ewp-engineering-work-plan.md) |
| EWR | The engineering work request that arrives from the Program team (full name to confirm). | [EWR Intake and Triage](00-delivery-workflow/ewr-intake-and-triage.md) |
| Exception | Approved, time-limited permission to break a standard, with an owner and an end date. | [Exceptions Process](04-aws-cloud-enforcement/exceptions-process.md) |
| ExpressRoute | Azure service for a private network link between a site and Azure. The AWS counterpart is Direct Connect. | [Identity and Network Migration](11-azure-to-aws-migration/identity-and-network-migration.md) |
| Feature flag | A switch in code that turns a feature on or off without redeploying. | [CI/CD and Deployment Safety](01-engineering-practices/ci-cd-and-deployment-safety.md) |
| FIFO | First in, first out. Queue items are handled in the order they arrived. | [Async Messaging](03-scaling-and-reliability/async-messaging.md) |
| FinOps | Managing cloud spend as a shared job between engineering and finance. | [Tagging and Cost Governance](04-aws-cloud-enforcement/tagging-and-cost-governance.md) |
| Gate | A check that must pass before work moves on. | [Build and Quality Gates](00-delivery-workflow/build-and-quality-gates.md) |
| GitOps | Running infrastructure and releases from files in Git; a merged change is the deploy. | [Infrastructure as Code](04-aws-cloud-enforcement/infrastructure-as-code.md) |
| Golden signals | Four core health measures: latency, traffic, errors and saturation. | [Observability and SLOs](01-engineering-practices/observability-and-slos.md) |
| GQM | Goal-question-metric. Start from the goal, ask questions, then pick the numbers that answer them. | [Goal-Question-Metric](08-operating-rhythm-and-metrics/goal-question-metric.md) |
| GSI | Global secondary index (DynamoDB). A second way to look up items by a different key. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| Guardrail | A rule enforced by a machine that stops or flags unsafe changes. | [Preventive Guardrails](04-aws-cloud-enforcement/preventive-guardrails.md) |
| Hallucination | When an AI model states something false with confidence. | [LLM Application Engineering](07-ai-engineering/llm-application-engineering.md) |
| Hedged request | Send a second copy of a slow request to another server and use whichever answers first. | [Performance and Load Testing](03-scaling-and-reliability/performance-and-load-testing.md) |
| Hook | In Kiro, an automatic action triggered by an event, such as running a check when a file is saved. | [Kiro Steering, Hooks and MCP](07-ai-engineering/kiro-steering-hooks-and-mcp.md) |
| Hot partition | One shard or key that gets far more traffic than the others and becomes the bottleneck. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| HRI | High risk issue. A serious problem found in a Well-Architected review that needs a tracked fix. | [Well-Architected Reviews](04-aws-cloud-enforcement/well-architected-reviews.md) |
| HSM | Hardware security module. A tamper-proof device that guards encryption keys. | [Security and Network Baselines](04-aws-cloud-enforcement/security-and-network-baselines.md) |
| HTTP | Hypertext transfer protocol. The language web browsers and servers use to talk. | [API Design](02-system-design/api-design.md) |
| IaC | Infrastructure as code. Servers, networks and settings defined in files and deployed by tools, not clicked by hand. | [Infrastructure as Code](04-aws-cloud-enforcement/infrastructure-as-code.md) |
| IAM | Identity and Access Management (AWS). Controls who can do what in an AWS account. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| Idempotency | Doing the same request twice has the same effect as once, so retries are safe. | [API Design](02-system-design/api-design.md) |
| Idempotency key | A unique label sent with a request so that retrying it does the work only once, for example one payment, not two. | [API Design](02-system-design/api-design.md) |
| IOPS | Input/output operations per second. A measure of disk speed. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| IP | Internet protocol address. The number that identifies a machine on a network. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| IRSA | IAM roles for service accounts (AWS). Lets a Kubernetes workload get its own AWS permissions. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| JSON | A plain-text format for sending structured data between systems. | [API Design](02-system-design/api-design.md) |
| JWT | JSON Web Token. A signed digital pass that proves who a caller is. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| Kiro | AWS's AI development tool that works from written specs. The company plans to use it heavily (verify current features). | [Kiro and Copilot Operating Model](07-ai-engineering/kiro-and-copilot-operating-model.md) |
| KMS | Key Management Service (AWS). Creates and guards encryption keys. | [Security and Network Baselines](04-aws-cloud-enforcement/security-and-network-baselines.md) |
| Kubernetes | Open-source system that runs and manages many containers across servers. | [Compute Models](02-system-design/compute-models-containers-and-serverless.md) |
| Landing zone | A pre-built, secured cloud setup (accounts, network, rules) that new workloads start inside. | [Account Strategy and Landing Zone](04-aws-cloud-enforcement/account-strategy-and-landing-zone.md) |
| Least privilege | Give every person and program only the access they need, nothing more. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| LLM | Large language model. An AI trained on huge amounts of text, such as the model behind a chatbot. | [LLM Application Engineering](07-ai-engineering/llm-application-engineering.md) |
| Load balancer | A traffic director that spreads requests across several servers. | [Load Balancing](03-scaling-and-reliability/load-balancing.md) |
| LOR | Least outstanding requests. Load balancer sends each request to the server with the fewest in-flight requests. | [Load Balancing](03-scaling-and-reliability/load-balancing.md) |
| MCP | Model Context Protocol. A standard way to plug tools and data sources into an AI assistant. | [Kiro Steering, Hooks and MCP](07-ai-engineering/kiro-steering-hooks-and-mcp.md) |
| Medallion | A data layout with bronze (raw), silver (cleaned) and gold (ready to use) layers. | [Data Platforms and Analytics Architecture](02-system-design/data-platforms-and-analytics-architecture.md) |
| MFA | Multi-factor authentication. A second proof of identity, such as a phone prompt, on top of a password. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| ML | Machine learning. Software that learns patterns from data instead of following only hand-written rules. | [LLM Application Engineering and Evals](07-ai-engineering/llm-application-engineering.md) |
| MRI | Medium risk issue. A moderate problem found in a Well-Architected review. | [Well-Architected Reviews](04-aws-cloud-enforcement/well-architected-reviews.md) |
| MSK | Managed Streaming for Apache Kafka (AWS). A managed service for high-volume event streams. | [Async Messaging](03-scaling-and-reliability/async-messaging.md) |
| MTTR | Mean time to restore. The average time to recover after a failure. | [DORA Metrics Explained](08-operating-rhythm-and-metrics/dora-metrics-explained.md) |
| Multi-tenancy | One system serving many customers (tenants) while keeping their data apart. | [Multi-Tenancy and Isolation](02-system-design/multi-tenancy-and-isolation.md) |
| NAT | Network address translation. Lets private servers reach the internet without being reachable from it. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| NDCG | Normalized discounted cumulative gain. A score for how good search ranking is; good results near the top score higher. | [Search System](05-reference-architectures/search-system.md) |
| NFR | Non-functional requirement. A quality the system must have, such as speed, availability or security, rather than a feature. | [Requirements and Capacity Estimation](02-system-design/requirements-and-estimation.md) |
| NLB | Network Load Balancer (AWS). A very fast balancer that works at the connection level. | [Load Balancing](03-scaling-and-reliability/load-balancing.md) |
| NSG | Network security group (Azure). A list of rules allowing or blocking network traffic. | [Security and Network Baselines (Azure)](10-azure-cloud-enforcement/security-and-network-baselines.md) |
| OAuth | A standard for letting an app act for you without sharing your password. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| OIDC | OpenID Connect. A sign-in standard built on OAuth; also lets pipelines get cloud access without stored secrets. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| OLAP | Online analytical processing. Databases tuned for big reports and analysis. | [Data Platforms and Analytics Architecture](02-system-design/data-platforms-and-analytics-architecture.md) |
| OLTP | Online transaction processing. Databases tuned for many small everyday reads and writes. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| One-way door | A decision that is costly or impossible to undo. Borrowed from Amazon-style thinking; here it triggers ARC review. | [One-Way and Two-Way Doors](06-architecture-governance/one-way-and-two-way-doors.md) |
| OPA | Open Policy Agent. A tool that checks changes against rules written as code. | [Preventive Guardrails](04-aws-cloud-enforcement/preventive-guardrails.md) |
| ORR | Production readiness review. A checklist review that a team can run, watch and fix a service before launch. | [Production Readiness Review](01-engineering-practices/production-readiness-review.md) |
| OU | Organizational unit (AWS Organizations). A folder of accounts that shares the same rules. | [Account Strategy and Landing Zone](04-aws-cloud-enforcement/account-strategy-and-landing-zone.md) |
| Outbox | Save an event in the same transaction as the data change, then publish it later, so none are lost. | [Consistency and Transactions](02-system-design/consistency-and-transactions.md) |
| OWASP | Open Worldwide Application Security Project. A community that publishes lists of common security risks. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| P2C | Power of two choices. Pick two random servers and send the request to the less busy one. | [Load Balancing](03-scaling-and-reliability/load-balancing.md) |
| PACELC | A rule of thumb: during a network split pick availability or consistency; otherwise pick speed or consistency. | [Consistency and Transactions](02-system-design/consistency-and-transactions.md) |
| PI | Program increment. The quarterly planning and delivery period. | [Quarterly Cadence and PI Planning](00-delivery-workflow/quarterly-cadence-and-pi-planning.md) |
| PI planning | The once-per-quarter session where teams agree what they will build. Exact agenda to be confirmed. | [Quarterly Cadence and PI Planning](00-delivery-workflow/quarterly-cadence-and-pi-planning.md) |
| PII | Personally identifiable information. Data that can identify a person, such as name or email. | [AI Code Security and Data Rules](07-ai-engineering/ai-code-security-and-data-rules.md) |
| PIM | Privileged Identity Management (Azure). Admin rights are granted only when needed, for a short time. | [Security and Network Baselines (Azure)](10-azure-cloud-enforcement/security-and-network-baselines.md) |
| PITR | Point-in-time recovery. Restore a database to any moment in the recent past. | [Availability and Disaster Recovery](03-scaling-and-reliability/availability-and-disaster-recovery.md) |
| Postmortem | A blameless write-up after an incident. The handbook calls its version a COE. | [On-Call and Incident Response](01-engineering-practices/on-call-and-incident-response.md) |
| PR | Pull request. A proposal to merge code changes that teammates review first. | [Code Quality and Review](01-engineering-practices/code-quality-and-review.md) |
| PRFAQ | A short document written as a press release plus frequently asked questions, used to test an idea before building it. | [Documentation Standards](01-engineering-practices/documentation-standards.md) |
| PrivateLink | AWS feature that lets one service reach another over the private network, never over the public internet. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| Program team | The team that sends EWRs to engineering. | [Roles and Responsibilities](00-delivery-workflow/roles-and-responsibilities.md) |
| Prompt injection | Hidden instructions in text that trick an AI into ignoring its rules. | [Agent and Tool Guardrails](07-ai-engineering/agent-and-tool-guardrails.md) |
| QA | Quality assurance. The checks that confirm software works as intended before release. | [Testing Strategy](01-engineering-practices/testing-strategy.md) |
| QLDB | Amazon Quantum Ledger Database. A ledger database that AWS has retired. Do not choose it for new work; use an append-only table in a relational database instead (verify against current AWS documentation). | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| RAG | Retrieval-augmented generation. The AI first looks up relevant documents, then answers using them. | [LLM Application Engineering](07-ai-engineering/llm-application-engineering.md) |
| RBAC | Role-based access control. People get permissions through roles such as "reader" or "admin". | [Security Engineering](01-engineering-practices/security-engineering.md) |
| RCU | Read capacity unit (DynamoDB). A measure of how much reading a table is provisioned for. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| RDS | Relational Database Service (AWS). Managed SQL databases. | [AWS Service Selection Guide](04-aws-cloud-enforcement/aws-service-selection-guide.md) |
| Read replica | A live copy of a database used for reads, to share the load. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| RFC | Request for comments. A written proposal circulated for feedback before a decision. | [RFC Template](09-templates/rfc-template.md) |
| Rollback | Returning to the previous version after a bad release. | [Validation and Launch Readiness](00-delivery-workflow/validation-and-launch-readiness.md) |
| ROM | A ballpark estimate of effort: a range with assumptions and a confidence level, such as 3 to 6 weeks. The letters stand for rough order of magnitude. | [Design Documents and ROM Estimates](00-delivery-workflow/design-documents-and-rom-estimates.md) |
| RPO | Recovery point objective. How much recent data you can afford to lose, such as 5 minutes. | [Availability and Disaster Recovery](03-scaling-and-reliability/availability-and-disaster-recovery.md) |
| RTO | Recovery time objective. How long you can afford to be down, such as 1 hour. | [Availability and Disaster Recovery](03-scaling-and-reliability/availability-and-disaster-recovery.md) |
| S3 | Simple Storage Service (AWS). Stores files as objects, with near-unlimited space. | [AWS Service Selection Guide](04-aws-cloud-enforcement/aws-service-selection-guide.md) |
| SA | A role that decomposes requirements and shapes the design in the EWP (full name to confirm). | [EWP: Engineering Work Plan](00-delivery-workflow/ewp-engineering-work-plan.md) |
| Saga | A long business process split into steps, each with an undo step if a later one fails. | [Consistency and Transactions](02-system-design/consistency-and-transactions.md) |
| SAST | Static application security testing. Scans source code for security flaws without running it. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| SBOM | Software bill of materials. A list of every library inside a product. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| SCP | Service control policy (AWS). An organization-wide rule that sets the maximum permissions any account can have. | [Preventive Guardrails](04-aws-cloud-enforcement/preventive-guardrails.md) |
| SDK | Software development kit. A ready-made code toolbox for using a service. | [API Design](02-system-design/api-design.md) |
| SDLC | Software development life cycle. The stages software goes through, from idea to retirement. | [AI-SDLC](07-ai-engineering/ai-sdlc.md) |
| SE | A role that works with the SA on decomposition, design and estimates (full name to confirm). | [EWP: Engineering Work Plan](00-delivery-workflow/ewp-engineering-work-plan.md) |
| Service mesh | A layer that handles service-to-service traffic, security and retries for you. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| Sharding | Splitting one large database into smaller pieces spread across servers. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| SLA | Service level agreement. A promise to customers about service levels, often with penalties if missed. | [Observability and SLOs](01-engineering-practices/observability-and-slos.md) |
| SLI | Service level indicator. The measured number behind a target, such as the share of requests that succeed. | [Observability and SLOs](01-engineering-practices/observability-and-slos.md) |
| SLO | Service level objective. The internal target for an SLI, such as 99.9 percent of requests succeed. | [Observability and SLOs](01-engineering-practices/observability-and-slos.md) |
| SNS | Simple Notification Service (AWS). Sends one message to many subscribers. | [Async Messaging](03-scaling-and-reliability/async-messaging.md) |
| SPACE | Five lenses on developer productivity: satisfaction, performance, activity, communication and efficiency. | [SPACE Framework](08-operating-rhythm-and-metrics/space-framework.md) |
| Spec | In Kiro, a set of written files (requirements, design, tasks) that guide the AI before code is written. | [Kiro Spec-Driven Development](07-ai-engineering/kiro-spec-driven-development.md) |
| SQS | Simple Queue Service (AWS). A queue that holds messages until a worker processes them. | [Async Messaging](03-scaling-and-reliability/async-messaging.md) |
| SRE | Site reliability engineering. A role and practice focused on keeping services reliable and releases safe. | [Roles and Responsibilities](00-delivery-workflow/roles-and-responsibilities.md) |
| SSM | Systems Manager (AWS). Tools to manage servers, such as running commands or storing settings. | [AWS Service Selection Guide](04-aws-cloud-enforcement/aws-service-selection-guide.md) |
| SSO | Single sign-on. Log in once and reach many tools. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| Staged rollout | Releasing to a small share of users first, then widening. | [Validation and Launch Readiness](00-delivery-workflow/validation-and-launch-readiness.md) |
| Steering file | In Kiro, a markdown file of standing rules and context the AI reads on every task. | [Kiro Steering, Hooks and MCP](07-ai-engineering/kiro-steering-hooks-and-mcp.md) |
| Strangler | Replace an old system piece by piece, routing traffic to new parts until the old one can go. | [Migration and Modernization Patterns](02-system-design/migration-and-modernization-patterns.md) |
| STRIDE | A checklist of six threat types: spoofing, tampering, repudiation, information disclosure, denial of service, privilege escalation. | [Security Architecture and Zero Trust](02-system-design/security-architecture-and-zero-trust.md) |
| STS | Security Token Service (AWS). Issues short-lived credentials. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| Subscription | In Azure, the container that holds resources and their bill. The counterpart of an AWS account. | [Account and Subscription Strategy](10-azure-cloud-enforcement/account-and-subscription-strategy.md) |
| Task | A step inside a work item. | [Capabilities and Work Items](00-delivery-workflow/capabilities-and-work-items.md) |
| Tenant | One customer or team using a shared system. | [Multi-Tenancy and Isolation](02-system-design/multi-tenancy-and-isolation.md) |
| Tenet | A guiding principle the handbook's rules are built on. | [Engineering Tenets](engineering-tenets.md) |
| Terraform | A popular tool for defining cloud resources as code across many clouds. | [Infrastructure as Code](04-aws-cloud-enforcement/infrastructure-as-code.md) |
| TLS | Transport layer security. Encryption that protects data travelling over a network. | [Security Engineering](01-engineering-practices/security-engineering.md) |
| Toil | Repetitive manual operations work that adds no lasting value and should be automated. | [Technical Debt Management](01-engineering-practices/technical-debt-management.md) |
| Token bucket | A rate-limit method: each caller gets tokens that refill at a steady pace, and each request spends one. | [Reference: Rate Limiter](05-reference-architectures/rate-limiter.md) |
| TPM | Technical program manager. A role that keeps the plan, dates, dependencies and risks visible (full name to confirm). | [Roles and Responsibilities](00-delivery-workflow/roles-and-responsibilities.md) |
| Transit Gateway | AWS service that connects many networks through one hub, so they do not need a link to each other. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| TTL | Time to live. How long a cached item or record stays valid before it expires. | [Caching](03-scaling-and-reliability/caching.md) |
| Two-way door | A decision that can be undone cheaply. | [One-Way and Two-Way Doors](06-architecture-governance/one-way-and-two-way-doors.md) |
| UDR | User-defined route (Azure). A custom rule that sends network traffic through a chosen path, such as a firewall. | [Security and Network Baselines (Azure)](10-azure-cloud-enforcement/security-and-network-baselines.md) |
| UMB | A capability under which engineering work can start (name to confirm). | [Capabilities and Work Items](00-delivery-workflow/capabilities-and-work-items.md) |
| Validation | Proving last quarter's build is safe and ready to launch. | [Validation and Launch Readiness](00-delivery-workflow/validation-and-launch-readiness.md) |
| VM | Virtual machine. A software computer running inside a real one. | [Compute Models, Containers and Serverless](02-system-design/compute-models-containers-and-serverless.md) |
| VPC | Virtual private cloud (AWS). Your own private network inside AWS. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| VPN | Virtual private network. An encrypted tunnel over the internet. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| WAF | Web application firewall. Blocks malicious web traffic such as injection attacks. | [Networking and Edge Design](02-system-design/networking-and-edge-design.md) |
| WAR | Well-Architected review. A structured review of a workload against cloud best-practice pillars. | [Well-Architected Reviews](04-aws-cloud-enforcement/well-architected-reviews.md) |
| WBR | Weekly business review. A short weekly meeting that reviews a fixed set of metrics. | [Weekly Business Review](08-operating-rhythm-and-metrics/weekly-business-review.md) |
| WCU | Write capacity unit (DynamoDB). A measure of how much writing a table is provisioned for. | [Data Storage and Modeling](02-system-design/data-storage-and-modeling.md) |
| Well-Architected | Cloud provider's framework of best-practice pillars, such as security, reliability and cost. | [Well-Architected Reviews](04-aws-cloud-enforcement/well-architected-reviews.md) |
| Work item | A piece of work with a visible result, inside a capability. | [Capabilities and Work Items](00-delivery-workflow/capabilities-and-work-items.md) |
| Write-through cache | A cache that saves every write to the database and the cache together, so reads see fresh data at the cost of slower writes. | [Caching](03-scaling-and-reliability/caching.md) |
| Zero Trust | Never trust a request just because it comes from inside the network; verify every time. | [Security Architecture and Zero Trust](02-system-design/security-architecture-and-zero-trust.md) |
