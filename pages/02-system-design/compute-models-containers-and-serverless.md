---
title: Compute Models, Containers and Serverless
labels: system-design, compute, containers, serverless, kubernetes
status: draft
owner: TBD
---

Compute is where your code actually runs, and the model you pick (virtual machines, containers, Kubernetes, functions) decides your operating burden, your scaling behavior, your cost curve and how hard it is to leave. This page compares the four models, gives decision rules for choosing one, and covers cold starts, scaling signals and cost crossover. It comes up at the start of every new service and again whenever a bill, a latency tail or an on-call load looks wrong.

> **Tenet:** Run the least infrastructure that meets the numbers. Every layer you operate yourself (hypervisor, OS, orchestrator) is a layer you patch, scale, secure and get paged for.

## In 60 seconds

- **Why it matters:** An eight-person team ran its own Kubernetes cluster for three small services. A node upgrade caused a four-hour outage, and two engineers became full-time operators.
- **What you do:**
    1. Name the compute model and the workload facts that drove the choice.
    2. Default to a managed compute service; self-run clusters need an approved exception.
    3. Set resource limits, a scaling signal and a maximum instance count.
    4. Measure cold-start p99 for functions on the customer path.
    5. Re-check cost against real utilization at least once a year.
- **Start with:** [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md), to decide how customers share the compute you picked.
- **Where it fits:** Use it when you fill in the "Cloud target" part of the design document for an EWP, the plan that answers an EWR; see [Design Documents and ROM Estimates](../00-delivery-workflow/design-documents-and-rom-estimates.md).

## Why this matters

Scenario: a team of eight adopts a self-managed Kubernetes cluster for three internal services that each peak at 20 requests per second. They spend a quarter on ingress, autoscaling, node upgrades and a service mesh. Two engineers become the de facto cluster operators, and one node-pool upgrade causes a four-hour outage. A neighbouring team runs an event-processing workload on functions, sees a bill of a few hundred dollars a month, and gets paged twice a year. A third team runs a steady 4 000 requests per second API on functions and pays several times what the same load would cost on containers, while chasing cold-start tails on the checkout path. Each team picked a model by fashion, not by workload shape.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Design documents state the compute model (VM, container on managed service, Kubernetes, function), the alternatives considered, and the workload facts that drove the choice (request rate, duration, statefulness, latency target) | Design review gate |
| Must | Workloads run on a managed compute service by default; self-managed orchestrators or hand-built VM fleets need an approved exception with a named operating team | Architecture review; cloud inventory scan |
| Must | Every compute workload declares resource requests and limits (CPU, memory, concurrency or max instances) and a scaling signal; unbounded scaling is not allowed | IaC policy check; load test report |
| Should | Functions on the synchronous customer path have a measured cold-start p99 and a stated mitigation (provisioned capacity, smaller package, or move to containers) | Load test report; design review |
| Should | Compute choices are re-evaluated against measured utilization and cost at least once a year, with the crossover point recorded in the design | Cost dashboard review; ADR log |

## Core concepts

- **Unit of deployment.** The thing you build and ship: an image of a whole machine (VM), an application image (container), or a function package plus configuration.
- **Isolation boundary.** What separates your workload from the next one: a hypervisor (VM), kernel namespaces and cgroups (container), or a lightweight micro-VM or sandbox managed by the provider (most function platforms). Containers share a host kernel, so they are a weaker boundary than VMs.
- **Scaling unit.** The thing added when load rises: a whole VM, a container replica, or a function execution environment.
- **Concurrency model.** Many requests per instance (typical for containers and VMs) versus one request per execution environment at a time (typical for functions, though some platforms allow more). This single difference explains most of the cost and cold-start behavior.
- **Cold start.** The delay when a new instance must be created, the code loaded and the runtime initialized before it can serve its first request.
- **Scale to zero.** Paying nothing when idle, at the price of a cold start on the next request.
- **Managed control plane.** The provider runs the scheduler, API server and upgrades. You still own your workload, your images and your node or capacity configuration unless you choose a fully serverless data plane.

## The four models

| Model | AWS | Azure | You operate | Typical fit |
|-------|-----|-------|-------------|-------------|
| Virtual machines | EC2, Auto Scaling groups | Virtual Machines, VM Scale Sets | OS, patching, runtime, scaling, agents | Lift-and-shift, licensed software, special kernels or GPUs, stateful legacy |
| Containers on a managed platform | ECS on Fargate, App Runner | Container Apps, Container Instances | Image, task or app definition, scaling rules | Steady or moderately spiky services, most web APIs and workers |
| Kubernetes | EKS (with managed node groups or Fargate) | AKS | Manifests, ingress, policies, add-ons, node pools (unless fully serverless nodes) | Many teams on a shared platform, portability needs, rich scheduling, existing Kubernetes skills |
| Functions | Lambda | Azure Functions | Code, configuration, concurrency limits | Event processing, glue, spiky or low-volume APIs, scheduled jobs |

