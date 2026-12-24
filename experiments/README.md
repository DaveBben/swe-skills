# Experiments

Each folder is one experiment on how this plugin is built. `SPEC.md` holds enough to run it again from nothing. `RESULTS.md` holds what was found and what was decided. The CSV files hold the numbers per task.

| Experiment | Question | Result | Decision |
|---|---|---|---|
| [01-separate-test-writer](01-separate-test-writer/) | Does a separate agent write better tests than the agent that writes the code? | No. Its tests caught 53.0% of wrong builds against 58.0% (p = 0.009). | Test-writer removed. The code-writer writes the tests first. |
| [02-separate-test-reviewer](02-separate-test-reviewer/) | Does a separate test-reviewer find more weak tests than one reviewer with both jobs? | Yes. 85% of seeded test faults found against 68% (p = 0.0001). | Kept. |
| [03-held-back-tests](03-held-back-tests/) | Do tests hidden from the builder catch builds fitted to the visible ones? | No. 0 catches on 57 tasks. | Held-back tests removed. |
| [04-bare-prompt](04-bare-prompt/) | How does a two-sentence prompt compare with the plugin's instruction files? | About the same kill rate, 56.3%, with more wrong tests. | None on its own. |
| [05-pairing-ownership](05-pairing-ownership/) | Does pairing leave the person better able to explain and change what was built than delegating it to agents? | Proposed, not run. | — |
| [06-align-triggers](06-align-triggers/) | Does `align` load for vague and feature-level requests and stay out of small, clear tasks? | Yes, after a new description: 74 of 75 phrases right against 66. | New description shipped in 2.2.1. |

Experiments 1 to 4 ran on 2026-12-07 and 2026-12-08, on 60 real changes from SWE-bench Pro's ansible, openlibrary and qutebrowser tasks, with Sonnet at high effort as the agent under test and Opus writing answer keys and judging.

[harness/](harness/) holds the scripts, prompts and task list they share, and says how to set them up.

## Adding an experiment

* Give it the next number and a folder of its own.
* Write `SPEC.md` before the full run: the question, the arms, the exact prompts or where they are, the steps, what is measured, the one primary outcome, the analysis and the limits.
* Write `RESULTS.md` after: the primary outcome first, then the rest, the checks made, the limits and the decision with its date and who made it.
* Keep scripts and prompts in the repository. Keep large outputs out.
