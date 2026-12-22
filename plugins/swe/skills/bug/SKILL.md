---
name: bug
description: "Use when a bug is to be reproduced, diagnosed, fixed immediately in a tight loop, or reported, confirmed, reviewed, triaged or filed: writing one up, checking whether behaviour is a bug or expected, confirming it is real, finding its root cause, fixing a reported bug with a regression test, critiquing a bug report, judging severity or triage order, or explaining how one escaped, such as 'file a bug: Y', 'write this up, don't fix it yet', 'fix this bug: X crashes on empty input', 'can you reproduce what the customer saw', 'is this bug report complete', 'triage the open bugs', 'how did this get past the tests and the review' or 'why do we keep getting bugs like this'. Not for a new feature or a change to how a rule works, which is the story or building skill. Offers a fast single-loop reproduce-fix-harden path for solo or immediate fixes, and full structured reports, triage and escape hardening for team backlogs."
---
# Bug

A bug is merged behaviour that contradicts what the code was built to do: a criterion, documented contract, crash, or lost data. A defect on an unmerged branch is unfinished work there. Unbuilt behaviour is a feature request: say so briefly and offer `story`.

* **Contain first** when it loses or exposes data, or blocks every user: give the containment action (revert, flag off, roll back, yank release) immediately and execute on yes.

## Pick the right path

* **Fast fix loop (solo mode, or the person wants it fixed now):** skip filing a 12-field tracker ticket. Follow **Reproduce** -> confirm root cause -> fix with the reproduction as the first failing test (`pair-programming` for risky/unclear root causes or `building` when hands-off) -> **Harden the harness** ([references/escape.md](references/escape.md) + `harness`) so the same fault class cannot recur.
* **Report / defer / team backlog:** follow **Reproduce** -> **Report** below (or **Review one** / [references/triage.md](references/triage.md)).

## Reproduce

* **Write a minimal reproduction:** the smallest failing test or command triggering the reported symptom. Shrink large inputs and make flaky bugs deterministic by pinning seed, clock, or order (noting prior failure rate).
* **Confirmed means you ran it:** set `Status: unconfirmed` for faults only read in code. If reproduction steps, expected result or environment are missing—or it will not reproduce—ask for the missing fact by name and stop.
* **Find where it entered** when history is clean and repro is fast (`git bisect run` or `git log -S`), noting what the introducing commit set out to do under `Unchanged`.
* **Variant analysis:** search callers and sibling code for the same fault pattern.

## Report (for filed/deferred bugs or team backlogs)

One bug per issue labelled `bug` in the tracker (or shown in chat if no tracker). Core fields always, optional fields when known:

```text
Title: <short description of what goes wrong, not the fix>
Status: confirmed | unconfirmed
Reproduction: <the command or test that fails>
Expected: <the result, and the criterion or contract it comes from>
Actual: <the exact output, pasted>
Environment: <commit or release, and OS/runtime/config needed>; fails <always | n runs in m>
Severity: live harm | wrong result, no workaround | wrong result with a workaround | cosmetic
Decision: <proposed> fix now | fix by <date> | story | won't fix: <why, and workaround> | duplicate of <id> | cannot reproduce: needs <fact>

# Include when known or applicable:
Unchanged: <nearby behaviour the fix must keep>
Entered: <commit and its story>
Root cause: <confirmed | suspected>: <file:line, and direction for the fix>
Same fault: <each hit>
Escape: <required for bugs that reached users, via references/escape.md>
```

* **Severity, not priority:** priority and target dates belong to the person or repo owner; treat `Decision:` as proposed until confirmed.
* **Default proposals:** propose `fix now` for high-severity bugs (`live harm` or `wrong result, no workaround`) that fit one small change with no product decision; offer `story` for fixes requiring product calls or large scope; `won't fix` requires an explicit yes.

## Review one

Check the report against the rules above—ran reproduction, sourced `Expected`, accurate `Status`, severity not priority, symptom title, proved `confirmed` root cause, and `Escape` when user-facing. List each gap with its fix. Backlog triage: [references/triage.md](references/triage.md). Escape analysis & hardening: [references/escape.md](references/escape.md).

## Fix

Use the reproduction as the first failing test, with `Expected` and `Unchanged` as criteria (invoke `pair-programming` for risky fixes or `building` when hands-off; no `talk-it-through` unless a hard-to-undo choice arises). Close the loop by proposing the concrete escape guardrail from [references/escape.md](references/escape.md).
