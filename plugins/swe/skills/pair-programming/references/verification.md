# Verification

Pick the cheapest check that fails on a wrong build of what must hold. A unit test with a fake cannot prove "replies within 2 s" on the real device; name the check that can.

The branch's tests prove every criterion (`AC-n`). Anything past them is a suggestion: say what it would catch, and the person decides. A check that needs a live system is theirs to run or grant.

## Before production (on the branch)

| What must hold | Cheapest check that proves it |
|---|---|
| One rule, calculation, or fixed bug | Unit or regression test (the default) + repo lint/type checks |
| Database queries, migrations, transactions, or locks | Integration test against the real engine (isolated per test/worktree)—never an in-memory or SQLite substitute |
| Public interface with cheap real dependencies, or a full user journey | Component / acceptance test; smoke test once a path works end to end |
| Timeouts, retries, races, reconnects, or async state machines | Deterministic test with injected/virtual clock, event barriers, and race detector (`-race`, TSan); seeded fault injection or deterministic simulation for complex concurrent state—never `sleep` or wall-clock bounds |
| An invariant over all inputs, or untrusted input (uploads, parsers, network) | Property-based test or fuzz test (with reproducible seed and no flaky per-example timeout) |
| Architectural or structural constraint (`C-n`: layering, forbidden imports, config rules) | Deterministic fitness function or static lint rule (`import-linter`, `dependency-cruiser`, AST check) failing CI automatically |
| Agreement with another service or third-party API | Contract test checked on both sides |
| Probabilistic, AI, or ranking rule (no single right answer) | Deterministic checks for hard invariants (schema, bounds, refusals) + offline eval on a versioned labelled sample with spec threshold and multi-trial consistency |
| Latency, memory or size limit (`C-n`) | Benchmark on target-like hardware |
| Doubts about test strength on critical logic | Coverage (to spot gaps, never as a target) or diff-scoped mutation test on changed lines |
| User-facing screen or workflow | Behaviour/accessible-role E2E test waiting on visible state (never `sleep` or brittle CSS selectors) + a person trying the task |
| Money, credentials, personal data, or critical invariants (locks, ledgers) | Threat model before coding; pen test before release; formal verification only where one bug is catastrophic |

## Deploy, release, and post-launch (branch impact)

Before opening the merge request, check whether the branch needs code or tests for how it ships and runs:

* **Startup and real services:** fail-fast startup check on missing or placeholder config; real-service integration or load test when a `C-n` names a load or replaces a live path.
* **Hard-to-undo rollout:** feature flag with a tested off path; exception tracking and alerts on the new path.
* **Post-launch success measures:** request-level logs, traces, counters, or immutable audit logs needed to measure PRD success measures and let on-call diagnose failures.
* **Live ops checks (outside the branch):** suggest canary/gradual rollout, soak, shadow-traffic, A/B, or chaos testing only when the change's risk or a constraint calls for them.
