---
name: writing-failing-tests
description: >-
  Use before writing implementation code or fixing a bug whenever you are writing
  failing tests first ("write failing tests", "red first", "TDD this slice",
  "turn these acceptance criteria into tests", "write a regression test for this
  bug"). Guides choosing test levels, avoiding wiring, default, state, UI, and
  concurrency blind spots, and verifying every test fails on its rule assertion
  before coding. Not for scoping requirements (use align), pairing orchestration
  (use pairing), or auditing a finished branch's tests (use test-reviewer).
---

# Writing failing tests

Write failing tests before the implementation so the code must satisfy agreed behavior, not after-the-fact assumptions. **A test earns its place by failing on a plausible wrong build and passing deterministically on every right build.**

Load reference files **on demand**—skip any file the current change does not need.

## 1. Ground in the contract and real boundaries

* Read the acceptance criteria (or bug report), the code and callers you will touch, and the repo's test runner and fixtures.
* Never touch production hosts, real credentials, or personal data.
* Check real input and payload shapes against the codebase's migrations, schemas, parsers, or recorded samples—do not invent tidy shapes from memory.
* **Treat nearby tests as convention precedent, not a quality model.** Match file layout and naming, never weak assertions or heavy mocks.
* **Never guess unspecified behavior:** if a criterion is vague, contradictory, or leaves an observable outcome open (such as an empty failure reason or tie-break order), stop and settle it before writing a test for it.

## 2. Choose test levels and protect the wiring

Load [references/test-levels.md](references/test-levels.md) when picking test layers, writing property tests, or designing probabilistic/AI evals.

* **Pick the cheapest check that fails on a plausible wrong build:** unit tests for pure rules, the real DB engine for SQL/locks/transactions, and a rendered browser for client-side UI and scripts.
* **Never stop at pure helper tests:** unit tests prove math, never wiring. Pair them with at least one thin wired test across the real module boundary or entrypoint so a caller that skips the helper or passes blank arguments still fails.
* **Follow real UI navigation:** in web or UI tests, fetch the rendered page and follow its actual links and form `action` targets instead of posting directly to internal endpoints—especially for secondary flows like Add, Retry, and post-redirect reloads.
* Skip tests for guarantees the compiler, static type checker, or language runtime already enforce.

## 3. Design tests that reject plausible wrong builds

Before writing each test, name one concrete wrong build it must fail (`>` for `>=`, constant return, global wipe instead of per-item, ignored wiring, skipped reset). If you cannot name one, strengthen the fixture or drop the test.

Load [references/wrong-build-traps.md](references/wrong-build-traps.md) when testing state writes, external APIs, clocks/defaults, web UIs, concurrency, or security boundaries.

* **Independent literal oracles:** compute expected values by hand from the criteria. Never call product helpers, import product constants, duplicate production formulas, copy printed output, or assert mock calls, private fields, or log lines.
* **Assert every observable `Then`:** assert every visible and persisted outcome the rule decides—including intermediate pending states, rendered error text, redirects, and disabled controls. Re-read each test name and verify its assertions prove everything the name claims.
* **Start state transitions from established, non-zero state:** never test a reset or "unchanged on failure" starting from `0` or empty; build up prior state first. Include a second sibling item so a global clear or update fails.
* **Use non-degenerate fixtures:** use distinct field values, unsorted collections whose expected order contradicts insertion/ID/alphabetical order, explicit ties, and non-identity happy-path values (test `0`, `1`, and `""` explicitly as boundaries).
* **Real local collaborators, faithful external fakes:** never mock the unit under test or local modules. Fake only external boundaries (third-party APIs, clocks, randomness, OS/hardware). Record outbound requests on fakes and assert load-bearing contract fields in the test—endpoint/model, forwarded upstream data, schema/fallback flags, timeouts, and zero calls on early-rejected paths.
* **Test un-overridden production defaults:** whenever a fixture injects a clock, host, URL, timeout, or retry cap, add one test exercising the real default wiring (for example, local timezone under a non-UTC `TZ`, localhost bind default, or real client retry/timeout settings).
* **Assert post-failure state and atomicity:** on every error, timeout, rejection, or mid-write crash test, assert clean post-failure state—no half-written rows or files, untouched prior progress, and no leaked locks. For multi-step atomic writes, inject a failure between writes and verify rollback.
* **Test real overlapping concurrency:** sequential repeats do not prove concurrency safety. When a rule says "counts once" or "at most one", commit a deterministic overlapping test (threads or tasks paused on a barrier or held DB write lock) and assert the final persisted count and state.
* **Test lookalike rejections at security and parsing boundaries:** do not test only obviously unrelated bad inputs. Test near-misses—prefix/suffix host lookalikes, wrong port or scheme, delimiter breakouts, empty strings inside valid structured fields, and extreme numeric or size bounds.
* **Stay deterministic and hermetic:** inject clocks and seeds, wait on events or deadline polls instead of `sleep`, bind ephemeral ports (`:0`), isolate per-test dirs and DBs, sort before asserting order on unordered queries, and **scrub environment variables by prefix** (all `APP_*`, provider vars, `*_PROXY`, `LOG_*`) instead of deleting two or three guessed names.

## 4. See every test fail for the right reason

* **Keep red tests uncommitted in the working tree** while implementing—never commit broken red commits to history so `git bisect` stays clean.
* **Run the new tests before implementing.** Each must fail on its **rule assertion**, showing the expected criterion value against what the code currently produces.
* **Import, compile, syntax, collection, fixture, or `NotImplementedError` errors are the wrong reason:** add a minimal compiling stub returning an empty, zero, or dummy value of the right type and rerun until the assertion fails.
* **Investigate any test that passes before your change:** it either guards unchanged behavior (prove it by briefly breaking the guarded line and restoring it) or is vacuous (empty loop, swallowed exception, or an assertion product code cannot fail).
* Implement the smallest general code that makes the tests pass, run the repo's `./check`, and commit tests and implementation together once green.

## 5. Keep the suite honest and gated

* **Save every check you run:** a throwaway script, `curl`, or browser session that proved something becomes a test before you commit. This is the most common way a behavior you saw working ends up unprotected.
* **Once green, remove what you added one piece at a time:** each guard, argument, setting, and page element. If the tests stay green, that piece is untested. Go through all of them, because bugs you pick yourself lean towards mistakes you already thought of.
* **Never hide the sole test of a criterion behind a skipped marker** (such as `slow` or manual-only) unless fast tests already protect the rule or CI runs it on every PR.
* **Never weaken, skip, or delete a test to make code pass.** If a test genuinely contradicts the criteria, update the expectation explicitly and state why.
* **Remove hollow leftovers:** delete scaffold or template tests that only verify the language runtime or catch no wrong build another test misses.
* **Audit risky slices independently:** after implementing stateful, concurrent, auth, or multi-boundary slices, run `test-reviewer` in a fresh context to prove wrong builds cannot slip past.
