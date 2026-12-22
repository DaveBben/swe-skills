# Verification and testing standard

Pick the cheapest check that fails on a plausible wrong build of what must hold. When a unit test with a fake cannot prove a requirement (such as real DB locking or latency on target hardware), name the check that can.

## Cheapest check per risk

| What must hold | Cheapest check that proves it |
|---|---|
| Business rule, calculation, or fixed bug | Unit or regression test + repo lint/type checks |
| DB queries, migrations, transactions, or unique/lock constraints | Integration test against the real DB engine (isolated per test)—never an in-memory substitute for SQL semantics |
| Public interface with cheap local dependencies, or a user journey | Component or acceptance test; smoke test once the path works end to end |
| Timeouts, retries, races, or async state machines | Deterministic test with injected/virtual clock, event barriers, and race detector (`-race`, TSan)—never `sleep` or wall-clock bounds |
| Invariant over all inputs, or untrusted input (parsers, uploads) | Property-based or fuzz test with a reproducible seed |
| Architectural or structural rule | Deterministic fitness test, static lint/import rule (`import-linter`, `dependency-cruiser`, Semgrep), or DB/schema constraint |
| Third-party API contract | Contract test + recorded local fake seeded from sanitized real traces and failure shapes |
| Probabilistic, AI, or ranking behavior | Deterministic checks for hard invariants (schema, bounds, refusals) + offline eval on a labeled sample with explicit threshold |
| Test strength on critical logic | Diff-scoped mutation testing on changed lines (coverage finds untested lines only, never as a goal) |
| User-facing screen or workflow | Real rendered browser test asserting visible state and zero console/page errors across desktop and mobile + human live click-through |

## Core test rules

* **Fail on a wrong build:** every test must fail on a plausible wrong implementation (`>` instead of `>=`, constant return, global instead of per-item rule). Test both sides of boundaries and include at least two distinct examples where a rule branches. Don't re-test what static types already enforce; do test untrusted inputs and real DB constraints.
* **Independent literal oracles through public interfaces:** compute expected outputs by hand from the scenarios—never by calling product helpers, duplicating production formulas, or asserting private calls, mocks, or log lines. Assert every observable outcome the rule decides.
* **Assert post-failure state:** on every error, timeout, rollback, or rejection test after a write, state mutation, or lock acquisition, assert not only the error, but also clean post-failure state (no half-written row or file, unreleased lock, or leaked side effect).
* **Real local dependencies, faithful external fakes:** never mock the unit under test or local collaborators. Fake only external boundaries, using a fake that rejects what the real service rejects (record requests and assert in the test, never inside fake handlers).
* **Non-degenerate fixtures:** use distinct field values, unsorted collections with the target item in the middle, and avoid identity values (`0`, `1`, `""`) in happy-path fixtures (test zero and empty explicitly as boundaries).
* **Deterministic, hermetic, and parallel-safe:** inject clocks and seeds, wait on events instead of `sleep`, bind ephemeral ports (`:0`), isolate per-test temp dirs/DBs/env vars (`TZ`, `LC_ALL`), make zero outbound network calls, never use shared `/tmp` paths or production data, and never assert exact order on `ORDER BY`-less queries or unordered collections.
* **No hollow or redundant tests:** never weaken, skip, or delete a test to make code pass; fold or remove tests that catch no wrong build another test misses.
