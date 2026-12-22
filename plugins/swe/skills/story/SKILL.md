---
name: story
description: "Use first, before any plan or code, whenever the person wants something the product doesn't do yet, or a change to how it works, and has not told you to build it: they describe a wish, a need, a feature request or a half-formed idea, such as 'I wish customers could pay by invoice', 'the team needs to see which orders are stuck' or 'could it predict which orders will be late?'. Also when they ask to scope, spec, plan or flesh out an idea, write a brief or a story, or be interviewed about it; to split a requirements document into the journeys it holds; or to fill in a ticket that is not yet ready to build. Not for agreeing a whole product's problem, goals and scope, or writing or reviewing a PRD, which is the prd skill; not when they tell you to build, add, implement or change something, which is the building skill, or to build it with them, which is the pair-programming skill; not for debugging or for reporting a bug, which is the bug skill; not for working out how a story that is already written and agreed gets built, which is the talk-it-through skill. Agrees with the person what the change must do and why, and writes thin stories, each one outcome a user can notice, with acceptance criteria and no design in them."
---
# Story

A story is one journey for one kind of person: "As a <role>, I want <goal>, so that <benefit>", with Given/When/Then criteria that prove it. It says nothing about how it is built—the person owns what it must do and works out the design when they start it.

## Gather context

* **Read what exists:** read the ticket, thread or document yourself. If an issue already exists, fill it in there—never open a duplicate.
* **Check the current product:** where it already exists, inspect what it does on this journey today, who uses its result and what the real data holds. Use the `spike` skill for anything that must be run to be known.

## Interview and slice

* **Interview using [interview.md](interview.md):** skip questions already answered by the PRD, ticket or prompt, and group closely related follow-ups. Leave how-to-build choices for `talk-it-through`.
* **Slice before writing:** read [splitting.md](splitting.md) and list proposed vertical slices in order (walking skeleton first on a new product). A story the person can't hold whole in their head turns into code nobody designed.
* **Detail just in time:** recommend detailing only the next 1–2 slices now—just the walking skeleton first on a new product—and leaving the rest as one-line draft titles until the first slice runs for real.
* **Write the chosen slices:** use [story-template.md](story-template.md) for full stories, and leave unfilled slices as drafts.

## Review and confirm

* **Run `story-reviewer` where stakes justify it** before confirmation: always before hands-off `building` on non-trivial stories, on team or external-requester stories, and on risky or ambiguous stories (multiple rules, concurrency, auth, money or external APIs). Offer it as optional (skip by default) on trivial 1–2 criterion tweaks, a small solo walking skeleton backed by a clickable mock, or a small solo story the person is about to pair on immediately. Re-run only on material scope or rule changes.
* **Settle findings:** fix lines yourself where the code or the person's words settle them. Bring remaining product choices in batches of 1–3 with options, trade-offs and your recommendation.
* **Confirm before filing:** show the story in chat (or save locally if preferred) and ask whether to file as is or edit named lines. Re-confirm only after substantive edits.

## File and hand off

* **File in the tracker** (or save where the person says if there is no tracker). Keep "draft" in unfilled slice titles so nobody starts them; drop it on confirmed stories.
* **Clean up and check visibility:** remove any temporary scratch draft once filed externally (keep files the person asked to save locally). If the tracker is visible outside the team, ask before including real data in examples and anonymise if asked.
* **External requester:** if someone else asked for the work, remind the person to get their agreement on the story line and criteria before design starts, and record who agreed and when on the `Agreed:` line.
* **Next step:** suggest starting a fresh session (`/clear`) and invoking `talk-it-through` to work out the approach (or `building` directly for a small repeatable slice in established rails, or a disposable short-lived app where you don't need long-term code ownership).
