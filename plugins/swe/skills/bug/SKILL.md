---
name: bug
description: "Use when a bug is to be reported, reproduced, confirmed, reviewed, triaged or filed, rather than fixed on the spot: writing one up, checking whether behaviour is a bug or expected, confirming it is real before raising it, finding its cause for the report, critiquing a bug report, judging severity or which of several issues matters most, or explaining how one escaped, such as 'file a bug: Y', 'write this up, don't fix it yet', 'can you reproduce what the customer saw', 'is this bug report complete', 'triage the open bugs', 'how did this get past the tests and the review' or 'why do we keep getting bugs like this'. Not for a new feature or a change to how a rule works, which is the story or building skill. Reproduces the bug with a check that fails for the reported symptom, files a short report with a severity and a decision, and for a bug that reached users names the check that should have caught it. When the person decides to fix it, pairs on the fix with them, the reproduction as its first failing test."
---
# Bug

A bug is merged behaviour that contradicts what the code was built to do: an acceptance criterion, a documented contract, a crash, lost data. A defect on an unmerged branch is unfinished work on that branch. Behaviour nobody built is a feature request: say so briefly and offer to invoke the `story` skill on their yes.

* **Contain first** when it loses or exposes data, or blocks every user: tell the person at once the containment action (revert, flag off, roll back, yank the release), and take it on their yes.

## Reproduce

* **Write a minimal reproduction:** the smallest failing test or command that triggers the reported symptom. Where cheap, shrink large inputs and make a flaky bug deterministic by pinning the seed, clock or order (recording how often it failed before).
* **Confirmed means you ran it.** Set `Status: unconfirmed` for a fault only read in the code. When a report is missing reproduction steps, expected result or environment—or will not reproduce—ask for the missing fact by name and stop.
* **Find where it entered** when history is clean and the reproduction is fast, by `git bisect run` or `git log -S`, and note what the introducing commit's story set out to do under `Unchanged`.
* **Run variant analysis** where the fault pattern could repeat: search the faulty logic's callers and copies for the same fault.

## Report

One bug per report, as an issue labelled `bug` in the team's tracker, or wherever the person says (if the repository has no tracker, show the report in the message or save it where they choose). Include the core fields on every report, and the optional fields when known or applicable:

```text
Title: <short description of what goes wrong, not the fix>
Status: confirmed | unconfirmed
Reproduction: <the command or test that fails>
Expected: <the result, and the criterion or contract it comes from>
Actual: <the exact output, pasted>
Environment: <commit or release, and OS/runtime/config needed>; fails <always | n runs in m>
Severity: live harm | wrong result, no workaround | wrong result with a workaround | cosmetic
Decision: <proposed> fix now | fix by <date> | story | won't fix: <why, and the workaround> | duplicate of <id> | cannot reproduce: needs <fact>

# Include when known or applicable:
Unchanged: <nearby behaviour the fix must keep>
Entered: <commit and its story>
Root cause: <confirmed | suspected>: <the file or function, and a direction for the fix>
Same fault: <each hit>
Escape: <required for bugs that reached users, via references/escape.md>
```

* **Set severity, not priority:** priority and target dates belong to the person (or repo owner on a team). Treat `Decision:` as a proposal until they confirm it.
* **Root cause** is `confirmed` only when the reproduction or bisect shows it.
* **Decision:** propose `fix now` by default only for high-severity bugs (`live harm` or `wrong result, no workaround`) that fit one small merge request and need no product decision; leave lower-severity scheduling to the person. For a fix that needs a product decision or will not fit one merge request, offer to turn it into a story via the `story` skill (linking the new story when closing the bug). `won't fix` needs the person's (or owner's) yes.

## Review one

Check the report against the rules above—especially a ran reproduction showing the reported symptom, `Expected` with its source, `Status` matching whether it was run, severity rather than priority, a single bug whose title describes the symptom (not the fix), a proved `confirmed` root cause, and `Escape` when it reached users (flagging behaviour nobody built as a feature request). List each gap with its fix.

A backlog of them: [references/triage.md](references/triage.md). Why one got out, or why a kind keeps coming: [references/escape.md](references/escape.md).

## Fix

When the person says fix it, invoke the `pair-programming` skill on a fix branch, or, when they want it fixed without them, invoke the `building` skill with the report as its spec (no `talk-it-through` needed unless the fix involves a hard-to-undo choice). The reproduction is its first failing test, already seen failing. `Expected` and any `Unchanged` behaviour are its acceptance criteria; the fix is done when they hold.
