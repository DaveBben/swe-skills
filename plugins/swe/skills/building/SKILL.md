---
name: building
description: "Use whenever the person tells you to build, implement, add, make, ship or finish something and has not asked to write it with you: a feature, a command, a page, a change to how something works, a bug fix they want made for them, or anything written down in an issue, a story, a brief or a PRD, such as 'build issue 12', 'implement the export' or 'take this to a merge request'. That holds when nothing is written down: the request itself is then the spec. Keeps the person hands-off: plans the work as parts, has code-writer agents build the parts test first, merges them, has the code-reviewer and test-reviewer check the merged change (or each part on large builds), opens one merge request and takes its pipeline to green, and reports every choice made on their behalf at the end. Not for building it together one step at a time, which is the pair-programming skill; not for a change one check proves done, such as a rename, a version bump or a typo, which you make yourself; not for agreeing what to build before anyone builds it, which is the story skill; not for a spike; not for reporting or triaging a bug, which is the bug skill."
argument-hint: "[issue, path or request]"
---
# Building

The person has told you to build something, and is leaving it to you. You plan the work and hand each part to a `code-writer` agent; write code yourself only for trivial single-check changes that do not justify a part, and to merge the parts, settle merged-branch review findings and turn the merge request's pipeline green. Stop for the person only where this skill says so.

## The spec

What the person gave when this skill was called: $ARGUMENTS

* **The spec is what the person pointed to,** there or in their request: a story's issue or file, a bug report, a brief or a PRD. Read it whole. Fetch an issue with the tracker's command line tool, such as `gh issue view`.
* **With nothing written down, the person's request is the spec.** Write the rules it implies as numbered criteria, `AC-1` onward (with concrete examples where helpful), to a file outside the repository such as `/tmp/<slug>-criteria.md`, and give each `code-writer` its path. Pick the reading a careful engineer would expect, and list each rule in your report, so the person sees what was decided for them.
* **Read what binds it, where present:** the ADRs in force (which the session hook lists), only the PRD constraints (`C-n`) the story names plus PRD `Non-goals` (extracted from `docs/prd/` or wherever the story points—ignore unrelated future `R-n` requirements and add no speculative scaffolding for later stories), and this change's design note from `talk-it-through` (when passed, holding the agreed modules, data flow, failure handling, rollout notes and test boundaries; ignore older design notes in `docs/designs/`, as current repository code and ADRs in force take precedence).

## Read the code

1. **Read how the code stands today.** Read a few files directly; when the spec spans multiple areas or more than a few files, launch `explorer` agents in one message, one per area. Check:
   * whether the files, modules, tables and interfaces the spec names are as it describes them, and what has changed near them;
   * which files each criterion will touch, tests and fixtures included;
   * how the tests and checks are run.
2. **Where the code contradicts the spec or design note,** such as a module that is gone or a table that already exists, follow the actual repository code and ADRs in force, do what a careful engineer would and put it in your report. When that choice would be hard to undo, such as dropping data or changing a public interface, ask the person first, as one decision with its options, and wait.

## Plan the parts

If the repository has no established conventions or test harness yet (a greenfield walking skeleton) and the person has not already said to build hands-off or that the app is disposable, pause once with two choices: (1) switch to `pair-programming` on Story #1 to set conventions and build ownership before using `building` on later slices, or (2) proceed hands-off with `building` now (for example, on a disposable short-lived app). Once confirmed—or on any repo with established rails—don't pause again before building.

A part is one branch, built by one `code-writer`: the criteria it builds, every file it will touch, and the parts it needs built first. List the files in full: tests, fixtures, and files many changes share, such as a lockfile, a migration's number, a registry of routes or commands, or CI configuration. Parts with no file in common and no need of each other are built at the same time. Plan within these limits:

