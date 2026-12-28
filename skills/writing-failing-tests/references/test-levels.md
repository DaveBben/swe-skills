# Choosing test levels, properties, and evals

Pick the cheapest check that fails on a plausible wrong build of what must hold. When a lower-level test cannot prove wiring, defaults, DB semantics, or browser behavior, pair it with one thin test at the layer that can.

## Cheapest check per risk

| What must hold | Cheapest check that proves it |
|---|---|
| Pure business rule, calculation, or fixed bug | Unit or regression test + one thin wired test showing the real caller invokes it |
| DB queries, migrations, transactions, or unique/lock constraints | Integration test against the real DB engine (isolated per test)—never an in-memory or different-engine substitute |
| Module handoffs, startup defaults, public API, or full workflow | Component or acceptance test through real entry points with local collaborators intact |
| Overlapping requests, retries, timeouts, or async state machines | Deterministic test with injected clock, event barriers or held write locks, and race detector (`-race`, TSan)—never `sleep` |
| Invariant over all inputs, round-trips, or untrusted parsers | Property-based or fuzz test with a reproducible seed |
| Third-party API contract | Contract test + local fake mirroring real rejection shapes, recording outbound requests for test assertions |
| Probabilistic, AI, or ranking behavior | Deterministic tests for hard invariants (schema, empty-field handling, fallbacks, timeouts) + offline eval on a labeled sample with explicit thresholds |
| User-facing screen, forms, client JS, or mobile layout | Rendered browser test following real links/forms, checking visible state, desktop + mobile viewports, and zero console/network errors |

## Property tests

Use a property test **beside** example tests—not in their place—when a rule says *any, every, always,* or *never* (round-trips, conservation invariants, or matching a simpler reference model). Skip them for UI glue, external calls, or enumerated business cases.

* **Generate the full contract domain:** extra bounds or filters hide the empty, boundary, and huge inputs where bugs live.
* **State the rule, not the implementation:** never compute expected outputs by copying production logic.
* **Kill degenerate builds:** tighten the property until returning the input, an empty result, or a constant fails.
* **Pin shrunk counterexamples** as permanent example tests.

## Probabilistic and AI evals

Use an offline eval when a criterion sets a metric threshold over a labeled sample.

* **Commit the labeled sample** and record who labeled it. Never tune prompts, rules, or parameters only on the eval set—keep unseen cases to check generalization.
* **Take thresholds from the criteria**, never from a passing run.
* **Block degenerate classifiers:** fail with a non-zero exit code on *both* false positives and excessive false negatives—an eval that exits `0` when a model rejects every good input is broken.
* **Exclude short-circuited inputs from model scores:** inputs rejected deterministically before the model runs (such as blank text) belong in unit tests, not in the model's denominator.
* **Cover the story's exact cases and breakouts:** include exact criterion examples, delimiter/prompt breakout attempts, and checks that every required output field (such as a failure reason) is non-empty.
