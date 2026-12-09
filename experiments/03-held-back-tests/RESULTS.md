# Experiment 3 results: the held-back tests caught nothing

Run on 2026-12-08 on 60 tasks, inside experiment 1's separate arm. The data is in [per-task.csv](per-task.csv).

**On 0 of 57 tasks did a held-back test fail on code that passed every visible test.**

## Primary outcome

| | Count | Share [95% interval] |
|---|---|---|
| Tasks with a valid held-back test | 58 of 60 | 0.967 [0.886, 0.991] |
| Catch rate: visible tests all pass, a valid held-back test fails | 0 of 57 | 0.000 [0.000, 0.063] |

57 of the 58 tasks had every visible test passing on the finished code. With no catch, the true rate is below 6.3% at 95% confidence.

## Secondary outcomes

| | Result |
|---|---|
| Held-back tests invalid on the reference fix | 65 of 568, 0.114 [0.091, 0.143] |
| Finished code the reference tests reject | 0 of 57 |

| Kill rate of the separate arm's tests | Visible only | Visible plus held-back | Difference [95% interval] | p |
|---|---|---|---|---|
| | 0.463 | 0.530 | +0.067 [+0.037, +0.100] | 0.0004 |

16 tasks up, none down, 44 equal.

## What it means

* **Holding tests back did nothing here.** The builder never wrote code that fit the visible examples and broke the rule, so the hidden tests had nothing to catch.
* **The extra examples are worth writing.** Added to the visible tests, they lifted the kill rate from 46% to 53%. That is a gain from having the tests, not from hiding them.
* **One hidden test in nine was itself wrong:** it failed on the reference fix. A held-back test nobody can see is also a test nobody can question.
* **Hiding has a cost.** It needs a second agent, a second copy of the brief, a rule that reviewers never read the brief's directory, and a step for the coordinating session.

## Limits

* The brief was exact, and the builder's code passed the reference tests on all 60 tasks. With a vaguer brief or a weaker builder, hidden tests might catch more.
* No arm had the same tests visible to the builder, so this does not measure hidden against visible directly.
* One run per task.

## Decision

The person decided on 2026-12-08 to remove held-back tests. The code-writer still writes a second example per rule, with other values, as an ordinary test.
