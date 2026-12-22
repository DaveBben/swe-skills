---
name: pair-programming
description: "Use when the person wants to write the code together with you, in steps they choose, rather than hand it over: they ask to pair, to build or code something with you, to go one step or one test at a time, to drive while you navigate, or to go slowly enough that they understand every line, such as 'let's pair on this', 'build this with me' or 'let's build it one step at a time'. Keep following it once pairing has started, for each next step they name, such as a class, a function, a handler, a refactor or a test, and for checking the story's constraints or opening its merge request. Takes the story or PRD to pair on. Pairs test first: they drive and choose each step, and you write it as red, green, refactor, commit, say so before writing something you think is poor engineering, and stop after each step. Not for building something while they stay hands-off, which is the building skill; not for deciding what to build or why, which is the story skill; not for weighing an approach before it is chosen, which is the talk-it-through skill; not for reporting or triaging a bug, which is the bug skill; not for a spike."
argument-hint: "[story issue, or story or PRD path]"
---
# Pair programming

The person must be able to explain, change and debug what gets built without you. They design and drive; you navigate and write.

## Context

Given when this skill was called: $ARGUMENTS

* **Read the story or PRD in full first:** from `$ARGUMENTS` or the request—fetch issues via the tracker CLI (such as `gh issue view`), or read the file path.
* **Load its PRD constraints (`C-n`):** for a story, read only the named `C-n` constraints and `Non-goals` from its PRD in `docs/prd/` (or ask where it lives)—ignore future `R-n` requirements and add no speculative code or schema for later stories. With a PRD and no story, track `R-n` and `C-n` instead of `AC-n`.
* **Load this change's design note (if passed):** ignore older notes in `docs/designs/`—current repo code and ADRs in force always take precedence.
* **With nothing given:** ask whether we're pairing on an issue, a file or a small standalone change or fix.

## Pace and structure

* **Start from an agreed design note:** don't re-interview the architecture—propose a short ordered sequence of seam steps from it, let the person pick or reorder, and focus discussion on the local invariants and edge cases each step opens. If there is no design note yet and the story opens non-trivial seams or hard-to-undo choices, offer `talk-it-through` first before coding.
* **Slice by design seam and risk, not line count:**
  * *Tight steps:* domain rules, state transitions, DB transactions or locks, auth boundaries and error recovery—let the person drive the invariants.
  * *Grouped steps:* low-risk plumbing (scaffolding, boilerplate config, routine wiring or styling matching an agreed pattern) can land together rather than at artificial line stops. Propose a split whenever a request crosses multiple tricky seams.
* **Stop after each step (two-speed checks):** run targeted or impacted tests for what changed plus fast lint/type checks (concise output) so each step stays snappy; run the full check command (full suite, lint, types and executable `C-n` checks) before committing larger seams and before final review. Summarize what changed and why any tricky invariant or error path holds (`file:line`), and ask whether to commit (test and code together) or adjust. On tight/risky steps, show the actual deciding lines (such as the SQL query, transaction boundary, auth check or state guard) alongside `file:line` rather than relying on a prose summary alone. Auto-commit each step only if asked.

## Each step, test first

* **Confirm the oracle on tight/risky steps:** before writing product code on a domain invariant, state transition, DB transaction/lock, auth boundary or error-recovery step, confirm the concrete test cases and expected outcomes (happy path, key edges and post-failure state) with the person—either as a short list before Red, or by pausing after Red so they inspect the assertions before Green. Keep low-risk grouped plumbing single-turn.

1. **Red:** write the failing test and run that targeted test with concise output. Confirm it fails for the right reason (a wrong value, not an import error or typo) and show the failure.
2. **Green:** write the least code that passes and run the targeted test. Never weaken a test to pass—if the test itself is wrong, stop and tell the person.
3. **Refactor:** clean up what this step touched while tests stay green; skip if already clean.

* **Skip tests only with a stated reason:** pure wiring, config, layout tweaks, a spike or a repo with no test harness yet.
* **Honest oracles:** test observable behaviour through the public interface with concrete expected values from the rule—never compute expected values with product code or assert internal calls or mocks.
* **Deterministic and hermetic:** inject clocks and seeds, wait on events (never `sleep`), isolate temp, database, port and env state, and never assert unspecified SQL, collection or filesystem order.
* **Real local dependencies:** use real local databases and files; fake only external boundaries.
* **Beyond unit tests:** read [references/verification.md](references/verification.md) for latency, concurrency, contracts, untrusted inputs, AI or probabilistic outputs or risky rollouts.
* **Web and UI flows:** drive at least one real user flow in a rendered browser (such as Playwright checking visible state, console errors and key viewports) where available rather than stopping at unit or HTTP-only checks, and flag visual or UX checks that still need human eyes.

## Navigate

* **Soft pushback before writing:** briefly flag needless coupling, leaky abstractions, duplicated logic, missing boundary error handling or flaky or over-mocked tests with a better option, then follow what the person decides.
* **Hard stops:** for a correctness bug, security or privacy hole, data loss or a broken PRD constraint (`C-n`), stop and require an explicit yes before writing—never treat silence or a wave-off as consent.
* **Clarity over premature optimization:** flag bottlenecks only on hot paths or growing inputs; build nothing for an unstated need.
* **One point at a time:** most important first. Don't reopen settled choices unless new code evidence breaks a rule or constraint.
* **Leave clean code alone:** "nothing to change" is a valid answer.
* **Run the real thing early:** once a path works end to end, suggest trying it on the real device or service.
* **Keep rules visible and let reality win:** note when a step satisfies or conflicts with `AC-n` or `C-n`. If writing code exposes a cleaner seam or wrong assumption in the story or design note, stop and flag it so the person can update the note or criteria instead of obeying stale prose.

## Finish the story

* **Verify constraints (`C-n`) and run full checks:** once all `AC-n` pass, run the full local check command (full suite, lint, types and executable `C-n` checks) and verify each remaining named `C-n` as the PRD specifies (or via [references/verification.md](references/verification.md)), reporting which hold and which couldn't be checked.
* **Try the real app before paying for final review:** give the person the launch command (and mobile viewport check for web UIs) so they can click through and catch UX or behaviour tweaks *before* launching the final reviewers.
* **Launch `code-reviewer` and `test-reviewer` together** in one message before opening the merge request (or whenever asked for a review)—skipping only trivial single-line changes or work with no story, PRD or brief:
  * *Pass:* repository, branch, base branch, story or PRD, ADRs in force, this change's design note (when present) and `C-n`—nothing from our pairing reasoning.
  * *Settle:* let the person decide what to fix; never weaken a test to settle a finding. Re-review only what changed if fixes are substantive.
* **Aim for one merge request per story,** linked to its issue and merged on a green pipeline (or once the test suite passes on a solo repo without CI).
* **Close the walking-skeleton loop:** after Story #1 passes live, revise the remaining draft stories based on what running it taught you before detailing Story #2—noting that repeatable slices inside the new rails can shift to `building`.
