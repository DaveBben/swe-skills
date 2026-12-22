---
name: start
description: "Manual front-door router (`/swe:start [goal]`): inspects the repository state and routes you to the right swe skill for starting a new project, adding a feature, fixing a bug, or checking what to do next."
argument-hint: "[optional goal, issue, or leave blank]"
disable-model-invocation: true
---
# Start

Front-door router for `swe`. Inspect the repository quickly, recommend the lightest skill that fits the person's goal and stakes, and hand off directly.

Given when called: $ARGUMENTS

## 1. Read repo state (fast, read-only)

Check in one quick pass:
* empty/new folder vs. existing git repo and current branch (`git status -sb`);
* repo config & harness (`.swe.json`, executable `./check`, `.claude/settings.json` hooks, `CLAUDE.md`);
* existing docs (`docs/prd/`, active ADRs already listed at session start).

## 2. If no goal was given

Report the repo state in 1–2 lines, then ask what they want to work on with a short menu:
* **New project:** multi-journey/team (`prd` → `story`) or small/solo (`story` + `harness`, or stack template like `python-template` first).
* **New feature / change:** fuzzy idea (`story`), design approach (`talk-it-through`), build together (`pair-programming`), or build hands-off (`building`).
* **Fix / investigate / harden / review:** `bug`, `spike`, `harness`, or `code-reviewer` + `test-reviewer`.

## 3. Route and hand off

Pick the lightest lane that fits `$ARGUMENTS` and the repo's `mode` / `ownership`:

* **Brand-new kept project:** if an installed stack template fits (such as `python-template` for a kept Python repo), offer scaffolding with it first; otherwise route to `prd` (multi-journey/team) or `story` (small/solo, making Story #1 the walking skeleton + `harness` setup).
* **Adding a feature to an existing repo:**
  * Idea or requirements still fuzzy → `story` (inline fast path for solo/small; tracker issue for teams).
  * Scope is clear, design or hard-to-undo choices are open → `talk-it-through` (captures `adr`s).
  * Ready to code on owned/risky seams → `pair-programming`.
  * Ready to build fast inside established rails (or disposable app) → `building`.
* **Other work:** bug → `bug`; unknown or clickable UI mock → `spike`; repo checks/hooks or compounding a failure → `harness`; reviewing a branch/PR or peer comments → `code-reviewer` + `test-reviewer`.

State the recommended skill in one line (with the main alternative when ownership or ceremony could go either way, such as `pair-programming` vs. `building`), and invoke it as soon as they confirm—or directly when `$ARGUMENTS` makes the lane unambiguous.
