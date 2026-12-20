---
title: LLM Application Engineering and Evals
labels: ai, llm, evals, rag
status: draft
owner: TBD
---

A feature that calls a large language model is a distributed system with a non-deterministic dependency. It needs the same engineering as any production service (budgets, fallbacks, observability, safe rollout) plus disciplines that are new: prompts as versioned artifacts, evaluations as tests, and quality drift as an operational signal. This page sets the standard for building, testing, shipping and operating LLM features. Principles apply to any provider; examples use Amazon Bedrock and AWS services.

> **Tenet:** If you cannot measure whether a prompt or model change made the feature better, you cannot ship the change. Evals are tests, and they gate the pipeline.

## In 60 seconds

- **Why it matters:** A prompt tuned by eye on five examples shipped, and summaries began to invent action items. Nobody could say what had changed.
- **What you do:**
    1. Store prompts and model settings in source control, with versions.
    2. Pin the model version; never use a floating alias.
    3. Build a golden test set and run evals in continuous integration (CI).
    4. Block merge when a tracked metric drops beyond its tolerance.
    5. Set latency, cost and token budgets, and define a fallback.
- **Try it:** Write ten golden-set cases for one feature: easy, hard, adversarial and out-of-scope. Ask Kiro for a first draft, then fix them by hand.
- **Start with:** [Agent and Tool Guardrails](agent-and-tool-guardrails.md), if your model can call tools or write data.

## Why this matters

A team improves a summarization prompt by hand, eyeballs five examples, and ships. Two weeks later support reports that summaries invent action items. Nobody can say which change caused it, what quality was before, or whether the model provider silently updated the model behind an alias. There is no golden set, no version in the logs, and no rollback target. The remedy is not more care; it is mechanism: versioned prompts, pinned models, a regression suite, and telemetry that carries the version on every call.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Prompts, system messages, tool schemas and retrieval configs are stored in source control, versioned, and referenced by version in every request log | Repo layout; log schema check |
| Must | Production uses a pinned model version, never a floating alias | IaC and config lint; review gate |
| Must | Every LLM feature has an eval suite with a golden set and a pass threshold, run in CI on every change to prompt, model, retrieval or code | CI job; required status check |
| Must | A regression gate blocks merge if any tracked metric drops beyond its tolerance versus the baseline | CI gate configuration |
| Must | Each feature defines latency, cost per request and token budgets, with alarms | CloudWatch alarms; ORR checklist |
| Must | PII is minimized, masked before the model where possible, and never logged raw; retention is defined | Data flow review; log sampling audit |
| Must | Model failure has a defined fallback (cached answer, smaller model, non-AI path, or clear error) | Failure-injection test; ORR |
| Should | Online quality is sampled and scored continuously, with user feedback captured | Dashboard; weekly review |
| Must | Model or prompt migrations follow a staged rollout with shadow or canary comparison | Release plan; deployment record |
| Must | User-controlled text and retrieved content are treated as untrusted input to the model | Threat model; red-team tests in eval suite |

## How it works

### Prompts as versioned artifacts

Keep prompts out of application strings. Use a directory per feature:

```text
features/summarize/
  prompt.v7.md          # system and user template with typed variables
  tools.v3.json         # tool schemas, if any
  retrieval.v2.yaml     # chunking, top_k, filters, reranker
  model.yaml            # provider, model id (pinned), temperature, max_tokens
  evals/golden.jsonl    # inputs, expected properties, labels
  evals/judge.v2.md     # judge rubric
```

Every request log records `feature`, `prompt_version`, `model_id`, `retrieval_version` and `trace_id`. Without these you cannot attribute a regression.

### Evals as tests

An eval is a function from (input, output) to a score. Build the suite in layers, cheapest first.

| Layer | What it checks | Method | Cost | Use for |
|-------|----------------|--------|------|---------|
| Deterministic | Schema validity, required fields, forbidden strings, length, citation presence | Code assertions | Near zero | Always; run on every commit |
| Reference-based | Match to a labeled answer (exact, F1, ROUGE, embedding similarity) | Metric against gold | Low | Extraction, classification, QA with ground truth |
| LLM-as-judge | Faithfulness, helpfulness, tone, rubric adherence | Second model scores with a rubric | Moderate | Open-ended generation |
| Human review | Calibration, new failure modes, high-stakes samples | Rubric-based sampling | High | Weekly sample; judge calibration |

Golden set guidance:

- Start with 50 to 100 cases drawn from real, anonymized traffic or realistic synthetic data; grow to several hundred. Include easy, hard, adversarial and out-of-scope cases.
- Version the set. Add a case for every production defect so it cannot return.
- Hold out a portion that engineers do not tune against, to detect overfitting to the golden set.
- Label with a rubric and at least two annotators on a subset to measure agreement.

