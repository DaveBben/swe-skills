---
name: writing-failing-tests
description: >-
  Use before writing implementation code or fixing a bug, whenever tests come first
  ("write failing tests", "red first", "TDD this slice", "turn these acceptance
  criteria into tests", "write a regression test for this bug"). Covers which level
  to test at, how to write tests a wrong build can't pass, and how to check they
  fail for the right reason. Not for scoping requirements (use align), building a
  story together (use pairing), or auditing a finished branch's tests (use
  test-reviewer).
---

# Writing failing tests

**A test earns its place by failing on a plausible wrong build and passing every time on every right build.**

## 1. Read the contract

* Read the acceptance criteria or bug report, the code and callers you will touch, and the repo's test runner and fixtures.
* **If a criterion is vague, contradictory, or leaves a visible outcome open** (an empty failure reason, a tie), settle it with the user before writing a test for it.
* **Find the tests that already cover this code:** search the test suite for the function, route, table, or rule you will change, and read what those tests assert. You will extend or update them before adding new ones.
* Take input shapes from the codebase's migrations, schemas, parsers, or recorded samples. Don't invent tidy ones.
* Copy the layout and naming of nearby tests, not their weak assertions or heavy mocks.
* Never touch production hosts, real credentials, or personal data.

## 2. Pick the level

Load [references/test-levels.md](references/test-levels.md) when the right level isn't obvious, or for property tests and AI evals.

* **Use the cheapest check a wrong build fails:** a unit test for a pure rule, the real database engine for SQL, locks, and transactions, a rendered browser for client-side behavior.
* **Test the wiring too:** beside unit tests of a helper, keep one thin test through the real caller or entry point. Otherwise a caller that skips the helper, or passes it `""`, still passes.
* **Follow the real UI:** fetch the rendered page and use its actual links and form `action`s, including secondary flows like Add and Retry. A test that posts straight to the endpoint passes even when the button is gone. After a form post, check the redirect, so a refresh can't submit twice.
* Skip tests for what the compiler, type checker, or language already guarantees.

## 3. Rule out wrong builds

Before writing each test, name one wrong build it must fail, such as `>` for `>=`, a constant return, or a skipped reset. If you can't name one, strengthen the test or drop it.

* **If an existing test already fails on that wrong build, don't write another.** If it covers the rule but misses your case, add the case to it. Start a new test file only for behavior no existing file covers, not for a new story or review round.
* **Don't test that something was removed.** When a feature, flag, or setting goes, delete its tests and add none for its absence, even if a criterion says it is gone. Rules that live code follows still need tests, such as "a rejected request makes no call".
* **Work out expected values by hand** from the criteria. Never reuse product helpers, constants, or formulas, or paste printed output. Don't assert private fields or calls between your own modules.
* **Check everything the `Then` and the test's name claim,** both visible and saved: pending states, error text, redirects, disabled controls. A test named "moves the schedule once" that checks only the verdict says nothing about the schedule.
* **Start from built-up state:** test a reset, or "unchanged on failure", from progress above zero, and check it both during the failure and after recovery. Starting at `0` hides a wipe.
* **Use at least two items** with distinct values, a tie, and an expected order that differs from insertion, ID, and alphabetical order. One item hides a clear-all, and sorted data hides a missing sort. Keep `0`, `1`, and `""` for boundary tests.
* **Fake only what is outside the project:** third-party APIs, clocks, randomness, the OS, hardware. Record what is sent to the fake and assert the fields that matter: endpoint, model, forwarded data, schema and fallback flags, timeouts. Check that a request rejected early makes no call.
* **Test the real defaults:** when a fixture sets a clock, host, URL, timeout, or retry cap, add one test of the real constructor or entry point without it. Otherwise nobody notices a UTC clock, a `0.0.0.0` bind, or retries that last minutes.
* **Check the state after every failure:** no half-written rows or files, earlier progress untouched, no lock still held. For writes that belong together, make the second fail and check that the first rolled back.
* **Overlap concurrent calls for real:** hold two threads or tasks at a barrier or a database write lock, then check the final count and state. Running them one after the other proves nothing.
* **Use near misses at security and parsing boundaries:** lookalike hosts (`http://<host>.evil.test`), the wrong port or scheme, delimiter breakouts, empty strings inside valid payloads, and extreme sizes and integers.
* **Keep tests deterministic and isolated:** inject clocks and seeds, wait on events instead of `sleep`, use port `:0` and a fresh directory and database per test, and sort before comparing unordered results. Hide every environment variable outside a short keep-list, because deleting the few you think of misses the next one.

## 4. See every test fail for the right reason

* Run the new tests before implementing. Each must fail on its **rule assertion**, showing the expected value against what the code gives now.
* An import, syntax, collection, fixture, or `NotImplementedError` failure is the wrong reason. Add a stub that returns an empty or zero value of the right type, and run again.
* A test that already passes either guards behavior you aren't changing (prove it by breaking the guarded line and restoring it) or can't fail at all. Fix or drop the second kind.
* Keep failing tests out of commits, so `git bisect` still works.

## 5. Once the tests pass

* **Check that the tests notice a wrong build:** run the repo's mutation tool on the changed code, and add a test for each survivor a user would notice. By hand, remove only what the tool can't reach, one piece at a time: page elements, client scripts, settings, and guards against overlapping requests. With no tool, do this for every piece you added.
* **Save every check you ran:** turn each throwaway script, `curl`, or browser session that proved something into a test. A race you ran by hand protects nothing tomorrow.
* **Keep every criterion tested in CI:** never leave its only test behind a skipped marker such as `slow`.
* **Never weaken, skip, or delete a test to make code pass.** If a test contradicts the criteria, change the expectation openly and say why. Deleting the tests of a removed feature is fine.
* **Delete template tests** that guard no product rule.
* Run `./check`, then commit the tests and code together. Leave `test-reviewer` until the merge request.
