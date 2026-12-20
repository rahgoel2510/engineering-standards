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