The cards below summarise the four models, with what each is best for and where it hurts.

```compare
title: Choose a compute model
caption: More abstraction means less you run and fewer knobs, so pick the least you need to operate.
option: Virtual machines | You operate the OS, patching, runtime, scaling and agents. | Lift-and-shift, licensed software, special kernels or GPUs, stateful legacy | Highest operating load; use with a dated plan to move when the application can be repackaged
option: Containers on a managed platform | You operate the image, the app definition and scaling rules. | Steady or moderately spiky services, most web APIs and workers | Not for work that needs a custom kernel module or specialized licensed software
option: Kubernetes | You operate manifests, ingress, policies, add-ons and node pools. | Many teams on a shared platform, portability needs, rich scheduling | Not yet for a team with no production Kubernetes experience; run by a platform team
option: Functions | You operate only code, configuration and concurrency limits. | Event processing, glue, spiky or low-volume APIs, scheduled jobs | Work longer than the platform maximum duration; cold starts for latency-critical paths
```

The next section turns this choice into questions to answer in the design document.

```diagram
title: Who operates what, by compute model
caption: More abstraction means less you run, and fewer knobs
stages: Virtual machines ~ you run OS and scaling | Containers on managed service ~ you run image and rules | Kubernetes ~ you run manifests and add-ons | Functions ~ you run code only
band: Provider runs hardware, hypervisor and (for managed options) the control plane
```

## Choosing a model

Start from the workload, not the tool. Answer these in the design document.

| Question | Points toward |
|----------|---------------|
| Request or event rate is spiky or mostly idle, work finishes in seconds? | Functions |
| Steady load above roughly 30 to 40 percent utilization of a small fleet? | Containers on a managed platform |
| Needs long-lived connections, WebSockets, local caches or background threads? | Containers or VMs |
| Needs a GPU, a custom kernel module or specialized licensed software? | VMs (or provider-managed GPU container options; verify current support) |
| Twenty or more teams need a shared deployment platform with policy and portability? | Kubernetes, run by a platform team |
| Team has no one who has operated Kubernetes in production? | Not Kubernetes, yet |
| Work runs longer than the function platform maximum duration? | Containers, or break the work into steps |
| Legacy application that cannot be repackaged this quarter? | VMs, with a dated plan to move |

### Virtual machines

VMs give the most control and the most chores. Use them when the software demands it: licensed products tied to a host, kernel tuning, agents that need privileged access, or a lift-and-shift where repackaging is out of scope. Build golden images in a pipeline, never patch by hand, and run them in an auto-scaling group across at least two availability zones. Treat each VM as disposable (cattle), not as a hand-fed pet.

### Containers on a managed platform

This is the default for most services. You package once, the provider schedules and scales, and there are no nodes to patch when you use a serverless data plane such as Fargate or Container Apps. You keep a many-requests-per-instance model, which is efficient for steady load, plus normal debugging, local reproduction and portability of the image. Limits to know: slower scale-out than a warm instance (tens of seconds to minutes for new tasks, verify against current documentation), and a minimum running footprint if you want zero cold starts.

### Kubernetes

Kubernetes is a platform for building platforms. It earns its keep when many teams share infrastructure, when you need custom scheduling, operators or consistent policy across clusters, and when your organization has a platform team that treats the cluster as a product. It does not earn its keep for a handful of services.

What you take on even with EKS or AKS: version upgrades (clusters fall out of support on a fixed cadence, so budget for several upgrades a year), add-on compatibility, ingress and certificate management, network policy, node pool sizing, pod security, and cost allocation per namespace. Rule of thumb from experience: you need at least two engineers whose job is the platform before putting production workloads on it.

### Functions

Functions are best at glue and events: reacting to a queue message, an object upload, a schedule, or an API call at low or unpredictable volume. You pay per invocation and duration, scale from zero, and own no servers.

Constraints to design around (verify current numbers in provider documentation, they change):

