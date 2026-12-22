---
name: bug
description: "Use when a bug needs reproducing, diagnosing, fixing in a tight loop, confirming, filing, reviewing, triaging, or escape-analyzing ('fix this bug: X crashes on empty input', 'file a bug: Y', 'write this up, don't fix it yet', 'can you reproduce what the customer saw', 'is this bug report complete', 'triage the open bugs', 'how did this get past the tests and review', 'why do we keep getting bugs like this'). Not for new features or intentional rule changes (`story` or `building`). Supports a fast reproduce-fix-harden loop for solo or immediate fixes alongside structured team reports, backlog triage, and escape hardening."
---
# Bug

A bug is merged behavior that contradicts what the code was built to do—a scenario, documented contract, crash, or lost data. A defect on an unmerged branch is unfinished work on that branch. Unbuilt behavior is a feature request: say so briefly and offer `story`.

* **Contain first** when a bug loses or exposes data or blocks all users: propose immediate containment (revert, feature flag off, rollback, yank release) and execute on yes.

## Choose the mode

* **Fix now (solo mode or immediate fix):** skip filing a tracker ticket. Run **Reproduce** → confirm root cause → fix using the reproduction as the first failing test (`pair-programming` for risky or unclear root causes, `building` when hands-off; skip `talk-it-through` unless a hard-to-undo choice arises) → run **Escape hardening** via [references/escape.md](references/escape.md) + `harness`.
* **File or defer (team backlog or "write this up, don't fix yet"):** run **Reproduce** → produce the **Bug report** below.
* **Review an existing bug report:** audit it against the report rules below (ran reproduction, sourced `Expected`, accurate `Status`, severity not priority, symptom title, proved `confirmed` root cause, `Escape` on user-facing bugs) and list each gap with its fix.
* **Triage a bug backlog:** follow [references/triage.md](references/triage.md).
* **Analyze why bugs escaped ("why do we keep getting these?"):** follow [references/escape.md](references/escape.md).

## Reproduce

1. **Build a minimal failing repro:** write the smallest test or command that triggers the reported symptom. Shrink large inputs and make flaky bugs deterministic by pinning seed, clock, or order (recording the original failure rate).
2. **Confirmed means observed:** use `Status: unconfirmed` for faults only read in code. If repro steps, expected behavior, or environment are missing—or it won't reproduce—ask for the missing fact by name and stop.
3. **Trace origin and siblings:** when history is clean and repro is fast, locate the introducing commit (`git bisect run` or `git log -S`) and note what it intended under `Unchanged`. Search callers and sibling code for the same fault pattern.

## Bug report template (filed or deferred bugs)

One bug per issue labeled `bug` in the tracker (or shown in chat if no tracker is used). Always include core fields; add optional fields when known:

```text
Title: <short description of the symptom, not the fix>
Status: confirmed | unconfirmed
Reproduction: <command or test that fails>
Expected: <expected result and the scenario or contract it comes from>
Actual: <exact observed output>
Environment: <commit or release, OS/runtime/config>; fails <always | n runs in m>
Severity: live harm | wrong result, no workaround | wrong result with a workaround | cosmetic
Decision: <proposed> fix now | fix by <date> | story | won't fix: <why and workaround> | duplicate of <id> | cannot reproduce: needs <fact>

# Include when known or applicable:
Unchanged: <nearby behavior the fix must preserve>
Entered: <introducing commit and its story>
Root cause: <confirmed | suspected>: <file:line and fix direction>
Same fault: <sibling locations>
Escape: <required for bugs that reached users — see references/escape.md>
```

* **Severity, not priority:** scheduling and target dates belong to the person or repo owner; treat `Decision:` as proposed until confirmed.
* **Default proposals:** propose `fix now` for high-severity bugs (`live harm` or `wrong result, no workaround`) that fit one small change with no product decision; propose `story` when a fix needs product choices or broad scope; `won't fix` requires an explicit yes.
