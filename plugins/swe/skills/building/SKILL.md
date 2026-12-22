---
name: building
description: "Use whenever the person tells you to build, implement, add, make, ship or finish something and has not asked to write it with you: a feature, a command, a page, a change to how something works, a bug fix they want made for them, or anything written down in an issue, a story, a brief or a PRD, such as 'build issue 12', 'implement the export' or 'take this to a merge request'. That holds when nothing is written down: the request itself is then the spec. Plans the work (single-part fast lane or parallel worktrees), has code-writer agents build test-first against fast local checks, merges and runs local CI-parity checks, runs code-reviewer and test-reviewer on the merged build, pauses on owned code for a concise decision-defense check before pushing, and opens one merge request (or stacked PRs on large team builds, or stops at a verified local branch in solo mode). Not for building together interactively, which is the pair-programming skill; not for a trivial one-check edit like a typo or version bump, which you make yourself; not for agreeing what to build before building, which is the story skill; not for a spike; not for reporting or triaging a bug, which is the bug skill."
argument-hint: "[issue, path or request]"
---
# Building

The person asked you to build something fast and mostly hands-off. Plan cleanly, use isolated `code-writer` loops for parallel speed, enforce deterministic checks and independent review, and keep decision ownership with the person on owned code. Write code yourself only for trivial single-check changes, simple merges, or small review fixes (delegate heavy rework to a fresh `code-writer`).

## 1. Ground the spec and confirm inferred criteria

What the person gave: $ARGUMENTS

* **Written spec (story, issue, bug report, brief, PRD):** read it whole (fetch issues via `gh issue view`, `glab issue view`, etc.). Load active ADRs (listed by the session hook), only the story's named `C-n` constraints and `Non-goals` (never future `R-n` requirements), and this change's design summary if passed.
* **Bare request (no written criteria):** distill the implied rules into 2–6 numbered behavioral scenarios (`AC-1` onward, with concrete examples and failure cases) and key assumptions. **Pause once** to show those few lines in chat for a quick human yes/edit before spawning any worktrees, then write the confirmed criteria to `/tmp/<slug>-criteria.md`.
* **Uncommitted ADRs or design files:** check `git status` before creating worktrees from the default branch. If new ADRs exist uncommitted in the working tree, ask to commit them first or note their absolute paths to pass to `code-writer`s and copy onto the build branch before PR—otherwise worktrees branched from `main` silently miss them.

## 2. Read the code

Inspect a few files directly, or launch `explorer` agents in parallel when the change spans multiple areas. Check existing modules, callers, fixtures, `.swe.json` / CI workflows, and `.worktreeinclude`. If repo code contradicts the spec or design summary, follow actual repo code and ADRs in force and report it; pause with options only if the discrepancy is hard to undo.

## 3. Plan (single-part fast lane vs. parallel parts)

