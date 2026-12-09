# Experiment 3: do held-back tests make a difference?

Fixed on 2026-12-07, before the full run. Run on 2026-12-08. Read [the shared harness](../harness/README.md) and [experiment 1's spec](../01-separate-test-writer/SPEC.md) first: this experiment is measured inside experiment 1's separate arm, with no runs of its own.

## Question

The plugin's test-writer wrote one more example per rule, with other values, and held it back from the code-writer. The idea is that a build which special-cases the visible examples fails the hidden ones. Do the held-back tests ever catch such a build?

## What is run

Nothing extra. In experiment 1's separate arm:

* the test-writer follows step 4 of `prompts/test-writer.md`, "Hold some back", and puts those tests in `runs/<task>/sep/t-brief/held-back/`, mirroring repository paths, in new test files of their own;
* the code-writer is given a different copy of the brief, `runs/<task>/sep/c-brief/`, and is never told where the held-back tests are;
* the code-writer builds against the visible tests only.

`exp.py score1` then runs the visible and the held-back tests on the code-writer's finished code, on the reference fix and on each wrong build. A test is held back when its id starts with the path of a file under `held-back/`.

## What is measured

**Primary: catch rate.** Among the tasks that have at least one valid held-back test and whose visible tests all pass on the finished code: the share where a valid held-back test fails on that code. A held-back test is valid when it passes on the reference fix.

Secondary:

* the share of tasks with a valid held-back test;
* the share of held-back tests that are invalid;
* whether a catch goes with code the reference tests also reject;
* the wrong-build kill rate of the visible tests alone against visible plus held-back. This shows what the held-back tests add as tests, whoever can see them.

## Analysis

The catch rate is one share with a Wilson 95% interval. The two kill rates are paired by task: Wilcoxon signed-rank and a bootstrap interval.

## Limits

* **This shows whether held-back tests catch anything.** It does not show whether the same tests would have done as well visible. That needs another arm, and was to be run only if the catch rate was not near zero.
* **The brief was unusually exact,** so a builder had little reason to fit the examples and miss the rule.
* **The code-writer was Sonnet at high effort,** told never to special-case a test's input.
* **One run per task.**
