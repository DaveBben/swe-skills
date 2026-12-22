---
name: story
description: "Use first, before any plan or code, whenever the person wants something the product doesn't do yet, or a change to how it works, and has not told you to build it: they describe a wish, a need, a feature request or a half-formed idea, such as 'I wish customers could pay by invoice', 'the team needs to see which orders are stuck' or 'could it predict which orders will be late?'. Also when they ask to scope, spec, plan or flesh out an idea, write a brief or a story, or be interviewed about it; to split a requirements document into the journeys it holds; or to fill in a ticket that is not yet ready to build. Not for agreeing a multi-journey team product's full PRD, which is the prd skill; not when they tell you to build, add, implement or change something, which is the building skill, or to build it with them, which is the pair-programming skill; not for debugging or for reporting a bug, which is the bug skill; not for working out how a story that is already written and agreed gets built, which is the talk-it-through skill. Agrees with the person what the change must do and why, and writes thin stories with executable behavioral scenarios and no design in them."
---
# Story

A story is one journey for one kind of person with executable behavioral scenarios (`AC-n`) that prove it—happy paths, key invariants, and failure outcomes. It says nothing about how it is built: the person owns what it must do and works out the design when they start it.

## Match ceremony to mode and size

* **Inline fast path (solo or small clear change):** when `mode=solo` (or no tracker is used) and 2–3 concrete scenarios capture the change cleanly, skip multi-round interviewing, draft-title backlogs and ticket filing—agree the 1-line goal, executable `AC-n` scenarios (plus any inline `C-n` constraints and non-goals) directly in chat, confirm them, and move straight to `talk-it-through`, `pair-programming` or `building`.
* **Full story path (team, multi-slice, or ambiguous work):** follow the full flow below.

## Gather context

* **Read what exists:** read the ticket, thread or document yourself. If an issue already exists, fill it in there—never open a duplicate.
* **Check the current product:** where it already exists, inspect what it does on this journey today, who uses its result and what the real data holds. Use `spike` for anything that must be run to be known.

## Interview and slice

* **Interview using [interview.md](interview.md):** skip questions already answered by the PRD, ticket or prompt, and group closely related follow-ups. Leave how-to-build choices for `talk-it-through`.
* **Slice before writing:** read [splitting.md](splitting.md) and list proposed vertical slices in order (walking skeleton first on a new product). A story the person can't hold whole in their head turns into code nobody designed.
* **Detail just in time:** detail only the next 1–2 slices now (just the walking skeleton first on a new product) and leave the rest as one-line draft titles until the first slice runs live.
* **Write the chosen slices:** use [story-template.md](story-template.md) for full stories, framing each `AC-n` as an executable scenario (real inputs, observable results, and failure expectations).

## Review and confirm

* **Run `story-reviewer` where stakes justify it:** always before hands-off `building` on non-trivial stories, on team/external-requester stories, and on risky or ambiguous rules (concurrency, auth, money, external APIs). Skip by default on trivial 1–2 scenario tweaks, inline solo fast-path stories, or small solo stories backed by a clickable mock or paired immediately. Re-run only on material rule changes.
* **Settle findings:** fix lines yourself where the code or the person's words settle them. Bring remaining product choices in batches of 1–3 with options, trade-offs and your recommendation.
* **Confirm before filing:** show the story in chat and ask whether to file/proceed as is or edit named lines.

## File and hand off

* **Team / tracked work:** file in the tracker (keeping "draft" in unfilled slice titles and dropping it on confirmed stories), remove temporary scratch drafts once filed, and anonymise real data if the tracker is visible outside the team. If an external requester asked for the work, remind the person to confirm their agreement and record `Agreed:`.
* **Solo / untracked work:** keep the confirmed scenarios inline (or save where asked)—no tracker ceremony needed.
* **Next step:** offer `talk-it-through` to work out the approach, or go straight to `pair-programming` / `building` for a small slice inside established rails (or a disposable app). Suggest `/clear` only if the conversation is long or moving into a multi-part build.