If the repo has no conventions or test harness yet (greenfield Story #1) and the person hasn't already chosen hands-off or `ownership=disposable`, pause once: (1) switch to `pair-programming` + `harness` on Story #1 to establish rails and ownership, or (2) proceed hands-off with `building` now.

Choose the lightest shape that fits:

* **Single-part fast lane (roughly ≤350 lines, one cohesive module/flow):** launch **one** `code-writer` on one branch directly—no multi-worktree merge orchestration needed.
* **Multi-part parallel plan:** split by concern (not line count) into reviewable ~400-line parts where every `AC-n` has one owning part (if a criterion spans parts, the final part owns its E2E test) and non-overlapping parts run in parallel. For uncoupled scaffolding on greenfield flows, land the walking skeleton as part 1 sequentially, then parallelize.

Tell the person the plan in a few lines and start immediately (except for the bare-request confirmation or greenfield pause above). Before the first worktree launch, ensure `.claude/worktrees/` is in `.git/info/exclude` (`git rev-parse --git-path info/exclude`).

## 4. Build the parts

1. **Launch every ready part in one message.** Pass each `code-writer`:
   * spec (issue, path, or `/tmp/<slug>-criteria.md`), absolute paths to active ADRs (including any newly created ones), inline `C-n` constraints and `Non-goals` (never the full PRD path), and this change's design summary if present;
   * owned `AC-n` IDs (and any E2E handoff), repo path, base branch, and branch name;
   * `Skip review: yes` by default so review runs once on the integrated build; omit `Skip review: yes` only on large builds (>800 lines across 3+ full parts) to keep per-part diffs readable.
2. **Inner loop stays fast:** each `code-writer` verifies red in its working tree, builds green, runs targeted/impacted tests plus fast checks (`fast_check_cmd`), and returns a clean committed branch without running redundant full CI suites on multi-part builds.
3. **As parts finish,** launch newly unblocked parts (taking a finished part's branch as base whenever they share files or depend on its code). If a `code-writer` stops on a hard-to-undo question, bring all open questions to the person in one round and resume it with the answer.

## 5. Integrate, check, and review (once—never skip merged review)

1. **Merge (multi-part builds):** create one temporary integration worktree (`git worktree add .claude/worktrees/<branch> -b <branch> <default branch>`), merge part branches in build order, and copy in any uncommitted new ADRs from Step 1. For a single-part fast lane, use that part's branch directly. If conflicts are complex, delegate resolution to a fresh `code-writer` rather than bloating coordinator context.
2. **Run local CI-parity checks once:** run `ci_check_cmd` from `.swe.json`, an executable `./check --full` / `./check` if the repo uses it, or exact local equivalents from `.github/workflows/`, `.gitlab-ci.yml`, `Makefile`, `package.json` (build, types, lint, executable `C-n` checks, full test suite, and browser/E2E checks). Fix failures before review. (If repo-local `PreToolUse` PR hooks already run `./check --full` and cache passing tree hashes, they skip re-running automatically on unchanged trees.)
3. **Review the integrated build (always, even on large builds):**
   * Launch `code-reviewer` and `test-reviewer` together in one message (use `model: sonnet` on low-risk routine slices; default `opus` on high-risk logic, security, schemas, or large builds). Pass worktree path, build branch, base branch, spec, ADRs, design summary, inline `C-n`/Non-goals, and each part's rule-to-test table and mutation survivors—nothing of your own reasoning.
   * On large builds where parts already ran per-part review, instruct both reviewers to focus specifically on **cross-part integration**: contract mismatches, duplicate helpers added across parallel parts, merge-conflict resolutions, and end-to-end scenario coverage.
   * Settle blocking, test-gap, and unreliable findings without weakening any test (delegate large rework to a fresh `code-writer`), run at most one targeted re-review on changed commits unless a blocking finding remains, and re-run local CI-parity checks once.

## 6. Ownership & decision-defense gate (owned code)

Unless `ownership=disposable` (or the person explicitly waived review), **pause before pushing or opening a PR** and present a compact **Decision Map**:

* **Architecture & deciding lines:** 3–5 bullets mapping changed seams and exact `file:line` pointers for key invariants, queries, auth checks, or error paths.
* **Choices made on your behalf:** inferred criteria, spec-vs-code adjustments, and every `code-writer` `Decided myself` trade-off.
* **Evidence summary:** checks/scenarios passed, mutation/browser results, and any unfixed non-blocking findings.
* **Defense check (2–3 quick questions):** highlight the 1–2 trickiest invariants or failure paths and ask whether to adjust any trade-off or confirm ready to ship (encouraging the person to confirm the behavior/trade-off in their own words before putting their name on the PR).

## 7. Ship, clean up, and compound

* **Clean up temporary worktrees** (`git worktree remove`) once merged/pushed so `.claude/worktrees/` stays tidy.
* **Solo mode (`mode=solo`, no remote, or user prefers local):** stop at the verified local branch (or merge locally if requested)—do not force PR creation or CI watching.
* **Team mode:**
  * For builds over ~600–800 lines across independent parts, offer **stacked / split reviewable PRs** instead of one massive PR.
  * Push and open the PR (`gh pr create` / `glab mr create`, linked to the issue; never auto-merge or self-approve). Respect any repo PR template; otherwise include four concise sections: **`What's changed`** (with `AC-n` IDs), **`Proof & evidence`** (commands run + results, scenarios verified, UI screenshots/viewport checks, and deciding-line pointers for reviewers), **`Risks & trade-offs`** (including `Decided myself` choices and unfixed findings), and **`Unsure`**.
  * **Bounded CI watch:** watch pipeline checks (`gh pr checks --watch` / `glab ci status`). If red, fix the behaviour (never weakening tests or CI) up to **3 attempts max**; if still failing or confirmed unrelated (fails on default branch or clear infra error), stop and escalate to the person with logs.
* **Live verification & compound learning:** end with the exact command or preview URL to verify one real user-facing result (naming desktop/mobile viewports for UIs; on Story #1, remind to revise draft stories before Story #2). If reviewers or CI caught a repeatable mistake class, offer `harness` to add a permanent guardrail.
