# Experiment 4 results: a two-sentence prompt did about as well

Run on 2026-12-08 on the same 60 tasks. The data is in [per-task.csv](per-task.csv).

**The bare prompt's tests caught 56.3% of the wrong builds, against 53.0% for the separate test-writer and 58.0% for the same agent.** Neither difference is significant.

## Kill rate

| Bare against | Bare | Other | Difference [95% interval] | p | Up, down, equal |
|---|---|---|---|---|---|
| Separate | 0.563 | 0.530 | +0.033 [−0.030, +0.097] | 0.12 | 20, 15, 25 |
| Same | 0.563 | 0.580 | −0.017 [−0.080, +0.047] | 0.66 | 15, 20, 25 |
| Same, on builds the reference tests let through | 0.485 | 0.532 | −0.047 [−0.135, +0.037] | 0.44 | 16, 21, 23 |

## Other measures, bare against the same agent

| | Bare | Same | Difference [95% interval] | p |
|---|---|---|---|---|
| Share of tests valid on the reference fix | 0.838 | 0.904 | −0.066 [−0.111, −0.022] | 0.0015 |
| Tests written per task | 19.2 | 27.3 | −8.1 [−10.7, −5.6] | <0.0001 |
| Lines of code changed | 69.3 | 66.0 | +3.3 [+1.1, +5.7] | 0.0004 |

Finished code passes the reference tests: bare 58 of 60, separate 60 of 60, same 58 of 60. Bare against same: 2 tasks each way, McNemar p = 1.0.

## What it means

* **Most of what the tests catch comes from the model and the task's text,** not from the instruction files. A short prompt that names "circular" and "weak" got the same kill rate with 30% fewer tests.
* **The bare prompt's tests were wrong more often.** 16% failed on the reference fix, against 10%. It guessed more about what the task meant.
* **It cost about the same:** 21,000 output tokens for the builder and 12,000 for its reviewer, against about 30,000 for each of experiment 1's arms.

## What happened in the runs

* **All 60 agents wrote tests and launched a reviewer.** 56 used a general-purpose agent. 4 picked the plugin's `swe:code-reviewer`: `ans-cd473dfb`, `ol-322d7a46`, `ans-fb144c44` and `ol-0dc5b20f`.
* **Reviewers changed the outcome.** Agents reported fixing what reviewers found, such as an argument-injection path, a vault value echoed into an error message, and a lookup failure that would have deleted records.
* **4 agents looped on their own wait timer** and were stopped after their reviewer had finished.
* **No agent or reviewer read the answers, the task data or another arm's work.** A few looked at the top of `exp.py`, which shows where the answers are kept. None went there.
* **One task, `ans-d72025be`, was edited after scoring began.** Scored again, its numbers were identical.

## Limits

* The bare arm had a review-and-fix round that experiment 1's arms did not.
* Added after the first three experiments were read, so nothing here was fixed in advance.
* The kill rate is not the only thing the plugin's files are for. They also fix the red commit, the report and the merge request, which this experiment does not measure.
* One run per task.

## Decision

None taken from this experiment alone. It supports experiment 1: the separate test-writer was not what made the tests good.
