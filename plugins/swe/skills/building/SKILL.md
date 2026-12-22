---
name: building
description: "Use whenever the person tells you to build, implement, add, make, ship or finish something and has not asked to write it with you: a feature, a command, a page, a change to how something works, a bug fix they want made for them, or anything written down in an issue, a story, a brief or a PRD, such as 'build issue 12', 'implement the export' or 'take this to a merge request'. That holds when nothing is written down: the request itself is then the spec. Keeps the person hands-off: plans the work as parts, has a code-writer agent build each part test first, reviewed by the code-reviewer and test-reviewer, to an open merge request with a green pipeline, and reports every choice made on their behalf at the end. Not for building it together one step at a time, which is the pair-programming skill; not for a change one check proves done, such as a rename, a version bump or a typo, which you make yourself; not for agreeing what to build before anyone builds it, which is the story skill; not for a spike; not for reporting or triaging a bug, which is the bug skill."
argument-hint: "[issue, path or request]"
---
# Building

The person has told you to build something, and is leaving it to you. You plan the work and hand each part to a `code-writer` agent; write code yourself only for trivial single-check changes that do not justify a part. Stop for the person only where this skill says so.

## The spec

What the person gave when this skill was called: $ARGUMENTS

* **The spec is what the person pointed to,** there or in their request: a story's issue or file, a bug report, a brief or a PRD. Read it whole. Fetch an issue with the tracker's command line tool, such as `gh issue view`.
* **With nothing written down, the person's request is the spec.** Write the rules it implies as numbered criteria, `AC-1` onward (with concrete examples where helpful), to a file outside the repository such as `/tmp/<slug>-criteria.md`, and give each `code-writer` its path. Pick the reading a careful engineer would expect, and list each rule in your report, so the person sees what was decided for them.
* **Read what binds it, where present:** the ADRs in force, which the session hook lists, and the PRD's constraints (`C-n`) the story names, from `docs/prd/` or wherever the story points.

## Read the code

1. **Read how the code stands today.** Read a few files directly; when the spec spans multiple areas or more than a few files, launch `explorer` agents in one message, one per area. Check:
   * whether the files, modules, tables and interfaces the spec names are as it describes them, and what has changed near them;
   * which files each criterion will touch, tests and fixtures included;
   * how the tests and checks are run.
2. **Where the code contradicts the spec,** such as a module that is gone or a table that already exists, do what a careful engineer would and put it in your report. When that choice would be hard to undo, such as dropping data or changing a public interface, ask the person first, as one decision with its options, and wait.

## Plan the parts

A part is one merge request (or one branch in a local repo without a remote): the criteria it builds, the files it will touch, and the parts it needs built first. Plan within these limits:

* each criterion has one owning part (when a criterion spans layers built across parts, the final part owns its end-to-end test and earlier parts note that handoff);
* each part is one natural grouping: changes to the same module, layer or flow go together, so a reviewer reads it without switching context. Split by concern, not by line count;
* aim for parts a reviewer can read in one sitting, about 400 changed lines with tests;
* each part passes the repository's checks on its own;
* across repositories, the receiving side comes first;
* when the code does not yet connect the components the spec crosses, the first part is a walking skeleton: the thinnest path from start to end through every component, hard-coded where needed.

Tell the person the plan in a few lines: each part, its criteria, and the order. Then start. Don't wait for a go-ahead.

## Where the work happens

The work happens in the checkout this session runs in, on a branch for each part. Nobody makes a worktree for it, so the person's editor and terminal already show the code.

* **Before the first part, check that the checkout has no uncommitted changes.** If it has, ask the person what to do with them. Never stash, reset or discard them.
* **One spec to a checkout,** so sessions do not switch branches under each other.

## Build each part

1. **Build the parts in order, one at a time,** since they share the checkout. Launch one `code-writer` per part and pass:
   * the spec (issue, path, or request quoted in full) and, for a bare request, the criteria file path;
   * the paths of the ADRs in force, and the PRD's path with the constraint IDs the story names (when present);
   * the criterion IDs this part owns (such as `AC-3` to `AC-7`) and any test of theirs that a later part owns;
   * the checkout path, the base branch (using an earlier unmerged part's branch when it depends on it), and a branch name.
2. **Wait for the `code-writer` to finish** its tests, review, and merge request (or, in a solo repository with no remote or CI, passing tests, checks and reviews on its branch).
3. **When the part finishes green, start the next part.** When a pipeline stays red, report it to the person, skip parts that depend on it, and carry on with independent parts.

## Questions from the code-writers

A `code-writer` stops only for a choice that would be hard to undo. Bring each one to the person alone, with the options and what each costs. Resume that `code-writer` with the answer. When the answer changes a written spec, update the spec file first (or ask before editing a shared tracker issue).

## Report

When every part is done, report:

* each merge request (or branch, when there is no remote), its pipeline or check status, and the IDs of the criteria it built, with the test that proves each;
* every choice made on the person's behalf, in one place: the criteria you wrote for a request, where the code contradicted the spec, and each `code-writer`'s `Decided myself`;
* reviewer findings left unfixed, and anything not built, and why.

Finish by naming one real result the person can check once the change is live, where applicable.