- Maximum duration per invocation (Lambda has a 15 minute ceiling, which is stable but check).
- Memory and ephemeral storage limits, and CPU tied to memory on some platforms.
- Payload size limits for synchronous invocation.
- Concurrency limits per account and region, which are quotas you must request in advance.
- Statelessness: no local state survives between invocations; use external stores.
- Downstream protection: a function that scales to thousands of concurrent executions can overwhelm a database that allows hundreds of connections. Use connection pooling proxies, reserved concurrency, or a queue as a buffer.

## Cold starts

A cold start has several parts: allocating an environment, downloading the package or image, starting the runtime, and running your initialization code. Which part dominates depends on language and size.

| Factor | Effect | Mitigation |
|--------|--------|-----------|
| Runtime | JVM and .NET runtimes usually start slower than Node.js, Python or Go | Native compilation, snapshot features (for example Lambda SnapStart for supported runtimes), or a lighter runtime |
| Package size | Larger packages take longer to load | Tree-shake, drop unused dependencies, use layers carefully |
| Network attachment | VPC-attached functions used to add large delays; current platforms have largely removed this, verify for your provider | Check current documentation and measure |
| Initialization work | Creating clients, loading config, warming caches at start | Initialize outside the handler, lazy-load rarely used paths |
| Traffic shape | Bursts beyond warm capacity trigger many simultaneous cold starts | Provisioned or minimum instances for the baseline |

Practical guidance: measure, do not assume. Typical cold starts range from tens of milliseconds to a few seconds depending on runtime and size; set your own p99 budget and test against it. If the checkout path has a 300 ms p99 budget and your cold start is 900 ms, either pay for provisioned capacity or put that path on containers. Cold starts rarely matter for asynchronous work: a queue consumer that starts a second late is invisible to users.

## Scaling behavior

| Model | Scales on | Speed | Pitfall |
|-------|-----------|-------|---------|
| VMs | CPU, request count, queue depth via metrics | Minutes (boot plus warm-up) | Scaling too late; need headroom for the boot time |
| Containers on managed platform | CPU, memory, requests per target, queue depth | Tens of seconds to minutes | Max task count not set, so a retry storm scales you into a bill |
| Kubernetes | Pod autoscaling on metrics, node autoscaling on pending pods | Pods in seconds, nodes in minutes | Pod scales faster than nodes, causing pending pods |
| Functions | Incoming events or requests, up to concurrency limits | Seconds, subject to burst limits | Hitting account concurrency or overloading a downstream database |

General rules:

- Scale on a signal that leads the problem (queue depth, requests per instance) rather than one that lags it (CPU on a saturated service).
- Set a minimum for resilience (at least two instances in two zones for anything customer facing) and a maximum for cost and downstream protection.
- Test scale-out under load before launch; see [Performance and Load Testing](../03-scaling-and-reliability/performance-and-load-testing.md) and [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md).
- Load balancer and health-check behavior during scale-in is covered in [Load Balancing](../03-scaling-and-reliability/load-balancing.md).

## Cost shape and crossover

Pricing changes often, so do not copy numbers from this page. Compute the crossover yourself with current prices and measured utilization.

| Model | Cost shape | Cheap when | Expensive when |
|-------|-----------|-----------|----------------|
| Functions | Per invocation plus per GB-second | Low or bursty volume, long idle gaps | Sustained high throughput, long or memory-heavy invocations |
| Containers (serverless data plane) | Per vCPU and GB-hour while running | Steady moderate load | Many mostly idle tasks kept warm |
| Containers or Kubernetes on VMs | Per node-hour, shared by many workloads | High bin-packing density, committed discounts | Low density, nodes mostly empty, add-on sprawl |
| VMs | Per instance-hour | Predictable steady load with reservations or savings plans | Idle capacity, oversized instances, manual operation labor |

Cost method for a design review:

1. Estimate requests per second, average duration and memory per request (see [Requirements and Capacity Estimation](requirements-and-estimation.md)).
2. Price the function option: invocations per month times per-invocation price, plus GB-seconds times duration price.
3. Price the container option: instances needed at 50 to 60 percent target utilization across at least two zones.
4. Add the people cost: the on-call and upgrade load of the model. A cheaper bill with a heavier operating burden is often a worse deal for a small team.
5. Record the utilization level at which the answer flips, and review it yearly.

Commitment discounts (Savings Plans, Reserved Instances, Azure Reservations and Savings Plans) apply to steady baselines, not to spiky peaks. See [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md).

## Trade-off table

