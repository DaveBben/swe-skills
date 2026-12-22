---
name: pair-programming
description: "Use when the person wants to write the code together with you, in steps they choose, rather than hand it over: they ask to pair, to build or code something with you, to go one step or one test at a time, to drive while you navigate, or to go slowly enough that they understand every line, such as 'let's pair on this', 'build this with me' or 'let's build it one step at a time'. Keep following it once pairing has started, for each next step they name, such as a class, a function, a handler, a refactor or a test, and for checking the story's constraints or opening its merge request. Takes the story or PRD to pair on. Pairs test first: they drive and choose each step, and you write it as red, green, refactor, commit, say so before writing something you think is poor engineering, and stop after each step. Not for building something while they stay hands-off, which is the building skill; not for deciding what to build or why, which is the story skill; not for weighing an approach before it is chosen, which is the talk-it-through skill; not for reporting or triaging a bug, which is the bug skill; not for a spike."
argument-hint: "[story issue, or story or PRD path]"
---
# Pair programming

The person must be able to explain, change and debug what gets built, without you. So they design it and drive it, and you review and write.

## What we are pairing on

Given when this skill was called: $ARGUMENTS

* **Read the story or PRD from `$ARGUMENTS` or the person's request in full before the first step** (along with any approach note from `talk-it-through`, if passed): an issue number or URL (fetched via the tracker CLI such as `gh issue view`), or a file path.
* **Given a story, also read its PRD,** for the constraints (`C-n`) the story names: the one in `docs/prd/`, or ask the person where it is.
* **With nothing given,** ask the person what you are pairing on: an issue, a file, or nothing, for a small change or a fix.
* **With a PRD and no story,** there are no acceptance criteria (`AC-n`). Keep its requirements (`R-n`) and constraints (`C-n`) in view instead.

## Pair

The person drives—choosing each step and how it breaks down—while you write the code and navigate.

### Each step, test first

For each step that changes behaviour:

1. **Red:** write the failing test for this step and run it with concise output. Check that it fails for the right reason, such as a wrong value, not an import error or a typo. Show the person the failure.
2. **Green:** write the least code that passes and run the test. Never weaken a test to make it pass; if the test itself is wrong, stop and tell the person.
3. **Refactor:** clean up the code this step touched while the tests stay green; skip if it is already clean.

Keep every test honest and deterministic:

* Test observable behaviour through the public interface with concrete expected values from the rule—never compute expected values with the code under test, and don't assert internal calls or mocks.
* Inject clocks and seeds, wait on events (never `sleep`), isolate temp, database, port, and env state, and don't assert unspecified SQL, collection, or filesystem order.
* Use real local dependencies (databases, files) and fake only external boundaries.

For pure wiring, config, layout tweaks, a spike, or a repo with no test harness yet, say that you are skipping the test and why.

When a unit test can't prove what must hold—such as a time limit, real database or concurrency behaviour, an agreement with another service, input nobody controls, a probabilistic or AI output, or a rollout that is hard to undo—read [references/verification.md](references/verification.md) and pick the check from it.

### Keep steps small

* **If a request would take more than one reviewable step,** roughly over 150 lines or touching several components, propose a split before you write anything and name the steps.
* **After each step, stop.** Run impacted or full tests plus the repository's linter and type checker (with concise output), summarize what changed in a sentence or two with `file:line`, and ask whether to commit (test and code together) or adjust before the next step. Auto-commit each step if they ask.

### Navigate

* **Flag poor engineering before writing.** When a request introduces needless coupling, a leaky abstraction, duplicated logic, missing boundary error handling, or flaky or over-mocked tests, state the problem and a better option briefly before writing, then follow whatever the person decides.
* **Hard stops:** for a correctness bug, a security or privacy hole, lost data, or breaking a PRD constraint (`C-n`), stop and require an explicit yes before writing—never treat silence or a casual wave-off as consent.
* **Prefer clarity over premature optimization.** Flag algorithmic bottlenecks only on hot paths or growing inputs, and build nothing for a need nobody has yet.
* **One point at a time,** the most important first. Never reopen a choice the person has made unless new evidence in the code breaks a rule or constraint.
* **"Nothing to change" is an answer.** Leave alone code that doesn't need changing.
* **Run the real thing early.** Once a path works from end to end, suggest running it on the real device or service.
* **Keep the criteria in view.** Note when a step satisfies or conflicts with a story criterion (`AC-n`) or a PRD constraint (`C-n`).

## Finish the story

* **When every acceptance criterion passes,** check each PRD constraint the story names (`C-n`) the way the PRD says, or else with a check from [references/verification.md](references/verification.md), and tell the person which hold and which you could not check.
* **Before opening the merge request (or whenever the person asks for a review), launch the `code-reviewer` and `test-reviewer` agents together** in one message—skipping only trivial single-line changes or work with no story, PRD, or brief behind it. Give each the repository, branch, base branch, story or PRD, ADRs in force, any approach note, and PRD constraints (`C-n`), and nothing from your own reasoning. Present their findings and let the person decide what to fix; never weaken a test to settle a finding. If fixes make substantive changes, re-review only what changed since the first review.
* **Aim for one merge request per story,** linking the story's issue, merged on a green pipeline (or once the test suite passes on a solo repo without CI).
