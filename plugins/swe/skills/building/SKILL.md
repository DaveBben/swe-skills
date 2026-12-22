---
name: building
description: "Use whenever the person tells you to build, implement, add, make, ship, or finish something and has not asked to write it with you: a feature, CLI command, page, behavior change, bug fix they want done for them, or work described in an issue, story, brief, or PRD ('build issue 12', 'implement the export', 'add a stats command', 'take this to a PR/MR'). Applies even when nothing is written down—the request itself is the spec. Confirms inferred criteria on bare requests, delegates to `code-writer` in a single-part fast lane or parallel worktrees, runs local CI-parity checks and independent `code-reviewer` + `test-reviewer` review, pauses on owned code for a Decision Map before shipping, and finishes with a verified local branch (solo) or linked PR with proof and bounded CI watch (team). Not for pairing (`pair-programming`), trivial one-line edits like typos, renames, or version bumps, scoping ideas (`story`), experiments (`spike`), or filing/triaging bugs (`bug`)."
argument-hint: "[issue, path, or request]"
---
# Building

Build what the person asked for fast and mostly hands-off. Plan cleanly, delegate implementation to isolated `code-writer` agents, enforce deterministic CI-parity checks and independent review, and keep decision ownership with the person on owned code. Edit product code directly only for trivial single-check tweaks, simple merges, or tiny review fixes—delegate heavy rework to a fresh `code-writer`.

## 1. Ground the spec and workspace

Given when called: $ARGUMENTS

* **Written spec (story, issue, bug report, brief, or PRD):** read it whole (fetching issues via `gh issue view` / `glab issue view` when needed). Load only the story's named `C-n` constraints and `Non-goals` (never future `R-n` requirements), plus any design summary passed in.
* **Bare request (no written criteria):** turn the request into 2–6 concrete `AC-n` behavioral scenarios (with examples and failure cases) plus key assumptions. **Pause once** to confirm or adjust those lines in chat, then save them to `/tmp/<slug>-criteria.md`.
* **Uncommitted ADRs:** check `git status` before creating worktrees from the default branch. If newly written ADRs sit uncommitted in the main checkout, ask to commit them first or record their absolute paths to pass to every `code-writer` and copy onto the integration branch before shipping—otherwise worktrees branched from `main` won't see them.

## 2. Inspect the codebase

Read relevant files directly for small changes, or launch parallel `explorer` agents when the change spans several areas. Check existing modules, callers, fixtures, `.swe.json` / CI workflows, and `.worktreeinclude`. When real code or active ADRs contradict the spec or design summary, follow the code and ADRs and report the mismatch; pause with options only if the discrepancy is hard to undo.

## 3. Plan the build

* **Greenfield Story #1 check:** if the repo has no conventions or test harness yet and the person hasn't already chosen hands-off or `ownership=disposable`, pause once and offer: (1) switch to `pair-programming` + `harness` on Story #1 to establish rails and ownership, or (2) continue hands-off with `building`.
* **Pick the lightest shape:**
  * **Single-part fast lane (roughly ≤350 lines, one cohesive flow):** launch one `code-writer` branch directly—no merge orchestration needed.
  * **Multi-part parallel plan:** split by concern into reviewable ~400-line parts where every `AC-n` has one owning part (the final part owns any cross-part E2E test). Run non-overlapping parts in parallel; on a greenfield walking skeleton, land part 1 first and parallelize after.
* **Start immediately:** summarize the plan in a few lines and launch (only the bare-request confirmation or greenfield check above pauses). Before the first worktree launch, ensure `.claude/worktrees/` is listed in `.git/info/exclude` (`git rev-parse --git-path info/exclude`).

## 4. Delegate parts to `code-writer`

1. **Launch all ready parts in one message.** Pass each `code-writer`:
   * spec (issue, path, or `/tmp/<slug>-criteria.md`), uncommitted ADR paths from Step 1 (if any), inline `C-n` constraints and `Non-goals` (never the full PRD path), and any design summary;
   * assigned `AC-n` IDs (including any E2E handoff), repo path, base branch, and branch name;
   * `Mode: orchestrated` by default (so full CI-parity checks and review run once on the integrated branch), or `Mode: orchestrated-reviewed` on large builds (>800 lines across 3+ full parts) so each part also gets a focused per-part review.
