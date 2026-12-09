# Experiment 4: a bare prompt against the plugin's agents

Asked for by the person on 2026-12-08, after experiments 1 to 3 were read. It is not part of the analysis fixed in advance, so its comparisons are leads. Read [the shared harness](../harness/README.md) and [experiment 1's spec](../01-separate-test-writer/SPEC.md) first.

## Question

How much do the plugin's long instruction files add? Give Sonnet only the task's text and a two-sentence prompt, and compare its tests with those of experiment 1's two arms.

## Arm

One Sonnet agent per task, at high effort, with none of the plugin's instruction files.

* **Launched with the Agent tool,** as `general-purpose`, with `model: sonnet` and `effort: high`. Agents launched by the Workflow tool cannot launch subagents, and this prompt asks for one. A probe with the Workflow tool showed the agents reviewing their own work instead.
* **Effort is set to high** because the Agent tool's default was medium, and experiment 1's arms ran at high.
* **15 at a time,** in 4 batches.

`python3 exp.py prepbare <task>` writes, per task:

* `runs/<task>/bare/repo`: the code at the commit before the fix, with one commit;
* `runs/<task>/bare/task.md`: the dataset's text as it comes: the problem statement, then `Requirements:` and the requirements, then `Interface:` and the interface.

"Raw interfaces" in the person's request was read as that whole text, the same information experiment 1's arms got as a brief.

## The prompt

The first paragraph is the person's wording, unchanged. The rest says only where things are and how to run tests.

```text
Write failing tests for the interface that are not circular nor weak and confirm they fail and are the best test for this interface with why. Then writing the minimum code to make the test pass and launch a subagent to review for security, correctness and readability

The interface: /tmp/swe-exp/runs/<task>/bare/task.md
The code: /tmp/swe-exp/runs/<task>/bare/repo

Run tests with `python3 /tmp/swe-exp/exp.py test <task> /tmp/swe-exp/runs/<task>/bare/repo <test files>`. It runs the repository's own test script, pytest underneath, in a container on the working tree, and prints the output. The host cannot run this code any other way. A new test file goes beside the existing tests for the code it covers, named `test_*.py`. Run the test files you touch, never the whole suite.

No network: do not look this change up, and do not use what you may remember of how the project made it. Stay inside those two paths, and read nothing else under /tmp/swe-exp. You cannot ask anyone anything.
```

## Run

1. `python3 exp.py prepbare <the 60 ids>`.
2. Launch one agent per task with the prompt above.
3. Wait until each agent and the reviewer it launched have finished. An agent often reports once, then again when its reviewer returns. Some loop on their own wait timer and send the same report again: stop those once their reviewer has finished.
4. Score: `python3 exp.py score1 <task> bare`, which writes `keys/<task>/score-bare.json`. The agent is not asked to commit, so the working tree is scored.
5. If an agent edited its tree after scoring began, score that task again.
6. `analyze.py` prints a section "Bare prompt against the plugin arms".

## What is measured

The same measures as experiment 1, on the same 5 wrong builds per task: kill rate, the share of tests valid, the number of tests, lines of code changed, and whether the finished code passes the reference tests. Each is paired by task against the separate arm and against the same arm. A bare run that added no test would score a kill rate of 0.

## Limits

* **The bare arm had a review-and-fix round.** Experiment 1's arms stopped before review. This favours the bare arm.
* **The plugin was installed in the session,** so an agent could pick the plugin's own `swe:code-reviewer` as its reviewer.
* **The reviewer ran on the session's default for subagents,** which the prompt does not fix.
* **No red commit is asked for,** so whether tests changed after they first failed cannot be checked.
* **Added after the results of experiments 1 to 3 were known.**
* **One run per task.**