* each criterion has one owning part (when a criterion spans layers built across parts, the final part owns its end-to-end test and earlier parts note that handoff);
* each part is one natural grouping: changes to the same module, layer or flow go together, so a reviewer reads it without switching context. Split by concern, not by line count;
* where a split could go either way, choose the one that keeps parts' files apart, so more of them run at once;
* aim for parts a reviewer can read in one sitting, about 400 changed lines with tests;
* each part passes the repository's checks on its own;
* across repositories, the receiving side comes first;
* when the code does not yet connect the components the spec crosses, build the walking skeleton first as one sequential thin part (don't force parallel worktrees onto coupled scaffolding), and parallelize later parts once it lands.

Tell the person the plan in a few lines: each part, its criteria, and which parts run at once. Then start—don't wait for a go-ahead (except for the one-time greenfield pause above).

## Where the work happens

Each `code-writer` runs in a git worktree of its own, which Claude Code makes for it, so several build at once and the person's checkout is never touched. Give each one its base as a branch name: the default branch, or the branch of an earlier part it builds on. Before the first launch, add `.claude/worktrees/` to the repository's `info/exclude` file (`git rev-parse --git-path info/exclude`) unless it is there, so the worktrees stay out of the person's `git status`.

## Build each part

1. **Start every part that is ready, all in one message.** A part is ready when every part it needs is done and no part being built touches any of its files. Launch one `code-writer` per part and pass:
   * the spec (issue, path, or request quoted in full) and, for a bare request, the criteria file path;
   * the paths of the ADRs in force, the named PRD constraints (`C-n`) and `Non-goals` quoted inline (do not pass the full PRD path, so future `R-n` requirements stay out of the `code-writer`'s context), and this change's design note from `talk-it-through` (when present);
   * the criterion IDs this part owns (such as `AC-3` to `AC-7`) and any test of theirs that a later part owns;
   * the repository's path, the base branch, and a branch name;
   * `Skip review: yes` by default (you review the merged build once below). Omit `Skip review: yes` only when the planned build exceeds roughly 800 changed lines across 3 or more full parts, where per-part review keeps each review sitting readable.
2. **Each `code-writer` builds its part in its worktree:** failing tests first, then the code, then fast mechanical checks (and its own review only when per-part review was kept). It stops with its branch committed and not pushed.
3. **Whenever one finishes, start every part that is now ready.** A part that waited because it shares a file with a finished part takes that part's branch as its base, so their merge requests don't conflict; so does a part that needs an earlier part's code. Otherwise the base is the default branch.
4. **When a `code-writer` can't finish its part,** report it to the person, hold back the parts that depend on it, and carry on with the rest.

## Questions from the code-writers

A `code-writer` stops only for a choice that would be hard to undo, and the others keep building meanwhile. Bring the open ones to the person in one round, one decision each, with the options and what each costs. Resume each `code-writer` with its answer. When the answer changes a written spec, update the spec file first (or ask before editing a shared tracker issue).

## Open the merge request

When every `code-writer` has finished, take the whole build through local CI-parity checks and review to one merge request.

1. **Merge the parts into one branch, in a worktree of your own,** outside the person's checkout: `git worktree add .claude/worktrees/<branch> -b <branch> <default branch>`, then merge each part's branch in the order the parts were built. Parts with no file in common merge cleanly. Resolve any conflict so every part's tests still pass.
2. **Run local CI-parity checks there,** and fix what fails before reviewing or pushing. Inspect the repository's CI workflow and scripts (`.github/workflows/`, `.gitlab-ci.yml`, `Makefile`, `package.json`) and run the exact local equivalents: build, type checks, linters, executable `C-n` fitness checks, the whole test suite, and browser/E2E checks where available.
3. **Review the merged branch once** (when parts ran with `Skip review: yes`, and the diff is more than a one-line change): launch `code-reviewer` and `test-reviewer` together in one message, passing the build worktree's path, the build branch, the default branch, the spec, ADRs, design note, inline `C-n` constraints/Non-goals, and each part's rule-to-test table and mutation-tool survivors (nothing of your own reasoning). Settle blocking, test-gap and unreliable findings in the build worktree—keeping `test: red` / `test: review` commit discipline, never weakening a test, and resuming an owning `code-writer` only for a large part rework—then run at most one re-review round on what changed since the reviewed commit unless a blocking finding remains, and re-run the local CI-parity checks.
4. **Push the branch and open one merge request** with the forge's command line tool, such as `gh pr create` or `glab mr create`, linking the spec's issue. Don't merge it, approve it, or add reviewers. With no remote, stop here and report the branch.
   * **Use the repository's merge request template** when it has one, such as `.github/pull_request_template.md`. Keep its sections in order, tick a checkbox only when it holds, and leave the reviewer's and approver's boxes alone.
   * **Otherwise the body has three parts,** under `**What's changed**`, `**Risks**` and `**Unsure**`: what the change does, naming the criteria it delivers by ID, with their wording when you wrote them from a request; each thing a reviewer should weigh before merging, such as a reviewer's finding left unfixed; and each choice made on the person's behalf. Write "None" under a part with nothing, and leave out how it was proved.
5. **Watch the pipeline until it finishes,** such as with `gh pr checks --watch` or `glab ci status`. When it goes red, read the failing job's log, fix the behaviour in the build's worktree, commit and push.
   * **Never skip, loosen or delete a test, or edit CI configuration,** to turn it green. Adding to CI what the change needs in order to run there is fine, in a commit of its own, and goes in your report.
   * **A failure the change didn't cause:** treat a failure as unrelated only after confirming it also fails on the default branch or is an unambiguous infrastructure error in the log—never dismiss a test this change touched or a module it modified as a pre-existing flake. Retry confirmed unrelated failures once, then report them.

## Report

When every part is done, report:

* the merge request (or the build's branch, when there is no remote), its pipeline, the IDs of the criteria it built with the test that proves each (noting for UI changes whether a real rendered browser test ran vs. HTTP/unit-only checks), and what you fixed to turn it green;
* every choice made on the person's behalf, in one place: the criteria you wrote for a request, where the code contradicted the spec, and each `code-writer`'s `Decided myself`;
* reviewer findings left unfixed, and anything not built, and why.

Finish by naming one real result the person can check once the change is live, with the exact command or preview URL to run and inspect it—for UI changes, call out the key screen, interaction and viewport (including mobile) that need human eyes. If this built the walking skeleton, remind the person to try it live and revise the remaining draft stories before starting Story #2.