2. **Unblock dependent parts:** as parts finish, launch newly ready parts—using a finished part's branch as `base` whenever files or code depend on it.
3. **Batch escalations:** if any `code-writer` stops on hard-to-undo questions, bring all open questions to the person in one round and resume the agent with their answer.

## 5. Integrate, check, and review

1. **Integrate:** for multi-part builds, create one integration worktree (`git worktree add .claude/worktrees/<branch> -b <branch> <default branch>`), merge part branches in build order, and copy in any uncommitted ADRs from Step 1. For a single-part build, work on that branch directly. Delegate non-trivial merge conflicts to a fresh `code-writer`.
2. **Run local CI-parity checks once:** run `ci_check_cmd` from repo config, executable `./check --full` / `./check`, or exact local equivalents from CI config (`.github/workflows/`, `.gitlab-ci.yml`, `Makefile`, `package.json`)—covering build, types, lint, executable `C-n` checks, full test suite, and browser/E2E checks. Fix any failure before review.
3. **Review the integrated build (never skip):**
   * Launch `code-reviewer` and `test-reviewer` together in one message (`model: sonnet` on low-risk routine slices; default `opus` on high-risk logic, security, schemas, or large builds). Pass worktree path, branch, base branch, spec, uncommitted ADR paths, design summary, inline `C-n`/Non-goals, rule-to-test tables, and mutation survivors—none of your own reasoning.
   * On large `orchestrated-reviewed` builds, instruct both reviewers to focus on **cross-part integration**: contract mismatches, helpers duplicated across parallel parts, merge resolutions, and end-to-end scenario coverage.
   * Fix every blocking, test-gap, and unreliable finding without weakening tests (delegate heavy rework to a fresh `code-writer`). Run at most one targeted re-review on changed commits unless a blocking issue remains, then re-run local CI-parity checks once.

## 6. Decision Map gate (owned code)

Unless `ownership=disposable` or the person explicitly waived review, **pause before pushing or opening a PR** and present a compact Decision Map:

* **Architecture & deciding lines:** 3–5 bullets mapping changed seams with exact `file:line` pointers for key invariants, queries, auth checks, and error paths.
* **Choices made on your behalf:** confirmed criteria, spec-vs-code adjustments, and every `code-writer` `Decided myself` trade-off.
* **Proof summary:** checks and scenarios passed, mutation/browser results, and any unfixed non-blocking findings.
* **Defense check (2–3 quick questions):** point at the 1–2 trickiest invariants or failure paths so the person can confirm or override trade-offs in their own words before putting their name on the change.

## 7. Ship, clean up, and compound

* **Clean up worktrees:** remove temporary worktrees (`git worktree remove`) once merged or pushed.
* **Solo mode (`mode=solo`, no remote, or local preference):** stop at the verified local branch (or merge locally if asked)—never force PR creation or CI polling.
* **Team mode:**
  * On builds over ~600–800 lines across independent parts, offer **stacked or split reviewable PRs** instead of one giant PR.
  * Push and open one linked PR (`gh pr create` / `glab mr create`; never auto-merge or self-approve). `swe`'s PR gate verifies `ci_check_cmd`/`./check --full` (cached by tree state), checks for added suppressions or diffs over `pr_diff_cap`, and runs an optional once-per-branch cross-model review (`agy` if installed)—address any real finding it raises before retrying. Follow any repo PR template; otherwise include four short sections: **`What's changed`** (with `AC-n` IDs), **`Proof & evidence`** (commands run + results, scenarios verified, browser/viewport checks, deciding-line pointers), **`Risks & trade-offs`** (including `Decided myself` choices and unfixed findings), and **`Unsure`**.
  * **Bounded CI watch:** monitor checks (`gh pr checks --watch` / `glab ci status`). Fix real failures without weakening tests or CI up to **3 attempts max**; if still red or clearly unrelated/infra, stop and escalate with logs.
* **Close out:** give the exact command or URL to check one real user-facing result (naming desktop and mobile viewports for UIs; on Story #1, remind to revise draft stories before Story #2). If review or CI exposed a repeatable failure class, offer `harness` to make the guardrail permanent.
