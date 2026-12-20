---
title: AI Code Security and Data Rules
labels: ai, security, data, kiro
status: draft
owner: TBD
---

AI tools read what we give them. They also write code we will run. Both sides need rules. This page says what code, secrets, customer data and company IP may go to AI tools, how we review generated code, and what we do when an AI mistake reaches production. It adds Kiro and Copilot detail to the general rules in [AI Adoption Policy](ai-adoption-policy.md).

> **Tenet:** Treat every prompt as a message leaving the building, and every output as code from a stranger.

## In 60 seconds

- **Why it matters:** A pasted log with customer emails and a session token cannot be taken back. The team must rotate the token and report an event.
- **What you do:**
    1. Never give AI tools secrets, keys or customer personal data.
    2. Share source code only with tools approved for that data class.
    3. Use synthetic or masked data for debugging.
    4. Run the full pipeline on generated code; risky areas get a second reviewer.
    5. Report AI incidents and near misses within one working day.
- **Try it:** Run your secret scanner over one repo's `.kiro/` folder and its steering files (verify against current Kiro docs).
- **Start with:** [AI Adoption Policy](ai-adoption-policy.md), for the working agreements behind these rules.

## Why this matters

An engineer debugging a failed ticket-sale job pastes 200 log lines into a chat. The logs hold customer email addresses and a session token. The tool is approved, but the data class is not. The paste cannot be undone. Now there is a reportable event and a token to rotate.

Separately, an assistant suggests a quick fix: disable certificate checks "for testing". It passes tests. It ships. A reviewer who read only the summary approves it. Two failures, one cause: no clear rule and no habit.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | No secrets, keys, tokens, passwords or connection strings are given to an AI tool, written into specs, steering or hooks, or placed in prompts | Secret scanning on repos and `.kiro/`; training record; PI template check |
| Must | Customer personal data and regulated data are not given to AI tools; use synthetic or masked data for debugging and tests | Data classification policy; log masking checks; review |
| Must | Source code and design material are shared only with approved tools, at or below the data class the tool is approved for | Approved tool list ([AI Adoption Policy](ai-adoption-policy.md)); tool configuration review |
| Must | Third-party and customer-owned code or documents are not given to AI tools unless the contract allows it; licence checks apply to generated code | Contract review; SCA and similarity scan ([AI Adoption Policy](ai-adoption-policy.md)) |
| Must | Generated code passes the full pipeline: static analysis, secret scan, dependency scan and tests; high-risk areas get a second reviewer | CI results; CODEOWNERS; [AI Adoption Policy](ai-adoption-policy.md) |
| Must | Model choice, hosting and region for each approved tool are recorded and approved by security (decisions TBD) | Tool register; security review record |
| Must | An AI-caused incident or near miss is reported within one working day, handled like any incident, and ends with a COE and a rule or steering update | Incident ticket label "AI"; COE record |

## What may go to AI tools

Use your company data classification scheme. The class names below are placeholders until the data owner confirms them (TBD).

| Material | Approved tool | Unapproved tool | Notes |
|----------|---------------|-----------------|-------|
| Public documentation | Yes | Yes, if no company context is added | Low risk |
| Internal source code | Yes, if the tool is approved for it | No | Check the approved tool list |
| Design documents, ROM estimates | Yes, if approved for internal data | No | May hold commercial details |
| Secrets and credentials | No | No | Never. Rotate if leaked |
| Customer personal data | No | No | Use synthetic or masked data |
| Regulated or contract-restricted data | No | No | Needs explicit legal and security approval (TBD) |
| Third-party or customer-owned IP | Only if the contract allows | No | Ask before using |
| Logs and traces | After masking | No | Remove tokens and personal data first |

When unsure, do not paste. Ask the security contact (TBD).

### Making safe examples

Instead of real data, give the AI the shape of the data.

- Replace names and emails with fake ones.
- Replace IDs with test IDs.
- Cut logs to the error lines. Remove headers and tokens.
- Keep a small synthetic dataset in the repo for this purpose.

## Secrets and AI

Secrets leak in quiet ways.

- A `.env` file open in the editor can be read as context. Keep secrets out of workspaces; use a secrets manager.
- A spec, steering file or hook with an example key becomes permanent in git history.
- An MCP server with a broad token can read more than you intended. See [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md).
- If a secret reaches a tool, treat it as leaked: rotate it, then report it.

## Reviewing generated code