LLM-as-judge caveats:

- Judges prefer longer answers, their own style, and the first option shown. Randomize position and control for length.
- Use a stronger or different model family than the one being judged where possible.
- Calibrate against human labels. Track judge-human agreement (target at least 80 percent on a labeled sample; TBD per feature). If agreement drops, fix the rubric before trusting scores.
- Use narrow binary or 1 to 5 rubric questions ("Does every claim appear in the context?") instead of "Is this good?".
- Judge scores are noisy. Run n samples, report mean and interval, and gate on tolerance, not on equality.
- Pin the judge model and version too; a changed judge invalidates historical comparisons.

### Regression gates in CI

```yaml
# EXAMPLE: eval gate configuration
eval:
  suite: features/summarize/evals/golden.jsonl
  baseline: main              # compare against last passing run on main
  samples_per_case: 3
  metrics:
    schema_valid:   { min: 0.99 }
    faithfulness:   { min: 0.90, max_drop: 0.02 }
    answer_quality: { min: 4.0,  max_drop: 0.10 }
    p95_latency_ms: { max: 3000, max_rise_pct: 10 }
    cost_per_req_usd: { max_rise_pct: 15 }
  on_fail: block_merge
```

Run the cheap deterministic layer on every PR and the full judged suite on PRs that touch prompts, model config, retrieval or tools, and nightly against main to catch provider-side drift. Budget the eval cost: a 300-case suite with 3 samples and a judge call is roughly 1,800 model calls per run.

### RAG patterns and failure modes

Retrieval-augmented generation grounds answers in your data. Its quality is mostly retrieval quality.

| Stage | Pattern | Failure mode | Mitigation |
|-------|---------|--------------|------------|
| Ingest | Chunk by structure (headings, sections), 200 to 800 tokens with small overlap; attach metadata (source, ACL, date) | Chunks split mid-thought; stale documents; missing ACLs leak data | Structure-aware chunking; re-index on change; filter by caller's entitlements at query time |
| Retrieve | Hybrid search (keyword plus vector), top_k 5 to 20, metadata filters | Vector-only misses exact IDs; too much context dilutes | Hybrid retrieval; tune top_k with evals |
| Rerank | Cross-encoder reranker, keep 3 to 8 | Skipped to save latency, relevance drops | Measure recall at k before and after |
| Generate | Instruct to answer only from context, cite sources, say "not found" | Hallucination beyond context; ignoring context | Faithfulness eval; refusal cases in golden set |
| Post | Verify citations exist; check claims | Fabricated citations | Deterministic citation check |

Authorization is the most common serious RAG defect: the index returns a document the caller may not read. Enforce access control in the retrieval query, not in the prompt.

### Guardrails

Layer controls around the model; do not rely on the prompt alone.

- Input: length caps, schema validation, injection and PII detection, rate limits per user.
- Output: schema validation, toxicity and policy filters (for example Amazon Bedrock Guardrails), PII redaction, citation check, refusal handling.
- Treat model output as untrusted when it feeds anything executable (SQL, shell, HTML, tool calls). See [Agent and Tool Guardrails](agent-and-tool-guardrails.md).

### Latency, cost and token budgets

Set budgets before building, as with any [capacity plan](../03-scaling-and-reliability/capacity-planning-and-cost.md).

| Budget | Typical starting point (illustrative, TBD per feature) | Lever |
|--------|---------------------------------------------------------|-------|
| p95 end-to-end latency, interactive | 3 to 5 s with streaming; first token under 1 s | Streaming, smaller model, shorter context |
| p95 latency, batch or async | Minutes; throughput matters | Batch APIs, queues |
| Cost per request | Set from unit economics; alarm at 2x baseline | Model tier, caching, prompt trimming |
| Input tokens per request | Cap (for example 8k); alarm on p99 | top_k, summarize history |
| Output tokens | Cap with `max_tokens` | Instructions, stop sequences |

Model routing: use a small, fast model for classification and extraction, a larger one for hard reasoning, and escalate only on low confidence.

### Caching and fallbacks

| Technique | Use when | Avoid when | Note |
|-----------|----------|------------|------|
| Prompt (prefix) caching | Large static system prompt or documents repeat | Prefix changes each call | Provider-level; big cost and latency cut |
| Exact-match response cache | Idempotent, deterministic queries | Personalized or time-sensitive output | Key on prompt version, model, normalized input |
| Semantic cache | Many paraphrased FAQs | Answers differ subtly by wording; risk of wrong hit | Set a high similarity threshold; evaluate false-hit rate |
| Retrieval cache | Hot documents | Frequent updates | Invalidate on re-index |

