---
title: AI Agent Operating Model
labels: ai, agents, sdlc, operating-model
status: draft
owner: TBD
---

This page explains how to set up an agentic AI workflow for engineering work: who the agents are, how much freedom each gets, what limits surround them, how work is handed from one session to the next, and how a human stays accountable. The limits themselves are in [Agent and Tool Guardrails](agent-and-tool-guardrails.md). This page adds the operating model on top. It draws on Anthropic's published engineering articles, listed under Sources. These are examples of another vendor's guidance, optional reading: the tools we use today are Kiro and GitHub Copilot,. The article URLs were checked once (two of them resolved); re-check before relying on them. Their advice was written for their own tools and may change, so treat it as input to our decisions, not as our rules.

> **Tenet:** Start with the simplest setup that works, give each agent the least freedom it needs, write down every handoff, and keep a named human accountable for what ships.

## In 60 seconds

- **Why it matters:** A long solo agent run loses track and calls half-tested work finished. Parallel agents sharing one broad token can change the same files.
- **What you do:**
    1. Name one human owner; the agent never approves its own work.
    2. Declare an autonomy level (A1 suggest, A2 act with approval, A3 act in a sandbox).
    3. Hand work over in repo files, not chat history.
    4. Use a separate reviewer session working to written criteria.
    5. Start with one agent; add more only for a measured need.
- **Try it:** Write `intent.md`, `requirements.md`, `design.md` and `tasks.md` (and `progress.md`, if you use one) for one small task. Start a fresh Kiro session from those files alone (verify against current Kiro docs).
- **Start with:** [Agent and Tool Guardrails](agent-and-tool-guardrails.md), for the limits every agent runs inside.

## Why this matters

A team lets one agent run for hours on a large feature. It writes a lot of code, loses track of what it already did, marks the feature finished although half the tests were never run, and the next session starts from nothing. Another team runs five agents in parallel with the same broad token and finds out afterwards that two of them changed the same files. Both teams skipped the same basics: a plan on disk, small steps, an independent check and limits on what the agents could touch. The articles below describe these failure modes and the setups that reduce them.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Each agentic workflow names a human owner who is accountable for its output; the agent is never the approver of its own work | Workflow record; PR approver list |
| Must | Each agent has a declared autonomy level (A1 suggest, A2 act with approval, A3 act within sandbox) and runs no higher than that level | Agent register; approval path (P0 to P3) config per [Agent and Tool Guardrails](agent-and-tool-guardrails.md) |
| Must | Agents that act run inside the guardrails in [Agent and Tool Guardrails](agent-and-tool-guardrails.md): sandbox, least-privilege token, spend limits, audit log and kill switch | Guardrail checklist; IaC config; game day record |
| Must | Work that spans sessions is handed over in files in the repo (intent.md, tasks.md, progress notes), not in chat history | Repo contains the files; reviewed in PR |
| Must | The agent that builds does not judge its own work: a separate reviewer or evaluator, working to written criteria, checks it, and a human still approves | PR record; reviewer config and criteria file |
| Should | Start with one agent and a fixed workflow; add more agents only when a measured need exists | Design note stating why |
| Should | Agents and reviewers have an evaluation set of real cases, re-run when prompts, models or tools change | Eval results kept; change log |

## How it works

### The three roles

| Role | Job | Must not |
|------|-----|----------|
| Planner | Turns the intent into requirements and a task list with checkable criteria | Write production code |
| Builder | Does one task at a time, runs tests, commits, updates the progress note | Mark its own work as accepted |
| Reviewer or evaluator | Checks the work against written criteria in a fresh session that has not seen how it was built | Approve or merge; it advises |

Anthropic's articles describe the same split: a planning step that expands a short prompt into a spec, a generator that builds, and a separate evaluator that is easier to tune to be strict than asking the builder to judge itself. A reviewer with no findings is not proof that the work is correct.

```diagram
title: One loop, three roles, one human
caption: Plan | Build | Check | Decide
stages: Intent ~ intent.md written by a human | Planner ~ requirements and tasks.md | Builder ~ one task, tests, progress note | Reviewer ~ fresh session, written criteria | Human ~ approves, merges, owns
band: Handoff is in files. Guardrails apply to every step.
cols: Sandbox and least-privilege token | Spend limit and audit log | Kill switch
```

### Autonomy levels

This page owns the autonomy scale, A1 to A3: how much an agent may do on its own. It is separate from the approval paths P0 to P3 (what a single tool call needs; owned by [Agent and Tool Guardrails](agent-and-tool-guardrails.md)) and from maturity stages M1 to M3 (how far a team has adopted AI; owned by [AI-SDLC](ai-sdlc.md)).

The cards below compare the three autonomy levels by what the agent does, when to use it and what the human still does; the strengths line lists when to use a level and the limits line lists the human role.

```compare
title: Choose the autonomy level
caption: Each level fits a different kind of work; moving up needs a recorded decision with evidence from the level below.
option: A1. Suggest | Proposes text or a diff and changes nothing. | Use when: new team; new task type; high stakes | Human role: applies the change
option: A2. Act with approval | Makes changes, but each risky step waits for a person. | Use when: most day-to-day work | Human role: approves the exact parameters
option: A3. Act within sandbox | Runs on its own inside an isolated environment with caps. | Use when: reversible work with strong tests | Human role: reviews the result before it leaves the sandbox
```

Moving up a level is a decision recorded with evidence from the lower level. Production writes, money and access changes stay at approval paths P2 and P3 per [Agent and Tool Guardrails](agent-and-tool-guardrails.md). Anthropic's account of building a compiler with parallel agents ran agents in a container and leaned on a strong test suite to keep them on track. That is A3 with tests as the safety net, and it only works where tests are trustworthy.

