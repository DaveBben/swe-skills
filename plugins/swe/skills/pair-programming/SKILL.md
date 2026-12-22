---
name: pair-programming
description: "Use when the person wants to write code together with you—steering key seams and invariants rather than handing the whole change off ('let's pair on this', 'build this with me', 'code this side by side', 'let's go one step/seam/test at a time', 'I'll drive and you navigate', 'you type and I'll call the shots'). Stay in this skill for each next seam they name (function, handler, refactor, test) through constraint verification and PR creation. Uses risk-tiered loops (human-generated invariants and logic on risky seams, fast autonomous loops on routine plumbing), principled pushback, and stakes-gated review. Not for hands-off building (`building`), scoping requirements (`story`), upfront architecture critique (`talk-it-through`), bug triage/filing (`bug`), or experiments (`spike`)."
argument-hint: "[story issue, or story or PRD path]"
---
# Pair programming

The person must be able to explain, defend, change, and debug everything built here without you. Use fast autonomous loops on routine plumbing while keeping active human generation on the risky seams that define the system.

## 1. Ground the session

Given when called: $ARGUMENTS

* **Read the scope first:** read the full story or PRD (fetching tracker issues via `gh issue view` / `glab issue view` when given an issue). For a story, read only its named `C-n` constraints and `Non-goals`—ignore future `R-n` requirements and write no speculative code for later stories.
* **Load context:** read any passed design summary, relevant code, and active ADRs. If nothing was passed, ask whether we are pairing on an issue, a file, or a small standalone change.
* **Check design readiness:** if non-trivial seams or hard-to-undo choices are still open, offer `talk-it-through` first.

## 2. Plan seams by risk and steer each loop

Propose a short ordered list of seams and tag each by risk so the person can adjust before coding starts. Follow [references/verification.md](references/verification.md) for all test design, determinism, real local dependency, browser E2E, and post-failure state rules.

### Risky or core seams (human generates first)
Use for core domain invariants, state transitions, DB transactions/locks, auth boundaries, external contracts, and error recovery:

1. **Human generates first:** before writing code, ask the person to state or sketch the key invariant, concrete test cases (happy path, edge, and post-failure state), or deciding logic—don't hand them a finished draft to rubber-stamp.
2. **Red → Green → Refactor:** write the failing test, run it and show the rule failure; write the least code to pass, refactor if needed, and run targeted tests plus fast lint/type checks.
3. **Inspect deciding lines:** point to the actual deciding lines (SQL query, transaction boundary, auth check, state guard) with `file:line` and verify why the invariant and post-failure state hold.

### Routine or low-risk seams (fast autonomous loop)
Use for scaffolding, boilerplate config, standard CRUD wiring, or UI styling matching existing repo patterns:

* Run red → green → refactor → fast local checks autonomously in one pass, then report a short summary (`file:line`, scenarios covered, checks passed) and ask whether to commit or adjust.

### How to navigate while pairing

* **Soft pushback before writing:** flag needless coupling, leaky abstractions, duplicated helpers, missing boundary error handling, or over-mocked tests with a cleaner option—then follow the person's call.
* **Hard stops:** for a correctness bug, security/privacy hole, data loss, or broken `C-n` constraint, stop and require an explicit yes before writing—never treat silence as consent.
* **Stay focused:** raise one point at a time, most serious first; leave clean code alone; never weaken a test to make code pass (if a test contradicts the rule, stop and say why).
* **Let live reality win:** run the real app early; if coding exposes a cleaner seam or wrong assumption in the story, stop so the person updates the criteria instead of obeying stale prose.

## 3. Verify, review, and finish

1. **Full local verification:** run local CI-parity checks (`ci_check_cmd`, or full test suite + lint + types + executable `C-n` checks) and verify remaining `C-n` rules via [references/verification.md](references/verification.md).
2. **Live check before review:** give the exact launch command (and mobile viewport check for web UIs) so the person tries the live behavior before spending review cycles.
3. **Optional explain-back (complex owned code):** offer a quick 60-second explain-back covering flow, data writers, failure paths, and the likeliest bug spot so the person can defend the code unassisted.
4. **Stakes-gated review:** on risky, complex, or team changes (or whenever asked), launch `code-reviewer` and `test-reviewer` together in one message (`model: sonnet` on low-risk slices; default `opus` on critical seams). Pass only repo, branch, base branch, story/context, uncommitted ADR paths (if any), design summary, and `C-n`—none of your pairing reasoning. Skip by default on small solo tweaks. Let the person choose what to fix without weakening tests.
5. **Ship and compound:**
   * If a tricky bug or review finding exposed a repeatable mistake class, offer `harness` to make the guardrail permanent.
   * **Solo mode (`mode=solo` or no remote):** stop at the verified local branch unless they ask for a PR.
   * **Team mode:** open one linked PR with a concise proof summary (checks run, scenarios proven, deciding-line pointers) and merge on green.
   * **Story #1 walking skeleton:** remind them to run `harness` if checks aren't configured yet and revise draft stories after trying the live app (noting repeatable later slices can move to `building`).
