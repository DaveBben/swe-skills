# Verification and testing standard

Shared by `pair-programming`, `code-writer`, and `test-reviewer`. Pick the cheapest check that fails on a wrong build of what must hold. When a unit test with a fake cannot prove a limit (such as "replies within 2 s" on real hardware), name the check that can.

## Cheapest check per risk

| What must hold | Cheapest check that proves it |
|---|---|
| One business rule, calculation, or fixed bug | Unit or regression test (default) + repo lint/type checks |
| DB queries, migrations, transactions, or locks | Integration test against the real engine (isolated per test/worktree)—never an in-memory or SQLite substitute |
| Public interface with cheap real dependencies, or a full user journey | Component or acceptance test; smoke test once the path works end to end |
| Timeouts, retries, races, reconnects, or async state machines | Deterministic test with injected/virtual clock, event barriers, and race detector (`-race`, TSan); seeded fault injection for complex concurrent state—never `sleep` or wall-clock bounds |
| Invariant over all inputs, or untrusted input (uploads, parsers, network) | Property-based or fuzz test with a reproducible seed and no tight per-example wall-clock deadlines |
| Architectural or structural limit (`C-n`, ADR `Detector`) | Deterministic fitness test, static lint/import rule (`import-linter`, `dependency-cruiser`, AST check), or DB/schema constraint failing CI |
| Contract with another service or third-party API | Contract test plus a recorded local fake seeded from sanitized real API traces and failure shapes |
| Probabilistic, AI, or ranking behavior | Deterministic checks for hard invariants (schema, bounds, refusals) + offline eval on a versioned labeled sample with spec threshold and multi-trial consistency |
| Latency, memory, or size limit (`C-n`) | Benchmark on target-like hardware |
| Test strength on critical logic | Diff-scoped mutation testing on changed lines (coverage locates untested lines only, never as a goal) |
| User-facing screen or workflow | Behavior/accessible-role E2E test in a real rendered browser asserting visible state and zero console/page errors across desktop and mobile viewports (saving temporary untracked screenshots for visual inspection) + human live check |
| Money, credentials, PII, or critical invariants (locks, ledgers) | Threat model before coding; pen test before release; formal verification only where a single bug is catastrophic |

## Core test rules

* **Fail on a wrong build:** every test must fail on a plausible wrong implementation (`>` instead of `>=`, constant return, global instead of per-item rule). Include at least a second distinct example (prefer parametrized tables or properties) and test both sides of stated boundaries. Don't re-test what static types or framework wiring already enforce; do test untrusted inputs and real DB/schema constraints.
* **Independent literal oracles through public interfaces:** compute expected outputs by hand from the spec—never by calling product helpers, importing product constants, duplicating production formulas, or asserting private calls, mocks, or log lines. Assert every observable outcome the rule decides.
* **Assert post-failure state:** on every error, timeout, rollback, or rejection test after a write, state mutation, or lock/resource acquisition, assert not only the raised error, but also clean post-failure state (no half-written row or file, unreleased lock, mutated memory, or leaked side effect).
* **Real local dependencies, faithful external fakes:** never mock the unit under test or local collaborators. Fake only external boundaries, using a fake that rejects what the real service rejects (record sent requests and assert in the test, never inside fake handlers).
* **Non-degenerate fixtures:** use distinct field values, unsorted collections with the target item in the middle, and avoid identity values (`0`, `1`, `""`) in happy-path fixtures (test zero and empty explicitly as boundaries).
* **Deterministic, hermetic, and parallel-safe:** inject clocks and seeds, wait on events instead of `sleep` or wall-clock bounds, use millisecond test timeouts matching production's order, bind ephemeral ports (`:0`), isolate per-test temp dirs/DBs/schemas/env vars (`TZ`, `LC_ALL`), make zero outbound network calls, never use shared `/tmp` paths or production data, and never assert exact order on `ORDER BY`-less SQL, unordered maps/sets, or directory listings.
* **No hollow or redundant tests:** never weaken, skip, or delete a test to make code pass; remove or fold tests that catch no wrong build another test misses.

## Deploy, release, and post-launch readiness

Before opening a PR, check whether the branch needs code or tests for how it ships and runs:

* **Startup and real services:** fail-fast startup check on missing or placeholder config; real-service integration or load test when a `C-n` sets a load floor or replaces a live path.
* **Hard-to-undo rollout:** feature flag with a tested off path; error tracking and alerts on the new path.
* **Post-launch success measures:** request logs, traces, counters, or immutable audit entries needed to measure PRD success measures and diagnose failures.
* **Live ops checks (outside the branch):** suggest canary rollout, soak, shadow traffic, A/B, or chaos testing only when the change's risk or a `C-n` warrants them.
