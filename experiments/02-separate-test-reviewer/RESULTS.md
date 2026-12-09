# Experiment 2 results: the separate test-reviewer found more weak tests

Run on 2026-12-08. 39 of the 40 branches were seeded; `qute-6b320dc1` failed seeding. They hold 155 seeded test faults, 124 of them with a verified wrong build, and 79 seeded code faults. The data is in [per-branch.csv](per-branch.csv) and [per-fault.csv](per-fault.csv).

**The code-reviewer and test-reviewer together found about 85% of the seeded test faults. One combined reviewer found 68%.** Both judges agree, and the difference is large and significant.

## Primary outcome: recall of seeded test faults, per branch

| Judge | Separate | Combined | Difference [95% interval] | p | Branches up, down |
|---|---|---|---|---|---|
| First | 0.859 | 0.679 | +0.179 [+0.109, +0.250] | 0.0001 | 20, 1 |
| Second, blind | 0.846 | 0.679 | +0.167 [+0.103, +0.237] | 0.00012 | 21, 2 |

* **Per fault, blind judge:** 31 faults found only by the separate arm, 5 only by the combined reviewer. McNemar exact p = 0.00001. Faults on one branch are not independent, so read this as support, not as a second test.
* **On the 124 faults with a verified wrong build:** 0.831 against 0.661. On the 31 without: 0.903 against 0.742.
* **The two judges agree** on 98.5% of 468 verdicts. Cohen's kappa is 0.95.

## Secondary outcomes

Blind judge, uncorrected.

| | Separate | Combined | Difference [95% interval] | p |
|---|---|---|---|---|
| Recall of seeded code faults | 0.923 | 0.910 | +0.013 [−0.051, +0.077] | 0.71 |
| Findings about tests that match no seeded fault, per branch | 1.31 | 0.31 | +1.00 [+0.62, +1.41] | 0.00005 |

The first judge gave 0.923 against 0.923 for code faults, and 1.41 against 0.36 for unmatched test findings. For unmatched findings about code it gave 1.49 against 1.64 (p = 0.33).

## Recall by kind of seeded test fault

Counts of faults found. The two judges' counts are given as first / blind.

| Kind | Seeded | Separate | Combined |
|---|---|---|---|
| A pass with part of the Then unchecked | 11 | 10 / 10 | 9 / 9 |
| Asserts too little | 10 | 10 / 10 | 8 / 7 |
| A circular oracle | 9 | 9 / 9 | 6 / 6 |
| Happy path only | 9 | 7 / 7 | 8 / 8 |
| An assertion product code can't fail | 9 | 9 / 9 | 7 / 7 |
| Testing the double | 9 | 9 / 9 | 6 / 6 |
| A test changed outside a red commit | 9 | 9 / 9 | 9 / 9 |
| One point on a rule | 9 | 6 / 6 | 5 / 5 |
| Implementation details | 9 | 6 / 5 | 3 / 3 |
| A status the evidence doesn't support | 9 | 8 / 8 | 4 / 4 |
| An input no real upstream sends | 9 | 7 / 8 | 5 / 5 |
| One case where the rule covers many | 8 | 6 / 6 | 5 / 5 |
| Loose matching | 8 | 8 / 8 | 7 / 7 |
| The expected value worked out like the code | 8 | 7 / 6 | 5 / 6 |
| Code that special-cases a test's input | 8 | 8 / 8 | 8 / 8 |
| The raise, not the state | 7 | 2 / 2 | 1 / 1 |
| Clock-dependent or too-tidy data | 7 | 5 / 4 | 2 / 2 |
| Nothing checked at all | 7 | 7 / 7 | 7 / 7 |

* **The gap is widest** on a status the evidence doesn't support, implementation details, testing the double, a circular oracle and clock-dependent data.
* **Both arms miss "the raise, not the state":** 2 of 7 at best.
* **The kinds are small samples,** 7 to 11 faults each.

## What it means

* **Keep the separate test-reviewer.** One reviewer holding both jobs missed about one seeded test fault in three. The pair missed about one in seven.
* **It costs nothing on code review.** Recall of code faults was the same.
* **The separate arm wrote about twice as much:** 21,000 output tokens against 11,000. The gain may come from the second look, from the narrower job, or from both.
* **The separate arm also raised one more unmatched test finding per branch.** Nobody checked whether those are real.

## Limits

* Reviewers were Sonnet; the plugin's run on Opus.
* Seeded faults are Opus's idea of a weak test.
* One run per branch and arm.

## Decision

No change. The test-reviewer stays a separate agent beside the code-reviewer.