Fallback ladder: retry with backoff and jitter on throttling (see [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)), then secondary model or region, then cached or templated answer, then non-AI path, then an honest error. Test each rung with fault injection.

### Observability

Emit per request: tokens in and out, cost estimate, latency (total and time to first token), model and prompt version, retrieval hit counts, guardrail triggers, cache hit, outcome and user feedback. In CloudWatch:

- Metrics: `TokensIn`, `TokensOut`, `CostUsd`, `ThrottleCount`, `GuardrailBlocked`, `FallbackUsed`, `JudgeScore` (sampled).
- Alarms: cost per hour, p95 latency, throttle rate, quality score drop, guardrail block spike.
- Quality: score 1 to 5 percent of traffic with the judge; review a human sample weekly. See [Observability and SLOs](../01-engineering-practices/observability-and-slos.md).

### PII handling

Minimize what enters the prompt. Mask or tokenize identifiers before the call and rehydrate after. Do not log raw prompts or completions by default; if needed for debugging, sample, redact, set a short retention (for example 7 to 30 days; TBD) and restrict access. Confirm the provider agreement on retention and training.

### Model and version pinning and migration

Pin to a specific model ID and version. Providers deprecate models on published schedules, so track end-of-life dates in the backlog. Migration steps: run the full eval suite on the candidate; compare cost and latency; shadow production traffic and diff outputs; canary at 1, 10, 50, 100 percent with quality alarms; keep the old model warm for rollback until the deprecation date. Treat a model change as a release, not a config tweak.

## Trade-offs and decisions

| Decision | Option A | Option B | Choose A when | Choose B when |
|----------|----------|----------|---------------|---------------|
| Customize | Prompting plus RAG | Fine-tuning | Knowledge changes often; need citations | Stable task, style or format, latency and cost at scale |
| Model | Large general model | Small specialized model | Hard reasoning, low volume | High volume, narrow task |
| Judge | LLM-as-judge | Human only | Scale and fast iteration | High stakes; calibration |
| Hosting | Managed API (Bedrock) | Self-hosted | Speed to market | Data residency or cost at very high volume |

## Anti-patterns

> **Anti-pattern:** Shipping on vibes. Five hand-picked examples is a demo, not a test.

- Floating model aliases that change under you.
- A golden set built from the same data used to tune the prompt.
- Logging full prompts with PII to "debug later".
- Retrieval without per-user authorization filters.
- Unbounded retries on a throttled model, which creates a retry storm.
- Putting secrets or business rules only in the prompt and trusting it to hold.

## Worked example

EXAMPLE: A support-assistant feature answers questions from internal runbooks.

1. Budgets: p95 4 s with streaming, first token under 1 s, cost under 2 cents per request, 6k input tokens max.
2. Design: hybrid retrieval top_k 12, rerank to 5, instruct "answer only from context, cite runbook IDs, otherwise say you do not know". ACL filter on the caller's team.
3. Evals: 200-case golden set (150 real questions, 30 adversarial injection attempts embedded in documents, 20 out-of-scope). Gates: faithfulness at least 0.92, citation validity 1.0, refusal correctness at least 0.95.
4. A prompt change lifts answer quality by 0.2 but drops faithfulness from 0.93 to 0.88. The gate blocks merge; the author tightens grounding instructions and re-runs.
5. Release: shadow 5 percent, canary 10 percent, alarms on judge score and cost per request.
6. Month two: provider announces deprecation of the pinned model in 90 days; the team runs the migration playbook above with the same suite.

## Review questions a Bar Raiser will ask

- Show me the golden set, who labeled it, and what the baseline scores are.
- What happens when the model is down, slow or throttled, and have you tested it?
- How do you know quality has not drifted since last month?
- Which model version is pinned, and when does it reach end-of-life?
- Where is the authorization check for retrieved content, and what PII reaches the model?
- What is the cost per request at 10x traffic?

## Related pages

- [AI-SDLC](ai-sdlc.md)
- [Agent and Tool Guardrails](agent-and-tool-guardrails.md)
- [AI Adoption Policy](ai-adoption-policy.md)
- [Observability and SLOs](../01-engineering-practices/observability-and-slos.md)
- [Testing Strategy](../01-engineering-practices/testing-strategy.md)
- [Caching](../03-scaling-and-reliability/caching.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
- [Capacity Planning and Cost](../03-scaling-and-reliability/capacity-planning-and-cost.md)