### Guardrails, in short

Each item below is set out in [Agent and Tool Guardrails](agent-and-tool-guardrails.md); this list is the minimum for every agentic setup.

- Sandbox or container with no default network egress and no production credentials.
- Least-privilege token for each agent, short-lived, not a developer's own.
- Spend, time and action limits enforced outside the model.
- Audit log of every tool call.
- Kill switch that stops new actions, tested on a schedule.

### Handoff files

An agent that works across sessions starts each one with no memory. Files carry the state.

| File | Written by | Holds |
|------|-----------|-------|
| `intent.md` | Human | The goal, who it is for, constraints and what done means |
| `requirements.md` | Planner, human reviewed | Numbered, testable requirements |
| `design.md` | Planner, human reviewed | Approach, interfaces, failure cases |
| `tasks.md` | Planner | Small tasks, each with acceptance checks and a status |
| `progress.md` (optional) | Builder | What was done, what is next, known problems, commands to run the tests. Not part of the starter layout yet; decision TBD. |
| Git history | Builder | One small commit per task with a clear message |

Working rules from the harness articles: one task per session where possible; leave the repo clean and passing at the end of each session; commit often so a bad step can be undone; record status in the file, not in chat; the next session reads the files and runs the tests before it starts. A common failure is an agent trying to do everything at once, or declaring the job finished early. Marking a task done only when its listed check passes helps with both. The first four files are the same as the layout in [AI-SDLC Boilerplate Starter Repo](ai-sdlc-boilerplate-starter-repo.md); where they live in Kiro is set in [Kiro Spec-Driven Development](kiro-spec-driven-development.md).

### Context

Give an agent the smallest set of information that lets it do the task. Put standing rules in short steering or memory files, load detail only when needed, and let the agent search the repo rather than pasting everything in. Long sessions fill the context window and quality drops; starting a fresh session from the handoff files is often better than pushing on. See [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md).

### One agent or several

| Situation | Choice |
|-----------|--------|
| Small, clear task | One agent, one session |
| Task fits a fixed sequence (draft, then check) | A fixed workflow of steps, not free agents |
| Independent tasks on separate parts of the code | Several builders in parallel, each in its own branch and sandbox |
| Need an independent check | Separate reviewer session |
| Open-ended task where the steps cannot be predicted | An agent that decides its own steps, with limits |

More agents mean more cost, more coordination and more review volume. Anthropic's article on effective agents advises finding the simplest solution first and adding complexity only when it clearly helps. Plan for review capacity too: if agents produce more changes than people can review, review is the bottleneck, not coding.

### How a human stays accountable

- A named owner for each workflow and a named approver for each PR.
- The approver reads the diff and the evidence, not just the agent's summary.
- The PR says what the agent did, with links to the intent, tasks and test results.
- AI review comments are advice. They do not replace the human approval required by [AI Adoption Policy](ai-adoption-policy.md).
- If the approver cannot explain the change, it does not merge.

### Evaluating agents and reviewers

Treat an agent like software. Build a small set of real cases with known good outcomes: tasks the builder should complete, pull requests the reviewer should flag, and traps it should not fall for. Re-run the set when the prompt, model, tools or criteria change. Track pass rate, false alarms, missed defects and cost per task. Keep results with the change. For reviewers, include changes with known defects and changes with none, so you see both misses and noise. See [LLM Application Engineering and Evals](llm-application-engineering.md). Thresholds are TBD per workflow.

### Setting it up, step by step

1. Pick one low-risk workflow, such as PR review comments on one repo, at A1 or A2.
2. Write the intent, the criteria and the guardrails first.
3. Run it with a human approving everything. Log what the agent got wrong.
4. Build the evaluation set from those cases.
5. Raise autonomy for one task type only after the evidence supports it.
6. Take the proposal through [AI Pilots and Innovation Process](ai-pilots-and-innovation.md) and ARC.

## Anti-patterns

> **Anti-pattern:** Letting the agent that wrote the code also decide it is correct. It tends to praise its own work.

- Chat history as the only memory between sessions.
- Many agents where one workflow would do.
- Giving an agent a human's broad credentials to avoid setup.
- Raising autonomy because the demo went well.
- An AI reviewer wired in as the only approver.
- No evaluation set, so nobody knows if a model change made things worse.

## Review questions a Bar Raiser will ask

- Who is accountable for what this agent ships?
- What autonomy level is it at, and what evidence moved it there?
- Show the handoff files from the last session. Could a fresh session continue from them?
- Who checks the builder's work, and against what written criteria?
- Show the evaluation results and what changed since the last run.
- Why more than one agent?

## Sources

Read these for the reasoning behind the model. Check each for changes before relying on a detail.

- [Building effective agents](https://www.anthropic.com/research/building-effective-agents): fixed workflows versus agents; start simple.
- [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents): setup step, one feature per session, clean state, handoff artifacts.
- [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps): planner, builder and evaluator roles; written grading criteria.
- [Building a C compiler with a team of parallel agents](https://www.anthropic.com/research/building-c-compiler): parallel agents in containers, tests as the guide.
- [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents): keep context small and useful.

## Related pages

- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [AI-SDLC](ai-sdlc.md)
- [AI Adoption Policy](ai-adoption-policy.md)
- [Kiro Spec-Driven Development](kiro-spec-driven-development.md)
- [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md)
- [LLM Application Engineering and Evals](llm-application-engineering.md)
- [AI Pilots and Innovation Process](ai-pilots-and-innovation.md)
- [Requirements and Design Assistant (Pilot Spec)](requirements-and-design-assistant.md)
