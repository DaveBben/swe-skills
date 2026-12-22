---
name: prd
description: "Use first, before any story, plan, or code, when a new multi-journey or team product—or a major capability spanning several user journeys—needs its problem, users, goals, scope, constraints, and success measures agreed, or when an existing PRD is to be reviewed or updated ('write a PRD for X', 'what are we building and why', 'is this PRD ready to break into stories', 'what is missing from the PRD in docs/', 'we are dropping a user group from the product'). Not for a small personal app, single feature, or single journey (use `story`); not for splitting an agreed PRD into stories (use `story`); and not for implementation design (use `talk-it-through`)."
---
# PRD

A PRD defines the boundaries of a multi-journey or team product, or a major capability spanning several user journeys. It holds no acceptance criteria and no technical design—each requirement later splits into stories via `story` so details never drift apart.

## 1. Check fit and gather context

* **Confirm a PRD is warranted:** for a small personal app or a single feature, say so briefly and offer to go straight to `story` on their yes (capturing a few constraints inline there if needed).
* **Start from existing material:** read any brief, thread, or existing PRD first—update an existing PRD rather than creating a duplicate.
* **Check reality:** where the product already exists, inspect real usage, behavior, and data first. Branch to `spike` for any unknown that requires running code to answer.
* **Mock new UIs early:** for a new UI or non-obvious user flow, offer a throwaway clickable mock via `spike` before locking requirements.

## 2. Agree and draft

* **Work in focused rounds:** group related choices (users, goals, non-goals, requirements, constraints, success measures).
* **Open before closed:** ask open discovery questions (problem, users, goals) without leading options. For bounded choices, present options, what each rules out, and your recommendation.
* **Never invent facts:** mark unanswered users, numbers, or needs `unknown` along with who can answer them.
* **Write using [prd-template.md](prd-template.md):** save where the person asks, otherwise `docs/prd/<slug>.md`.
* **Keep IDs stable and separated:** assign permanent IDs to requirements (`R-1`, `R-2`…) and merge-checkable constraints (`C-1`, `C-2`…) so stories link by ID. Keep merge-time constraints (`C-n`) strictly separate from post-launch success measures.

## 3. Check and hand off

1. **Run a fresh-reader check:** launch a read-only `explorer` with only the PRD file path and ask it to restate the problem, users, goals, constraints, non-goals, and success measures, flagging unexplained terms or contradictions.
2. **Audit against the template:** check the PRD against the "Rules a PRD breaks" list in [prd-template.md](prd-template.md), checking staleness against shipped code or tickets yourself.
3. **Resolve gaps:** fix wording already settled by the person's answers; bring open product decisions back to them.
4. **Hand off:** once agreed, offer `story` to slice requirements into user journeys linked by `R-n` ID.

## Reviewing an existing PRD

Run step 3 above, list every broken rule with its fix, and state whether the PRD is ready to split into stories. Do not edit the document without its owner's yes.
