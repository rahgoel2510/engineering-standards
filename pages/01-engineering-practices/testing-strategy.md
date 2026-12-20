---
title: Testing Strategy
labels: testing, quality, engineering-practices
order: 2
status: draft
owner: TBD
---

Tests exist to let you change the system with confidence, not to produce a coverage number. A good strategy places each kind of test where it gives the fastest, most reliable signal for the lowest cost, and treats the test suite as production code with an owner and an SLO of its own. This page defines the test layers, coverage targets, the flaky-test policy and the rules for test environments and data.

> **Tenet:** A test that cannot fail for a real reason, or fails for a fake one, is worse than no test; it teaches the team to ignore red.

## In 60 seconds

- **Why it matters:** A slow, flaky suite teaches people to rerun red builds. Then a real bug goes green by luck and ships.
- **What you do:**
    1. Run unit, integration and contract tests on every pull request, as a merge gate.
    2. Keep the gating suite at 10 minutes or less at p90.
    3. Quarantine a flaky test within 2 business days; fix or delete it within 10.
    4. Protect every cross-service API with a consumer-driven contract test.
    5. Use synthetic or masked data, never production personal data.
- **Start with:** [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md), where passing tests meet a safe rollout.

## Why this matters

A team has 92 percent line coverage and a 45-minute suite with 3 percent flaky failures. Engineers rerun red builds until they go green. One day a real regression in the retry logic shows red; it is rerun twice, goes green by luck, and ships. The coverage number was high and the suite was useless as a safety net. The standard below optimizes for signal quality: fast, deterministic tests concentrated where defects are costly.

## The standard

| Level | Statement | Verified by |
|---|---|---|
| Must | Every service has automated unit, integration and contract tests that run on every PR and gate merge. | Required CI status checks; pipeline definition review |
| Should | Unit-test line coverage on changed code is at least 80 percent; branch coverage on business-critical modules (money, auth, data deletion) is at least 90 percent. Whole-repo coverage is tracked but not a gate. | Coverage tool diff-coverage check in CI |
| Must | PR-gating test suite completes in 10 minutes or less at p90. Slower suites are split, parallelized or moved to post-merge stages. | CI duration dashboard; alarm on p90 over 10 minutes |
| Must | A test that fails intermittently is quarantined within 2 business days and fixed or deleted within 10. Flake rate of the gating suite stays under 1 percent of runs. | Flaky-test tracker with age report; weekly team review |
| Must | Consumer-driven contract tests protect every cross-service API and event schema. | Contract broker verification in the provider pipeline |
| Should | Each service has a load test run against a production-like stack before launch and after any change that alters capacity assumptions. | ORR checklist item; load test report linked in design doc |
| Must | Tests never use production data containing personal or regulated information; test data is synthetic or masked. | Data classification review; DLP scan of test fixtures |
| Should | Every production defect that reaches Sev2 or above produces a regression test before the COE is closed. | COE action item closure check |

## How it works

### The layers

```text
                 /\
                /  \        E2E / synthetic journeys   (few; minutes; staging + prod canaries)
               /----\
              /      \      Contract + integration     (some; seconds to a minute; real deps in containers)
             /--------\
            /          \    Unit                       (many; milliseconds; no network)
           /------------\
```

A rough starting ratio is 70 percent unit, 20 percent integration and contract, 10 percent end to end, measured by count. For services that are mostly glue between AWS services (Lambda plus SQS plus DynamoDB), invert the thinking: the interesting bugs are in the integration, so favor integration tests against real or emulated services and keep unit tests for pure logic.

| Layer | Scope | Speed target | Typical tools | Main risk if missing |
|---|---|---|---|---|
| Unit | One function or class, no I/O | Under 100 ms each | JUnit, pytest, Jest | Logic bugs found late |
| Integration | Service plus real database or queue | Under 5 s each | Testcontainers, LocalStack | Config and query bugs |
| Contract | Consumer expectations of an API or event | Under 2 s each | Pact, schema registry compatibility | Breaking changes across teams |
| End to end | A user journey across services | Under 60 s each | Playwright, API-driven scripts | Wiring and environment bugs |
| Load and soak | Capacity and leaks | Minutes to hours | k6, Gatling, Locust | Capacity surprises |
| Chaos and fault injection | Dependency failure behavior | Scheduled | AWS Fault Injection Service | Untested failure modes |

### Writing good tests

A test names the behavior, arranges only what matters, and asserts on outcomes rather than implementation.

```python
def test_refund_is_idempotent_for_same_key(ledger, clock):
    # Arrange: a captured payment
    payment = ledger.capture(amount=1000, currency="USD", key="pay-1")

    # Act: the client retries the same refund request twice
    first = ledger.refund(payment.id, amount=400, idempotency_key="rf-1")
    second = ledger.refund(payment.id, amount=400, idempotency_key="rf-1")

    # Assert: one refund recorded, same result returned
    assert first.id == second.id
    assert ledger.balance(payment.id) == 600
```

Rules of thumb: no sleeps (inject a clock or poll with a bounded timeout), no shared mutable state between tests, no ordering dependencies, one reason to fail per test, and tests do not call real third-party services.

### Why coverage targets are what they are

