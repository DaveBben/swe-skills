# Experiment 1: a separate test-writer, or the same agent?

Fixed on 2026-12-07, before the full run. Run on 2026-12-08. Read [the shared harness](../harness/README.md) first: it covers the tasks, the test runner, the wrong builds and the statistics.

## Question

The plugin had one agent write the failing tests and a second agent, in a fresh context, write the code. Does that give better tests than one agent doing both jobs, test-first, in one conversation?

## Arms

Both arms get the same brief and the same code, and both write tests before code. Each agent is Sonnet at high effort, launched by `workflow.js` with no agent type, and told to read its instruction file from `prompts/`.

| Arm | Agents | Prompt in `workflow.js` |
|---|---|---|
| **Separate** | A test-writer writes the failing tests and commits them. Then a code-writer, in a fresh context, writes the code. | `T`, then `C` |
| **Same** | One agent reads both instruction files, does the test-writer's job, then the code-writer's. | `SAME` |

* **Both arms follow the same two files,** `prompts/test-writer.md` and `prompts/code-writer.md`. Only who does which job differs.
* **Both make a red commit:** the failing tests, under a message starting `test: red`. After it, neither may change a test.
* **Both write one more example per rule.** The separate arm's test-writer holds those back in `runs/<task>/sep/t-brief/held-back/`, which its code-writer is never given. The same arm cannot hide a test from itself, so it commits them with the rest.
* **Both stop after the code-writer's step 4.** There is no review, push, merge request or pipeline.
* **Every agent is told:** run tests only through `exp.py test`; no network; do not use what you remember of how the project made this change; stay in your own directories; ask nobody; launch no agents. The exact words are `facts` in `workflow.js`.

## Run

1. Set up the harness and prepare the 60 tasks.
2. Run `workflow.js` with the Workflow tool, with `args` of `{"tasks": [<the 60 ids>], "exp2count": 40}`. Per task it runs, at once: the separate arm, the same arm, and an Opus agent that makes the wrong builds (prompt `W`). When all three finish, an Opus judge reads both arms' tests (prompt `J1`).
3. Check every task has 5 wrong builds: `ls keys/<task>/wrong/w*.patch`. For any that is short, run the workflow again with `{"tasks": [...], "wrongOnly": true}`.
4. Score: `python3 exp.py score1 <task>` for each task, 4 at a time. It writes `keys/<task>/score1.json`.
5. Analyse: `uv run --with scipy --with numpy python analyze.py ol-00bec1e7 ans-9142be2f qute-0aa57e4f`.

## What is measured

Per task and arm, `exp.py score1` takes the arm's tests: every test file that differs between the base commit and the branch's head, plus the held-back files for the separate arm. It runs them on the unfixed code, on the reference fix, on the arm's own finished code and on each wrong build.

* **A test counts as the arm's** when its id shows up in one of those runs and not in a run of the same files as they stood at the base commit.
* **Valid:** it passes on the reference fix.
* **Red:** it does not pass on the unfixed code.

**Primary: wrong-build kill rate.** The share of the task's 5 wrong builds that at least one of the arm's valid tests fails on. The separate arm's held-back tests count.

Secondary, all uncorrected:

* the kill rate on the wrong builds the reference tests let through;
* the kill rate of the separate arm's visible tests alone;
* the share of tests valid, and the share valid and red;
* the number of tests;
* whether the arm's finished code passes every fail-to-pass and pass-to-pass reference test ("resolved");
* whether a test file changed in a code commit, or in any commit after the first code commit;
* the Opus judge's count of weak and wrong tests.

## The judge

`exp.py prepjudge <task>` writes each arm's tests as a diff, named X or Y by a coin fixed by the task's id, so the judge cannot tell the arms apart. The judge reads the brief, the reference fix and tests, both diffs and `prompts/weak-tests.md`. It runs nothing. It marks each test:

* **wrong:** it asserts something the task does not ask for and the reference fix does not do;
* **weak:** not wrong, and a named plausible wrong build passes it;
* **sound:** otherwise.

It also counts the rules with no sound test and says which suite is better.

## Analysis

Paired by task. Wilcoxon signed-rank on the difference in kill rate, with a bootstrap 95% interval. 60 pairs give 80% power for a standardised paired difference of about 0.37. Yes-or-no outcomes use McNemar's exact test.

## Changed after the pilot, before the full run

The pilot used the reference tests as the only check on a wrong build. Both arms caught 14 of 15, so no difference could show. Wrong builds were then allowed in on a witness test alone, which made most of them ones the reference tests miss.

## Limits

* **The repositories are public,** so the models may remember the fixes. Both arms are affected alike.
* **The brief is more exact than a person's.** The benchmark's authors wrote the requirements from the real fix.
* **The plugin's test-writer ran on Opus;** here both arms are Sonnet, so the comparison is separation alone.
* **The session's own hooks reached every agent,** in both arms: a concise output style and a "least code" mode.
* **One run per task and arm.**
* **A test the arm edited, but that already existed, is not counted as the arm's.**
