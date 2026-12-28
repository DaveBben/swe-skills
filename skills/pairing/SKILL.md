---
name: pairing
description: >-
  Use when building an agreed story or feature together with the user, one
  small portion at a time, so they stay in control and can explain the result
  ("let's pair on this", "pair program on this story", "build this with me", "let's
  go one step/portion at a time"). Settles choices with the user, writes failing
  tests first, and commits each portion before starting the next. Not for scoping
  a fuzzy idea (use align), reviewing a finished branch (use code-reviewer or
  test-reviewer), or trivial one-line edits.
---

# Pairing

Build an agreed story with the user one small portion at a time, so they can explain, debug, and change everything in it. Never build a whole slice in one pass.

## 1. Set up

* **Look before proposing anything:** read the story and its constraints, the code, git status and history, the tests, `./check`, and any spike notes. If something unexpected is there, such as an earlier build, ask where to start instead of overwriting or restoring it.
* **New repository:** if a template skill fits the language (such as `python-template`), create the project with it and get `./check` passing first. That scaffold commit goes on `main`.
* **Work on a branch** named for the slice. Second-model reviews and changed-code checks compare a branch with `main`, so work committed straight to `main` skips them.
* **Commit without asking:** starting this skill is the user's permission to commit locally on that branch. Pushing and opening a merge request still need a yes.
* **Propose the portions in order:** usually core rules, then saved state, then outside services, then screens or entry points. Each must be small enough to hold in one head and check on its own. Leave out anything a later slice covers, and let the user change the order.

## 2. Build each portion

Finish steps a–d for one portion before starting the next.

### a. Settle the choices

* Say in a few lines what this portion builds and what its first failing tests will prove.
* **Stop and ask when a choice:**
  * reaches outside the repo: data sent to a service, money spent, messages, a public API;
  * would be slow to check, or wrong without anyone noticing;
  * is a matter of taste or priorities;
  * depends on something that isn't in the repo or the story;
  * will have other things built on it, such as tables, interfaces, or names, even if it is cheap to change today.

  Give the options, what each would change, and your recommendation, and wait for the answer before writing code. Ask one or two per portion, and split the portion if there are more. If one comes up mid-build, stop there and ask. Decide everything else yourself, and list it in the report.
* **Show the data model before storing anything:** in the portion that first saves data, and whenever a later one changes its shape, show a small table of what each record holds, how records relate, what must be unique, and what is kept or thrown away over time. Say what will come to depend on it, recommend, and wait for a yes. Naming the database is not enough.
* **Push back with a concrete case** when the user's choice has a side effect they may not see. Then follow their call.
* **Explain when asked:** compare approaches or introduce a library in a short table or 2–3 plain sentences tied to this project.
* **Keep the story current:** when a product rule is settled, update the story in the same portion. The final reviews see only the story.

### b. Write failing tests

Load the `writing-failing-tests` skill and follow its steps 1–4 for this portion's rules, edges, and wiring.

### c. Build and check

* Write the smallest general code that passes the tests and `./check`.
* **Try real services when you reach them,** such as a local model or database. When a call needs credentials you can't reach, give the user the exact command to run and read the output together. Turn any flaw it shows into a test.
* **Finish `writing-failing-tests` step 5 before committing:** check that the tests notice a wrong build, and save every check you ran. If a check can't be saved, say so in the report.

### d. Commit and report

* Commit the portion with explicit file paths and a message naming the behavior added. One portion, one commit.
* Send one message that closes this portion and opens the next:
  * What changed and why, by file, with the commit.
  * What passed: `./check`, the test count, what the mutation check found, and any live check.
  * **Choices I made:** each design choice you settled without asking, in one line with the reason, so the user can overrule it.
  * What is **not** tested, and any trade-off left.
  * The next portion's preview and choices (step a).
* If the user wants the last portion changed, do that first, as its own commit.

## 3. Finish the slice

1. **Hand over a live check:** the exact command, the URL or device steps, desktop and phone screenshots for a web UI, and a short list of what needs the user's own device or eyes.
2. **Offer the merge request:** say what it will contain, and that two reviews run first and take a while. Ask once. That yes covers the reviews, the push, and opening it.
3. **Run the reviews, once per merge request:** launch `code-reviewer` and `test-reviewer` together, each in a fresh context. They are slow, so never run them on a single portion. Give each only the repository path, the branch, its base, and the story, by file path or issue link, or word for word if it is only in chat. Start new agents, never a fork or copy of this conversation, and add no summary, reasoning, or list of what you checked. They must judge the work by its acceptance criteria, not by your account of it.
4. **Work from the full reports,** not your summary of them, with real bugs first and test gaps second. Account for every finding: fixed, declined by the user, or not real and why. For each fix the user approves, see its test fail on the broken build and pass on the fix, run `./check`, and commit. If the same kind of bug could come back, suggest a permanent check for it.
5. **Push the branch and open the merge request** (`gh pr create` or `glab mr create`), and link the story if one is tracked. If the repo runs a second-model review at that point, handle its findings as in item 4.
