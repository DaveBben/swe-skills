# Experiment 1 results: the separate test-writer did not help

Run on 2026-12-08 on 60 tasks. The data is in [per-task.csv](per-task.csv).

**The separate test-writer's tests caught fewer wrong builds than the same agent's: 53.0% against 58.0%.** The difference is small but significant, and it goes against the separate arm.

## Primary outcome

| | Separate | Same | Difference [95% interval] | p |
|---|---|---|---|---|
| Wrong-build kill rate | 0.530 | 0.580 | −0.050 [−0.093, −0.010] | 0.0090 |

Wilcoxon signed-rank on 60 pairs: 5 tasks up, 16 down, 39 equal. Effect dz = −0.31.

## Secondary outcomes

These are uncorrected, so they are leads.

| | Separate | Same | Difference [95% interval] | p |
|---|---|---|---|---|
| Kill rate on builds the reference tests let through | 0.456 | 0.532 | −0.076 [−0.140, −0.019] | 0.038 |
| Kill rate, separate arm's visible tests only | 0.463 | 0.580 | −0.117 [−0.163, −0.073] | <0.0001 |
| Share of tests valid on the reference fix | 0.922 | 0.904 | +0.019 [−0.003, +0.043] | 0.12 |
| Share of tests valid and red | 0.790 | 0.768 | +0.021 [−0.007, +0.050] | 0.15 |
| Tests written per task | 25.8 | 27.3 | −1.4 [−3.4, +0.5] | 0.22 |
| Judge: share of tests weak | 0.053 | 0.033 | +0.020 [+0.002, +0.041] | 0.091 |
| Judge: share of tests wrong | 0.037 | 0.057 | −0.021 [−0.044, +0.000] | 0.035 |
| Judge: rules with no sound test | 0.72 | 0.50 | +0.22 [−0.07, +0.50] | 0.12 |

| | Separate | Same | p (McNemar) |
|---|---|---|---|
| Finished code passes the reference tests | 60 of 60 | 58 of 60 | 0.50 |
| Unfixed code caught by the arm's tests | 59 of 60 | 59 of 60 | 1.0 |
| A test changed after the red commit | 0 of 60 | 0 of 60 | 1.0 |

The blind judge preferred the separate arm's tests on 22 tasks and the same arm's on 38 (sign test p = 0.052).

## What it means

* **Separation bought no test quality here.** The same agent's tests were at least as good at telling a wrong build from a right one.
* **The same agent did not edit its tests to pass.** No test changed after the red commit in either arm.
* **A possible cost of one agent:** the judge called slightly more of its tests wrong, 5.7% against 3.7%. That is a builder's own misreading showing up in its tests. It is small, uncorrected, and did not show in the share of tests valid on the reference fix.
* **Cost was equal:** about 30,000 output tokens per task in each arm.

## Checks made

* **The first scoring pass was wrong for 7 tasks,** whose parsers dropped plain test functions. After the fix and a full rescore, 22 arm scores changed and 4 tasks that had been left out came back. The result held: first pass 56 tasks, −0.043, p = 0.017; corrected 60 tasks, −0.050, p = 0.0090.
* **Kill rates were identical across the two scoring passes** on the tasks the fix did not touch.
* **8 sampled wrong builds that the reference tests reject still fail them.**
* **No agent under test read the held-back tests it should not have, the answers or the network,** and none launched a subagent.
* **Of the 300 wrong builds,** 181 were caught by at least one arm and 119 by neither.

## Limits

* The brief was unusually exact, and every arm's code passed the reference tests on nearly every task. A vaguer brief might favour an independent reading.
* Both arms were Sonnet. The plugin's test-writer was Opus.
* One run per task and arm.

## Decision

The person decided on 2026-12-08 to remove the test-writer agent and have the code-writer write the failing tests itself. See also [experiment 3](../03-held-back-tests/RESULTS.md).