| Dimension | VMs | Containers (managed) | Kubernetes | Functions |
|-----------|-----|----------------------|-----------|-----------|
| Operating burden | High | Low to medium | High (platform team) | Lowest |
| Scale speed | Slow | Medium | Medium | Fast |
| Scale to zero | No | Sometimes | Rarely | Yes |
| Cold-start risk | None once warm | Low | Low | Real on critical path |
| Cost at steady high load | Good | Good | Good at density | Poor |
| Cost at low or spiky load | Poor | Medium | Poor unless shared | Best |
| Portability | Image-level | High | High (API-level) | Low |
| Max run duration | Unlimited | Unlimited | Unlimited | Bounded |
| Debug and local parity | Good | Good | Good | Harder |

## Numbers to know

| Item | Value |
|------|-------|
| Minimum instances for a customer-facing service | 2, in 2 availability zones |
| Target steady utilization before scale-out | 50 to 70 percent for latency-sensitive services |
| Function maximum duration (Lambda) | 15 minutes; verify current provider limits |
| Cold start range | Tens of milliseconds to a few seconds depending on runtime and package; measure |
| Platform team size for self-run Kubernetes | At least 2 engineers dedicated, plus on-call |
| Kubernetes version support | Fixed cadence of upgrades; verify your provider support calendar |
| Function-to-database connections | One database connection per concurrent execution unless pooled |

## Worked example

A document-conversion product receives uploads (spiky: 0 to 200 per minute), converts them (CPU heavy, 20 to 90 seconds each), and serves a customer API at a steady 150 requests per second.

1. **API.** Steady, many requests per instance, p99 budget 200 ms. Choose containers on a managed platform (ECS on Fargate or Azure Container Apps), 4 tasks minimum across 2 zones, scale on requests per target with a maximum of 20.
2. **Conversion workers.** Long, CPU heavy, bursty. A function would hit duration and memory limits for the largest files. Choose a queue plus container workers scaled on queue depth, with a maximum cap to protect the downstream storage service.
3. **Upload notifications and metadata extraction.** Short, event-triggered, idle most of the time. Choose functions triggered by object-storage events, with reserved concurrency of 50 to protect the metadata database.
4. **Rejected: Kubernetes.** One team, three workloads, no platform team. Revisit when more than a few teams need the same platform.
5. **Recorded trigger.** If sustained function spend exceeds the cost of the equivalent container footprint for a full quarter, move that component to containers; reviewed each year.

```diagram
title: Document conversion, compute chosen per workload
caption: Each component gets the cheapest model that meets its shape
stages: Upload event ~ function, reserved concurrency | Queue ~ buffers bursts | Conversion workers ~ containers, scale on depth | Result store ~ object storage
band: Customer API on containers, 4 to 20 tasks, 2 zones
```

## Anti-patterns

> **Anti-pattern:** Kubernetes for three services. The platform cost dwarfs the workload cost, and the team becomes the platform team by accident.

- **Functions as a monolith.** One huge function with a router inside, minutes of cold start and no isolation. Split by responsibility or use containers.
- **Unbounded autoscaling.** No maximum, so a retry storm or a bug scales cost and downstream load without limit.
- **Hand-patched VMs.** Pets with unique configuration that nobody can rebuild.
- **Ignoring downstream limits.** Scaling compute to thousands while the database allows hundreds of connections.
- **One size for everything.** Forcing all workloads onto one model for consistency, including ones it fits badly.
- **Premature portability.** Writing least-common-denominator code to avoid provider features that you will, in practice, never leave. See [Multi-Cloud Portability and Vendor Risk](multi-cloud-portability-and-vendor-risk.md).
- **Provisioned for peak, never reviewed.** Capacity sized once at launch and never compared with real utilization.

## Review questions a Bar Raiser will ask

- Which workload facts (rate, duration, state, latency) led to this compute model, and what would make you change it?
- What is the cold-start p99 on the critical path, and where is that measurement?
- What are the minimum and maximum scale settings, and what protects the downstream dependencies at the maximum?
- Who patches the OS, the runtime and the base image, and how fast can they roll a critical fix?
- If this runs on Kubernetes, who is the platform team, who is on call for the cluster, and how are upgrades scheduled?
- At what utilization does the other model become cheaper, and when will you check?
- How does a deployment or scale-in avoid dropping in-flight requests?
- What happens when the account or region concurrency quota is reached?

## Related pages

- [Architecture Styles](architecture-styles.md)
- [Multi-Tenancy and Isolation](multi-tenancy-and-isolation.md)
- [Migration and Modernization Patterns](migration-and-modernization-patterns.md)
- [Scaling Patterns](../03-scaling-and-reliability/scaling-patterns.md)
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
- [AWS Service Selection Guide](../04-aws-cloud-enforcement/aws-service-selection-guide.md)