Line coverage is a floor, not a goal. Below about 60 percent, large untested areas hide defects. Between 80 and 90 percent, each extra point costs increasingly more for increasingly trivial code (getters, generated code, logging). We therefore gate on diff coverage of 80 percent so new code is tested, and demand 90 percent branch coverage only where the cost of failure is high. Add mutation testing on critical modules quarterly: if mutants survive, your tests execute code without asserting on it.

### Flaky test policy

1. CI auto-detects a test that fails then passes on retry on the same commit and files an entry in the flake tracker.
2. Owner quarantines it (excluded from the gate, still run nightly) within 2 business days.
3. Fix or delete within 10 business days. Deleting is acceptable: a test nobody will fix is not protecting anything.
4. Track flake rate per suite weekly. Over 1 percent triggers a stop-the-line focus week for that team.

Common root causes: time and timezone assumptions, shared databases, uncontrolled concurrency, ordering assumptions, network calls to real services, and test data collisions.

### Test environments and data

| Environment | Purpose | Data | Rule |
|---|---|---|---|
| Local and ephemeral per-PR | Developer and PR tests | Synthetic fixtures | Created and destroyed by pipeline; no shared state |
| Shared integration or staging | Cross-service checks, pre-prod bake | Synthetic or masked | Must mirror production topology and config; drift is a defect |
| Production (synthetics, canaries) | Continuous journey verification | Dedicated test tenants | Clearly tagged; excluded from business metrics |

Prefer ephemeral per-PR environments built from the same infrastructure-as-code as production. A shared staging that is permanently broken is a sign to invest in ephemeral environments.

## Trade-offs and decisions

The cards below summarise how to stand in for a dependency or an environment in a test; the table after them keeps the full rules.

```compare
title: Choose how to test against a dependency
caption: Each option trades speed against fidelity, so match it to what could break.
option: Mocks for dependencies | Fast, but mocks drift from reality. | Pure logic with a stable, simple interface | Avoid when the dependency semantics matter (SQL, S3 consistency, retries)
option: Real dependency in a container | Slower, with high fidelity. | Data access, messaging, serialization | Avoid when the dependency is slow to start or licensed
option: Emulators such as LocalStack | Fidelity gaps; verify in a real account for those. | AWS API shape and basic behavior | Avoid when IAM, throttling or eventual consistency matter
option: Full end-to-end on every PR | Slow and flaky; prefer contracts plus post-merge end-to-end. | Small system with a fast suite | Avoid with many services or long journeys
option: Test in production | Needs strong isolation and tagging. | Confirming real-world behavior with canaries and synthetics | Avoid for destructive or irreversible actions
```

The full table follows.

| Option | Use when | Avoid when | Cost |
|---|---|---|---|
| Mocks for dependencies | Pure logic with a stable, simple interface | The dependency semantics matter (SQL, S3 consistency, retries) | Fast, but mocks drift from reality |
| Real dependency in container | Data access, messaging, serialization | Dependency is slow to start or licensed | Slower; high fidelity |
| Emulators (LocalStack) | AWS API shape and basic behavior | IAM, throttling, eventual consistency matter | Fidelity gaps; verify in a real account for those |
| Full E2E on every PR | Small system, fast suite | Many services, long journeys | Slow and flaky; prefer contracts plus post-merge E2E |
| Test in production (canary, synthetics) | Confirming real-world behavior | Destructive or irreversible actions | Needs strong isolation and tagging |

## Anti-patterns

> **Anti-pattern:** The ice-cream cone. Most tests are slow end-to-end UI tests, few unit tests. The suite is slow and flaky, so people stop trusting it.

- **Coverage theater.** Tests with no assertions, written to move a number.
- **Testing the mock.** Asserting that the stub was called with the arguments you just set.
- **Retry-until-green in CI.** Hides flakes and real race conditions.
- **Shared mutable staging data.** One team's test breaks another's.
- **Snapshot tests approved blindly.** Large snapshots updated without reading the diff.
- **Skipping tests to meet a date.** The debt appears in the next incident.

## Worked example

An order service calls an inventory service. The inventory team renames a field from `qty` to `quantity` in a minor release. With no contract test, the orders consumer silently reads null and oversells for 40 minutes. With a consumer-driven contract, the orders team publishes a Pact stating it needs `qty` (integer). The inventory pipeline verifies the contract on every PR and fails before merge. The fix is to add `quantity` while keeping `qty` for a deprecation window, with the contract updated when the consumer migrates. The cost is a contract file and a broker; the benefit is that the failure occurs in the provider's PR rather than in production.

## Review questions a Bar Raiser will ask

- What is the p90 duration and the flake rate of your gating suite? What do you do when it exceeds the targets?
- Which tests would have caught your last Sev2, and does one exist now?
- How do you test failure behavior: timeouts, throttling, a dependency returning errors?
- How do you prevent a breaking change to an API or event your consumers use?
- Is any production personal data present in a non-production environment?
- When did you last delete a test, and why?

## Related pages

- [Code Quality and Review](code-quality-and-review.md)
- [CI/CD and Deployment Safety](ci-cd-and-deployment-safety.md)
- [Production Readiness Review (ORR)](production-readiness-review.md)
- [Performance and Load Testing](../03-scaling-and-reliability/performance-and-load-testing.md)
- [Resilience Patterns](../03-scaling-and-reliability/resilience-patterns.md)
- [API Design](../02-system-design/api-design.md)
