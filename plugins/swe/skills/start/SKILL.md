---
name: start
description: "Manual front-door router (`/swe:start [goal]`): inspects the repository state and routes you to the lightest swe skill that fits your goal, repo mode, and stakes."
argument-hint: "[optional goal, issue, or leave blank]"
disable-model-invocation: true
---
# Start

Front-door router for `swe`. Inspect the repository quickly, recommend the lightest skill that fits the person's goal and stakes, and hand off directly.

Given when called: $ARGUMENTS

## 1. Check repository state (fast, read-only)

Inspect in one quick pass:
* Empty/new folder vs. existing git repo and current branch (`git status -sb`).
* Repo config and checks (`.swe.json`, executable `./check`, `.claude/settings.json` hooks, `CLAUDE.md`).
* Existing product docs (`docs/prd/`, plus active ADRs already shown at session start).

## 2. Match goal to the lightest lane

Use the repo's `mode` (`solo` / `team`) and `ownership` (`owned` / `disposable`) to pick the right entry point:

* **Brand-new kept project:** route multi-journey or team products to `prd` → `story`, and small/solo apps straight to `story` (Story #1 walking skeleton), pairing with `harness` to bootstrap language tooling (`Python`, `TypeScript`, `Rust`, `Java`, `Swift`, `C`) and `./check` from commit 1.
* **New feature or change on an existing repo:**
  * Fuzzy idea or unconfirmed requirements → `story`
  * Scope is clear, design or hard-to-undo trade-offs are open → `talk-it-through`
  * Ready to code together on owned/risky seams → `pair-programming`
  * Ready to build fast inside established rails (or on a disposable app) → `building`
* **Other work:**
  * Bug to fix, file, or triage → `bug`
  * Unknown settled only by running code, or a clickable UI mock → `spike`
  * Setting up checks, `.swe.json`, or compounding a recurring failure → `harness`
  * Reviewing a branch, PR, or peer comments → `code-reviewer` + `test-reviewer`

## 3. Present or hand off

* **If no goal was given:** report the repo state in 1–2 lines, show the short lane menu above, and ask what they want to work on.
* **If a goal was given:** if the lane is unambiguous, invoke it directly; otherwise state your recommended skill in one line (plus the main alternative when ownership or ceremony could go either way, such as `pair-programming` vs. `building`) and invoke it on their yes.
