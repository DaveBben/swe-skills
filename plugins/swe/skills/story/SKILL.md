---
name: story
description: "Use first, before any plan or code, when the person wants something the product does not do yet—or a change to how it works—and has not told you to build it: a wish, need, feature request, or half-formed idea ('I wish customers could pay by invoice', 'we need to see which orders are stuck', 'could it predict late orders?'); asking to scope, spec, plan, flesh out, or be interviewed about an idea; splitting a PRD into user journeys; or filling in an unready ticket. Not for a multi-journey team product PRD (use `prd`); not when told to build, add, implement, or change something (use `building`, or `pair-programming` when building together); not for debugging or reporting bugs (use `bug`); not for working out how an agreed story will be built (use `talk-it-through`)."
---
# Story

A story captures one user journey for one role with executable behavioral scenarios (`AC-n`)—happy paths, invariants, and failure outcomes. It states what the product must do and leaves implementation design out.

## Choose the lane

* **Inline fast path (solo or small clear change):** when `mode=solo` (or no issue tracker is used) and 2–3 concrete scenarios capture the change cleanly, skip formal interviewing and ticket filing. Agree a one-line goal, executable `AC-n` scenarios (plus any inline `C-n` constraints and non-goals) right in chat, confirm them, and move straight to `talk-it-through`, `pair-programming`, or `building`.
* **Full story path (team, multi-slice, or ambiguous work):** follow steps 1–4 below.

## 1. Gather context

* Read any existing ticket, PRD, thread, or doc first. If an issue already exists, fill it in instead of opening a duplicate.
* Where the product exists today, inspect how this journey currently behaves, who depends on it, and what real data looks like. Use `spike` for anything that requires running code to settle.

## 2. Interview and slice

* **Draw out concrete rules** using [interview.md](interview.md): skip questions already answered by a PRD, ticket, or prompt, and keep design choices for `talk-it-through`.
* **Slice vertically before writing:** follow [splitting.md](splitting.md) to propose ordered vertical slices (walking skeleton first on a new product). Keep each slice small enough to hold whole in one head.
* **Detail just in time:** write full scenarios only for the next 1–2 slices (just Story #1 on a new product) and leave later slices as one-line draft titles until the first slice runs live.
* **Draft with [story-template.md](story-template.md):** express each `AC-n` as an executable scenario with real values, observable results, and failure expectations.

## 3. Review and confirm

* **Run `story-reviewer` when stakes justify it:** always before hands-off `building` on non-trivial stories, on team or external-requester stories, and on risky or ambiguous rules (auth, money, concurrency, external APIs). Skip on trivial 1–2 scenario tweaks, inline solo fast paths, or small solo stories backed by a clickable mock or paired immediately. Re-run only after material rule changes.
* **Settle findings:** fix wording already settled by the codebase or earlier answers; bring open product decisions back in batches of 1–3 with options, trade-offs, and your recommendation.
* **Confirm in chat:** show the story and ask whether to confirm/file as is or adjust specific lines.

## 4. File and hand off

* **Tracked / team work:** write to the issue tracker (keep `Draft:` on unfilled slice titles and drop it on confirmed stories), delete any temporary local draft files once filed, and anonymize real data if the tracker is visible outside the team. When an external requester asked for the work, remind the person to confirm their sign-off under `Agreed:`.
* **Solo / untracked work:** keep the confirmed scenarios inline (or save where requested).
* **Next step:** offer `talk-it-through` for non-trivial design seams, or move directly into `pair-programming` or `building` for a small slice inside established patterns (or a disposable app).