Generated code can look tidy and still be wrong. Review it with more care, not less.

| Risk area | What to check |
|-----------|---------------|
| Authentication and authorization | Is every path checked? Any bypass "for testing"? |
| Input handling | Validated, escaped, size-limited? |
| Secrets | Any hard-coded values or logged tokens? |
| Dependencies | New packages real, maintained, licensed and pinned? AI may suggest packages that do not exist |
| Crypto | Approved library and modes only |
| Error handling | Failures safe? No swallowed errors? |
| Infrastructure code | Policies narrow? No wildcard permissions? |
| Tests | Do they prove the requirement, or only match the code? |

Review habits:

1. Read the spec first, then the diff. Does the code do only what the spec says?
2. Look for extra files, extra permissions and extra dependencies the task did not need.
3. Run the code and the tests yourself.
4. Keep pull requests small. A large generated diff hides problems.
5. Do not let AI suppress scanner findings. Suppressions need an owner and an expiry ([AI Adoption Policy](ai-adoption-policy.md)).

For AI-built infrastructure and the AWS migration, also follow the [AWS Cloud Enforcement](../04-aws-cloud-enforcement/_index.md) guardrails and [Security Engineering](../01-engineering-practices/security-engineering.md).

## Model and region handling

These decisions belong to security and procurement. Until they are made, write TBD and do not guess.

| Question | Answer |
|----------|--------|
| Which models may each tool use? | TBD |
| Where are prompts processed and stored (region)? | TBD |
| Is our data used for training by the vendor? | TBD, record from the agreement ([AI Adoption Policy](ai-adoption-policy.md)) |
| Data retention period at the vendor | TBD |
| Allowed regions for regulated workloads | TBD |
| Who approves a model change? | TBD |

If a tool changes its model or terms, treat that as a change to the tool register and review it.

## Incident handling for AI mistakes

AI mistakes happen. What matters is how fast we see them and what we change.

1. Stop the harm. Roll back, rotate secrets, switch off the agent or hook.
2. Report it the same working day. Use the normal incident process and label it "AI".
3. Classify: data exposure, bad code in production, bad advice acted on, or tool misuse.
4. If data left the company, tell the security contact right away. Legal duties may apply (TBD).
5. Run a blameless COE. Ask which gate failed and why it did not catch the error.
6. Change something durable: a steering rule, a scanner rule, a template field, a training note.
7. Share the lesson in the quarterly AI review.

See [On-Call and Incident Response](../01-engineering-practices/on-call-and-incident-response.md). The aim is learning, not blame. People who hide AI mistakes cost us more than the mistakes do.

## Worked example

EXAMPLE: A hook suggests a test update, and Kiro adds a helper that logs the full request body.

1. The reviewer sees the new log line in the diff and recalls the data rule.
2. The request body holds rider contact details. The reviewer blocks the merge.
3. The author replaces the log with request ID and status code only.
4. The team adds a steering rule: "Never log request bodies." The CI log scan gets a pattern for it.
5. No incident occurred, so it is logged as a near miss with the label "AI". It appears in the quarterly review.

## Try it

1. Find one place your team might paste real data into an AI tool (logs, tickets, test data). Write a safe alternative.
2. Run the secret scanner on a repo's `.kiro/` folder and your steering files.
3. Pick a recent generated change. Check it against the risk table above and note one finding.

## Anti-patterns

> **Anti-pattern:** "It is an approved tool, so any data is fine." Approval is per data class, not blanket.

- Pasting raw production logs to debug faster.
- Accepting a suggested dependency without checking that it exists and is maintained.
- Leaving a personal AI account signed in on a work machine.
- Hiding an AI mistake to avoid questions.
- Letting the same assistant write the code, the tests and the scanner suppression.

## Review questions

- Which data class is in this prompt, and is the tool approved for it?
- Could any secret be in the workspace, spec, steering or hooks?
- Which risky area does this diff touch, and who was the second reviewer?
- Where are prompts processed, and who confirmed it?
- What durable change did we make after the last AI incident?

## Related pages

- [AI Adoption Policy](ai-adoption-policy.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [Kiro Steering, Hooks and MCP](kiro-steering-hooks-and-mcp.md)
- [Kiro and Copilot Operating Model](kiro-and-copilot-operating-model.md)
- [Security Engineering](../01-engineering-practices/security-engineering.md)
- [Code Quality and Review](../01-engineering-practices/code-quality-and-review.md)
