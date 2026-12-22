---
name: prd
description: "Use first, before any story, plan or code, whenever a new product, or a new capability big enough to hold several user journeys, needs its problem, users, goals, scope, constraints and success measures agreed, or a product requirements document (PRD) is to be written, reviewed or changed: 'write a PRD for X', 'what are we building and why', 'is this PRD ready to break into stories', 'what is missing from the PRD in docs/', 'we're dropping a user group from the product'. Not for one feature or one journey, which is the story skill; not for splitting an agreed PRD into stories, which is also the story skill; and not for how anything is built, which the person works out with the talk-it-through skill. Agrees with the person why the product exists, for whom, what is in and out of scope, the limits every story must keep, and how everyone will know it worked, and writes a short PRD of numbered high-level requirements and constraints with no acceptance criteria and no design, for the stories to link back to."
---
# PRD

A PRD sets the boundaries of a new product or a major capability spanning several user journeys. It holds no acceptance criteria and no design—each requirement later becomes one or more stories via `story`, preventing details from drifting apart.

## Size and gather context

* **Size to the stakes:**
  * *Full PRD:* a long-lived product, team effort or major capability spanning several journeys.
  * *Lightweight brief (10–15 lines):* a small, personal or short-lived app—keep only `Problem`, `Non-goals` and 2–4 merge-checkable `C-n` constraints (or go straight to `story`).
  * *Single feature on an existing product:* a few lines in the story are enough—say so briefly and offer `story` on their yes.
* **Start from the asker's words:** read any existing brief, thread or document yourself. If a PRD for this product or capability already exists, update it instead of writing a duplicate.
* **Gather existing facts first:** where the product already exists, inspect who uses it today, what it does for them and what real data says about the problem. Use `spike` for anything that must be run to be known.
* **Prototype new UIs before locking rules:** on a new UI or non-obvious user flow—especially greenfield web or mobile apps—offer a throwaway clickable mock via `spike` right after a lightweight brief and before freezing requirements or stories.

## Agree and write

* **Bring open choices in focused rounds,** grouping related topics (users, goals, non-goals, requirements, constraints, success measures).
* **Open before closed:** ask open questions (problem, users, goals) without leading options first; for bounded choices, give options, what each rules out and your recommendation. Never invent a user, number or need—mark gaps `unknown` with who can answer them.
* **Write with [prd-template.md](prd-template.md):** save where the person says, else `docs/prd/<slug>.md` (keep only `Problem`, `Non-goals` and `C-n` on a lightweight brief).
* **Keep IDs stable and separated:** give each requirement (`R-1`, `R-2`...) and merge-checkable constraint (`C-1`, `C-2`...) a permanent ID for stories to link by ID. Keep merge-time constraints (`C-n`) separate from post-launch success measures.

## Check and hand off

* **Run a fresh-reader check on full PRDs** before finalizing or splitting into stories: launch a `general-purpose` subagent with only the PRD text and have it state the problem, users, success measures and non-goals. Skip it by default on a 10–15 line lightweight brief for a small or short-lived app unless the person asks.
* **Fix gaps and broken rules:** fix wording settled by the person's answers; bring open product gaps to them. Check the PRD against the template's broken-rules list (checking staleness against shipped stories or results yourself, since the subagent sees only the PRD).
* **Offer `story` when agreed** to split requirements into user journeys, each linking back to `R-n` IDs without restating them.

## Reviewing an existing PRD

Run the **Check** steps above, list each broken rule with its fix, and state whether it is ready to split into stories. Change nothing without its owner's yes.
