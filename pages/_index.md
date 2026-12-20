---
title: Engineering Standards
labels: home
status: draft
owner: TBD
---
This handbook is how engineering at Cubic designs, builds, operates and governs software. It holds our engineering practices, system design guidance, scaling and reliability patterns, AWS cloud enforcement rules, reference architectures, the architecture governance and bar-raising process, AI engineering standards, and the operating rhythm and team metrics we run the organization on.

It is written to be used, not just read. Every standard states what we do, why, and how it is checked. Where a rule can be enforced by a machine (a pipeline gate, an AWS Service Control Policy, an Azure Policy, a Config rule) it is, and the page says which one.

> **Tenet:** Good intentions do not scale. Mechanisms do. If a standard has no way to be checked, it is a suggestion, and we treat it as one.

## In 60 seconds

- **Why it matters:** Teams that guess at standards build the same thing three ways. Rework, outages and slow reviews follow. This site gives one clear answer for each topic.
- **What you do:**
    1. Find yourself: new engineer, designer, team lead, or someone planning work.
    2. Read the Engineering Tenets, the few principles behind every rule.
    3. Follow the reading path that matches your job, listed below.
    4. Open the section for your task, such as Delivery Workflow or Templates.
- **Start with:** [Engineering Tenets](engineering-tenets.md) to learn the thinking behind every rule.

## How the handbook is organized

| Section | What you will find | Start here if you are |
|---|---|---|
| [Delivery Workflow](00-delivery-workflow/_index.md) | How work flows from quarterly PI planning to a safe launch: EWRs, EWPs, design and ROM estimates, capabilities and work items, validation | Planning, scoping or delivering any work |
| [Engineering Practices](01-engineering-practices/_index.md) | Code review, testing, CI/CD, security, observability and SLOs, on-call, documentation, readiness reviews, tech debt | Writing or shipping any service |
| [System Design Fundamentals](02-system-design/_index.md) | Requirements and estimation, architecture styles, compute models, multi-tenancy, networking and edge, zero trust, data platforms, multi-cloud, migration, service boundaries, APIs, data, consistency, events | Designing something new |
| [Scaling and Reliability](03-scaling-and-reliability/_index.md) | Load balancing, scaling, caching, messaging, resilience, availability and DR, capacity, load testing | Preparing a service for growth or failure |
| [AWS Cloud Enforcement](04-aws-cloud-enforcement/_index.md) | Accounts, guardrails, IaC, baselines, tagging, cost, Well-Architected reviews, exceptions | Building on AWS or owning an account |
| [Azure to AWS Migration](11-azure-to-aws-migration/_index.md) | Waves, service mapping, data and identity, cutover, decommission, cost, governance, the AWS learning path | Moving a workload from Azure to AWS, or learning AWS |
| [Azure Cloud Enforcement (current state)](10-azure-cloud-enforcement/_index.md) | Subscriptions and landing zone, Azure Policy, Defender for Cloud, IaC, baselines, tagging, cost, service selection, Well-Architected reviews, exceptions | Building on Azure or owning a subscription |
| [Reference Architectures](05-reference-architectures/_index.md) | Worked designs used as the quality benchmark for design reviews | Preparing a design review |
| [Architecture Governance and Bar Raising](06-architecture-governance/_index.md) | Door types, design review, Bar Raisers, ADRs, tech radar, migrations, exceptions | Making or reviewing a significant decision |
| [AI Engineering](07-ai-engineering/_index.md) | AI-SDLC, Kiro spec-driven development, steering and hooks, Kiro and Copilot together, adoption policy, agent guardrails, pilots | Using or building with AI |
| [Operating Rhythm and Team Metrics](08-operating-rhythm-and-metrics/_index.md) | Weekly and bi-weekly reporting, the architecture committee, team scorecard, metric definitions, DORA, SPACE, DevEx, GQM, metric anti-patterns | Leading a team |
| [Templates](09-templates/_index.md) | Design doc, ADR, RFC, COE, ORR, migration and AI pilot templates | Writing one of those documents |

Read [Engineering Tenets](engineering-tenets.md) first. It explains the thinking behind every rule. Stuck on a short name or term? Look it up in the [Glossary](glossary.md). To change or add a standard, see [How to Propose a Change](how-to-propose-a-change.md).

## Reading paths

- **Leader with five minutes:** [Leaders in 5 Minutes](leaders-in-5-minutes.md).
- **Planning a quarter:** Delivery Workflow, then Quarterly Cadence and PI Planning, EWR Intake and Triage, EWP, Design Documents and ROM Estimates.
- **Moving to AWS:** Azure to AWS Migration, then Landing Zone and Guardrails First, Service Mapping, the AWS Learning Path.
- **New engineer, week one:** Engineering Tenets, then Code Quality and Review, CI/CD and Deployment Safety, Observability and SLOs, On-Call and Incident Response.
- **Designing a new service:** Requirements and Capacity Estimation, Architecture Styles, Service Boundaries and Domain Design, then Design Review Process and the Design Document template.
- **Preparing to launch:** Production Readiness Review, Resilience Patterns, Load Balancing, Performance and Load Testing, Well-Architected Reviews.
- **Engineering manager:** Weekly Business Review, Team Scorecard, Metric Definitions, Standards Adoption Tracking, Team Health and Engagement.

## How standards are labelled

| Level | Meaning |
|---|---|
| Must | Required. Checked by automation where possible. Deviations need an approved, time-boxed exception. |
| Should | Expected. A team that deviates records why in an ADR. |
| May | Recommended practice. |

Each standard is one row in a table, with a level (Must, Should or May) and a statement, so it can be referenced in reviews, exceptions and the adoption dashboard by its page title and statement.

## Ownership

Handbook owner: TBD. Executive sponsor: TBD. This handbook is maintained as code in a repository; Confluence is the published view. See [How to Propose a Change](how-to-propose-a-change.md).
