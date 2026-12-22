---
name: pair-programming
description: "Use when the person wants to build code together with you, steering key seams and invariants rather than handing the whole change off: they ask to pair, to build or code something with you, to go one seam or test at a time, to drive while you navigate, or to stay close enough that they own every decision, such as 'let's pair on this', 'build this with me' or 'let's build it one step at a time'. Keep following it once pairing has started, for each next seam they name, such as a class, a function, a handler, a refactor or a test, and for checking the story's constraints or opening its merge request. Takes the story or PRD to pair on. Uses risk-tiered human-steered loops: fast autonomous red-green loops on routine plumbing, human-generated invariants and deciding logic on risky seams, pushback before writing poor engineering, and stakes-gated review before finishing. Not for hands-off building, which is the building skill; not for deciding what to build or why, which is the story skill; not for weighing an approach before it is chosen, which is the talk-it-through skill; not for reporting or triaging a bug, which is the bug skill; not for a spike."
argument-hint: "[story issue, or story or PRD path]"
---
# Pair programming

The person must be able to explain, defend, change and debug what gets built without you. Take advantage of fast agent execution on routine plumbing while keeping active human generation on the risky seams that define the system.

## Context

Given when this skill was called: $ARGUMENTS

* **Read the story or PRD in full first:** fetch issues via the tracker CLI (such as `gh issue view`), or read the file path. For a story, read only its named `C-n` constraints and `Non-goals`—ignore future `R-n` requirements and add no speculative code for later stories.
* **Load this change's design summary (if passed):** current repo code and ADRs in force always override stale prose.
* **With nothing given:** ask whether we're pairing on an issue, a file or a small standalone change.

## Risk-tiered human-steered loops

Start from the agreed approach (if non-trivial seams or hard-to-undo choices are open, offer `talk-it-through` first). Propose a short ordered sequence of seams and classify each seam by risk so the person can adjust:

* **Tight / risky seams (active human generation):** core domain invariants, state transitions, DB transactions or locks, auth boundaries, external contracts and error recovery.
  1. **Human generates first:** before writing code, ask the person to state (or sketch/pseudocode) the key invariant, concrete test cases (happy path, edge, and post-failure state), or core deciding logic—don't just hand them a finished draft to rubber-stamp.
  2. **Red -> Green -> Refactor:** write the failing test, run the targeted test and show the failure; write the least code to pass, refactor if needed, and run targeted tests + fast lint/type checks.
  3. **Inspect deciding lines:** show the actual deciding lines (SQL query, transaction boundary, auth check, state guard) with `file:line` and explain why the invariant and post-failure state hold.
* **Routine / low-risk seams (fast autonomous loop):** scaffolding, boilerplate config, standard CRUD wiring, or UI styling matching established repo patterns.
  * Run the entire seam's red -> green -> refactor -> fast local check loop autonomously in one pass, then present a concise summary (`file:line`, scenarios covered, checks passed) and ask whether to commit or adjust.

Follow [references/verification.md](references/verification.md) for all test design, determinism, real local dependency, browser E2E, and post-failure state rules. Never weaken a test to make code pass—if a test is wrong, stop and say why.

## Navigate

* **Soft pushback before writing:** flag needless coupling, leaky abstractions, duplicated logic, missing boundary error handling or over-mocked tests with a better option, then follow what the person decides.
* **Hard stops:** for a correctness bug, security/privacy hole, data loss or a broken `C-n` constraint, stop and require an explicit yes before writing—never treat silence as consent.
* **One point at a time, most serious first.** Leave clean code alone; build nothing for an unstated need.
* **Let reality win:** run the real thing early; if coding exposes a cleaner seam or wrong assumption in the story or design summary, stop and flag it so the person updates the criteria instead of obeying stale prose.

## Finish the story

1. **Full local verification:** run the repo's CI-parity check command (`ci_check_cmd` or full suite + lint + types + executable `C-n` checks) and verify any remaining `C-n` via [references/verification.md](references/verification.md).
2. **Live app check before review:** give the launch command (and mobile viewport check for web UIs) so the person clicks through and catches UX tweaks before spending review time.
3. **Optional decision-defense check (complex owned code):** before shipping a non-trivial owned story, offer a 60-second explain-back check covering the component flow, data writers, failure behavior, and likeliest bug spot so the person is ready to defend it unassisted.
4. **Stakes-gated review:** on risky, complex, or team changes (or whenever asked), launch `code-reviewer` and `test-reviewer` together in one message (pass `model: sonnet` on low-risk slices; default `opus` on critical seams), passing only repo, branch, base branch, story/context, ADRs, design summary and `C-n`—nothing from pairing reasoning. Skip by default on small solo tweaks. Let the person decide what to fix; never weaken a test.
5. **Compound & ship:**
   * If a tricky bug or review finding exposed a repeatable mistake, offer `harness` to turn it into a permanent lint rule, fitness test, fixture, or one-line `CLAUDE.md` rule.
   * **Solo mode (`mode=solo` or no remote):** stop at a clean verified branch/commit unless the person asks for a PR.
   * **Team mode:** open one linked PR with a concise proof summary (checks run, scenarios proven, deciding-line pointers) and merge on green.
   * **Story #1 walking skeleton:** remind the person to try it live, lock in `.swe.json` / harness checks via `harness`, and revise draft stories before Story #2 (noting repeatable slices can shift to `building`).
