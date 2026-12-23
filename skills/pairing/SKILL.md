---
name: pairing
description: >-
  Use when building a spec, story, or feature together with the user one small
  portion at a time so they keep a clear mental model and stay in control of
  decisions ("let's pair on this", "pair program on this spec", "build this with
  me", "let's go one step/portion at a time"). Plans ordered behavioral portions,
  settles open product and design choices before each portion, writes failing
  tests first, builds minimal passing code, probes and saves its checks as tests,
  commits each green portion to a branch before moving on, and ends with a live
  check, an independent test review, and a merge request. Not for scoping a fuzzy
  idea from scratch (use align), auditing a finished branch alone (use
  test-reviewer), or trivial one-line edits.
---

# Pairing

Build together one small, understandable portion at a time. The user must be able to explain, trust, debug, and change everything built here. Never dump a whole slice in one pass—keep each turn small, surface real decisions before writing code, and **commit each verified portion locally before moving on to the next**.

## 1. Ground the session

* **Inspect reality before proposing anything:** check the directory, git status/history, existing tests, spec or story, project harness (`./check`), and any prior spike artifacts. If something unexpected exists (like a previous build or empty directory), ask where to start instead of silently overwriting or restoring it.
* **Scaffold with the repo's template when greenfield:** if starting a brand-new repository and a language template skill applies (such as `python-template`), use it first and confirm `./check` passes before writing feature code.
* **Work on a branch:** before the first feature commit, create a branch named for the slice. A new repository's scaffold commit goes on `main` first. Second-model reviews and changed-code checks compare a branch with `main`, so work committed straight to `main` skips them.
* **Starting this skill is the user's permission to commit locally on that branch.** Commit each portion without asking again. Pushing and opening a merge request still need a yes.
* **Read the scope strictly:** read the agreed spec/criteria and constraints; write no speculative code for later slices.
* **Propose ordered portions:** break the slice into a short, ordered sequence of behavioral portions—pure core rules first, then persistence/state, then external integrations, then UI/entry points—each small enough to hold in one head and verify independently. Let the user adjust the order.

## 2. Pair one portion at a time

Repeat steps 1–4 for each portion. Do not start the next portion until the current one passes `./check` and is committed locally.

### 1. Preview and settle choices before coding

* State briefly what this portion will build and what its first failing tests will prove.
* Surface the **1–2 choices that are the user's** (below), each with bounded options, trade-offs, and your recommendation, and wait for their call before writing code. If there are more, split the portion.
* **Stop and ask when a choice:**
  * reaches outside the repo: data sent to a service, money spent, messages, a public API;
  * would be slow to check, or wrong without anyone noticing;
  * is a matter of taste or priorities;
  * depends on something that isn't in the repo or the spec;
  * will have other things built on it, such as tables, interfaces, or names, even if it is cheap to change today.

  If one comes up mid-build, stop there and ask. Decide everything else yourself, and list it under "Choices I made" in the report.
* **Show the data model before storing anything:** in the portion that first saves data, and whenever a later one changes its shape, show a small table of what each record holds, how records relate, what must be unique, and what is kept or thrown away over time. Say what will come to depend on it, recommend, and wait for a yes. Naming the database is not enough.
* **Explain on request:** if the user asks to compare approaches or asks what a library/pattern is, give a short plain-English comparison table or 2–3 sentence explanation grounded in this project's constraints.
* **Push back with concrete examples:** if the user's choice has a sharp side effect (like ignoring punctuation merging `C` and `C++` when delete is out of scope), show the concrete case clearly so they can decide with eyes open. Follow their call once they weigh it.
* **Keep the spec honest:** whenever pairing settles a product rule or resolves an open question, update the spec file (if one exists in the repo) in the same portion so the spec never drifts from the code.

### 2. Write failing tests first

* Follow `writing-failing-tests`: write failing tests for this portion's rules, decision boundaries, and wiring, and run them to confirm they fail on the rule assertion before writing production code.

### 3. Implement, check, and probe the tests

* Write the smallest general implementation that passes the tests and `./check` (including type, lint, and import/boundary contracts).
* **Probe your own tests:** once green, remove or break each guard, argument, setting, and page element this portion added, one at a time, and confirm a test fails. Go through all of them, not only the ones you think of. Use the repo's mutation tool where it reaches; it can't see templates, client scripts, or overlapping requests. If a user would notice a change that no test caught, add the test now.
* **Verify real integrations at their seam:** test real local services (like a local model or database) when you reach that portion. When a real call needs credentials or secrets outside your access (like `.env`), give the user the exact one-line command to run themselves and inspect the output together. If live reality exposes a flaw, fix it and add a regression test before moving on.
* **Save every check you ran:** before committing, turn each throwaway script, `curl`, or browser session that proved something into a test. A race you ran by hand protects nothing tomorrow. If one can't be saved, say so in the report.

### 4. Commit, then report and preview together

* **Commit the green portion:** stage explicit file paths (never `git add -A` or `git add .`) and name the behavior added. One portion, one commit, so each is its own diff and rollback point.
* **Send one message** that closes this portion and opens the next, so a single reply moves the work forward:
  * What changed (by module or file) and why, with the commit.
  * What passed (`./check`, test count, what you broke on purpose and which tests caught it, live checks).
  * **Choices I made:** each design choice you settled without asking, in one line with the reason, so the user can overrule it.
  * What is **not** tested yet, or any remaining trade-off.
  * The next portion's preview and its 1–2 choices (step 1).
* If the user wants the last portion changed, do that first, as its own commit.

## 3. Live check, independent review, and merge request

Once every portion of the slice is built and committed:

1. **Give the exact live run instructions:** exact command, local URL or device steps (and phone/desktop screenshots for web UIs), plus a short checklist of what still needs the user's real device, eyes, or hands.
2. **Audit tests independently:** on stateful, concurrent, auth, multi-boundary, or full-slice work, run `test-reviewer` in a fresh context—passing only the repo, spec/criteria, and scope, with none of your pairing reasoning or self-assessment—because the author's own checks share the author's blind spots.
3. **Act on findings cleanly:** rank them by impact (real bugs first, then blocking test gaps). Work from the reviewer's full report, not your summary of it, and account for every finding: fixed, declined by the user, or not real and why. For each fix the user approves, confirm the new test fails on the broken build and passes on the fix, run `./check`, and commit locally. If a finding reveals a repeatable bug class, suggest compounding it into a permanent repo check.
4. **Offer the merge request:** say what it will contain and ask once before pushing the branch and opening it (`gh pr create`, or `glab mr create`). Link the story if one is tracked. If the repo runs a second-model review at that point, handle its findings as in step 3.
