---
title: AI Engineering
labels: ai, index
status: draft
owner: TBD
---

AI changes how we build software and what we build. This section covers both: how engineers use AI assistants and agents to deliver the software lifecycle (AI-SDLC), and how we engineer products that call large language models. The common thread is that AI output is a draft produced by a probabilistic system, and the engineer who accepts it owns it.

> **Tenet:** AI raises the speed of producing code and text; it does not lower the bar for evidence. Every AI-assisted change passes the same gates as any other change, with a named human accountable.

## How the section fits together

| Page | Question it answers | Read it when |
|------|--------------------|--------------|
| [AI-SDLC](ai-sdlc.md) | Where do humans stay in the loop across plan to learn, and what evidence do we keep? | You are adopting assistants in a team workflow |
| [AI Adoption Policy](ai-adoption-policy.md) | What are the working agreements for AI-assisted code, data and repo instruction files? | You write, review or approve AI-assisted changes |
| [LLM Application Engineering and Evals](llm-application-engineering.md) | How do we build, test, ship and operate features that call an LLM? | You build a feature with a model in the request path |
| [Agent and Tool Guardrails](agent-and-tool-guardrails.md) | How do we limit what an agent can do, and stop it? | You give a model tools, credentials or autonomy |
| [AI Pilots and Innovation Process](ai-pilots-and-innovation.md) | How do we try something new safely and decide whether to adopt it? | You want to test a new AI tool or approach |
| [AI-First Across the Delivery Workflow](ai-first-across-the-delivery-workflow.md) | Where does AI help from EWR intake to launch, and who decides? | You plan, design, build or validate EWP work |
| [Kiro Spec-Driven Development](kiro-spec-driven-development.md) | How do specs link EWR criteria, design and work items? | You build a feature or fix a bug with Kiro |
| [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md) | How do we turn standards into files Kiro follows? | You set up a repo or review steering changes |
| [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md) | Which tool for which job, with one set of rules? | You choose tools or manage licences |
| [AI-First Adoption Roadmap](ai-first-adoption-roadmap.md) | How do we roll out AI-first in phases and measure it? | You lead a team, a wave or the programme |
| [AI Code Security and Data Rules](ai-code-security-and-data-rules.md) | What may go to AI tools, and how is generated code checked? | You use AI tools with company code or data |

## Reading order for AI-first with Kiro

1. [AI-First Across the Delivery Workflow](ai-first-across-the-delivery-workflow.md) for the big picture.
2. [Kiro Spec-Driven Development](kiro-spec-driven-development.md) for the core habit.
3. [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md) for putting standards in the tool.
4. [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md) for tools and licences.
5. [AI Code Security and Data Rules](ai-code-security-and-data-rules.md) for what is safe to share.
6. [AI-First Adoption Roadmap](ai-first-adoption-roadmap.md) for rollout and measures.

## Decision map

```text
Using an assistant to write code or docs?      -> AI Adoption Policy, then AI-SDLC
Shipping a feature that calls a model?         -> LLM Application Engineering and Evals
Model can call tools, write data, spend money? -> Agent and Tool Guardrails (plus the above)
New tool, new vendor, new pattern?             -> AI Pilots and Innovation Process
```

## Related sections

- [Security Engineering](../01-engineering-practices/security-engineering.md) for secrets, threat modeling and supply chain.
- [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md) for review depth that AI-assisted changes build on.
- [Architecture Committee](../08-operating-rhythm-and-metrics/architecture-committee.md) for the AI corner and the path from pilot to standard.
- [Team Scorecard](../08-operating-rhythm-and-metrics/team-scorecard.md) for the AI adoption metrics.
- [Template: AI Pilot Proposal](../09-templates/ai-pilot-template.md) for the pilot proposal format.
