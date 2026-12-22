# Verification and testing standard

Shared by `pair-programming`, `code-writer` and `test-reviewer`. Pick the cheapest check that fails on a wrong build of what must hold. A unit test with a fake cannot prove "replies within 2 s" on real hardware; name the check that can.

## Cheapest check per risk

| What must hold | Cheapest check that proves it |
|---|---|
| One rule, calculation, or fixed bug | Unit or regression test (the default) + repo lint/type checks |
| Database queries, migrations, transactions, or locks | Integration test against the real engine (isolated per test/worktree)—never an in-memory or SQLite substitute |
| Public interface with cheap real dependencies, or a full user journey | Component / acceptance test; smoke test once a path works end to end |
| Timeouts, retries, races, reconnects, or async state machines | Deterministic test with injected/virtual clock, event barriers, and race detector (`-race`, TSan); seeded fault injection for complex concurrent state—never `sleep` or wall-clock bounds |
| An invariant over all inputs, or untrusted input (uploads, parsers, network) | Property-based test or fuzz test (reproducible seed, no tight per-example wall-clock deadlines) |
| Architectural or structural constraint (`C-n`, ADR `Detector`) | Deterministic fitness function, static lint rule (`import-linter`, `dependency-cruiser`, AST check), or DB/schema constraint failing CI automatically |
| Agreement with another service or third-party API | Contract test and local fake seeded from recorded real traces/failure shapes (Digital Twin) |
| Probabilistic, AI, or ranking rule (no single right answer) | Deterministic checks for hard invariants (schema, bounds, refusals) + offline eval on a versioned labelled sample with spec threshold and multi-trial consistency |
| Latency, memory, or size limit (`C-n`) | Benchmark on target-like hardware |
| Test strength on critical logic | Diff-scoped mutation testing on changed lines (coverage spots gaps only, never as a target) |
| User-facing screen or workflow | Behaviour/accessible-role E2E test in a real rendered browser asserting visible state and zero console/page errors across desktop and mobile viewports (saving temporary untracked screenshots to inspect visually) + human live check |
| Money, credentials, personal data, or critical invariants (locks, ledgers) | Threat model before coding; pen test before release; formal verification only where one bug is catastrophic |

## Core test rules

* **Fail on a wrong build:** every test must fail on a plausible wrong implementation (such as `>` for `>=`, constant return, or applying a per-item rule globally). Include a second example with distinct values (prefer parametrized tables or properties) and test both sides of each stated boundary. Skip testing what static types or framework wiring already guarantee; do test untrusted boundary inputs and real DB/schema constraints.
* **Independent literal oracles through public interfaces:** compute expected values by hand from the spec—never by calling product code, importing product constants, duplicating its formula, or asserting internal calls/mocks/log lines. Assert every observable result the rule decides.
* **Assert post-failure state:** for every error, rollback, or failure-path test after a write, state change, or lock/resource acquisition, assert not only the error raised or returned, but also the clean state left behind (no half-written row, file, lock, mutated memory, or leaked side effect).
* **Real local dependencies, faithful external fakes:** never mock the unit under test or local collaborators. Fake only external boundaries, using a fake that refuses what the real service refuses (recording sent requests for assertions in the test, never asserting inside a fake handler).
* **Non-degenerate fixtures:** use distinct field values, unsorted collections with the interesting item in the middle, and avoid identity values (`0`, `1`, `""`) in happy-path fixtures (test zero/empty as explicit boundaries).
* **Deterministic, hermetic, parallel-safe:** inject clocks and seeds, use millisecond test timeouts in production's order, wait on events (never `sleep` or wall-clock bounds), bind ephemeral ports (`:0`), isolate per-test temp dirs/DBs/schemas/env vars (`TZ`, `LC_ALL`), never make outbound network calls or use shared `/tmp` or production data, and never assert exact order on `ORDER BY`-less SQL, unordered maps/sets, or filesystem listings.
* **No hollow or redundant tests:** never weaken, skip, or delete an existing test to make code pass; delete or fold tests that fail on no wrong build another test misses.

## Deploy, release, and post-launch

Before opening a merge request, check whether the branch needs code or tests for how it ships and runs:

* **Startup and real services:** fail-fast startup check on missing or placeholder config; real-service integration or load test when a `C-n` names a load or replaces a live path.
* **Hard-to-undo rollout:** feature flag with a tested off path; exception tracking and alerts on the new path.
* **Post-launch success measures:** request-level logs, traces, counters, or immutable audit logs needed to measure PRD success measures and diagnose failures.
* **Live ops checks (outside the branch):** suggest canary/gradual rollout, soak, shadow-traffic, A/B, or chaos testing only when the change's risk or a constraint calls for them.
