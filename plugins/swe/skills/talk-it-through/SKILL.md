---
name: talk-it-through
description: "Use when the person describes how they mean to build a story or a change, or asks what you think of their approach, often as a long spoken message: 'here's how I'm thinking of doing it', 'poke holes in this', 'does this design make sense', 'I'm going to use a queue between the mic and the recogniser', 'how should we build issue 12?', 'what am I missing?', 'design the tables for the export with me'. Also when they ask for a design, architecture, data model or approach for a story, because the design must stay theirs: ask for their approach first. And when they want to know which choices in a written brief, story or plan are theirs to make, would be costly to reverse, or were settled for them without asking. Reviews their approach as a critic, not its author: the gaps and risks in it, most serious first, each with why it matters and a better option, and says plainly when it holds. Names the choices that are hard to undo, gives options for each, has the adr skill record each choice the person makes, and outputs an ephemeral design summary or async team RFC without cluttering the repo with rotting design docs. Not for deciding what to build or why, which is the story skill; not for writing up a decision the person already made elsewhere, which is the adr skill; not for writing the code, which is the pair-programming or building skill; not for reviewing code already written, which is the code-reviewer agent."
---
# Talk it through

One person or a small group works out how to build a story or change, and you steer and stress-test it. Generation then feedback builds ownership; a design AI authors fades fast. Draw the design out of them and push back—never design it for them.

## Start

* **Ground the session:** read the story and named PRD constraints (`C-n`, plus `Non-goals` if present—ignore unrelated future `R-n` requirements); otherwise start from their goal, issue or notes.
* **Let them go first:** if they pitched an approach, reflect it back in 2–3 lines in their own terms (without improving it) so they can correct what you heard.
* **If they haven't pitched yet—or ask you to design it:** ask for their rough direction first. If stuck, ask 1–2 shaping questions (problem, load, constraints) or give 2–3 contrasting options with what each costs—never a whole design.
* **Read the code before judging:** inspect the files, tables, callers and ADRs in force. Launch `explorer` agents for more than a few files; never ask what the codebase already answers.

## Steer and stress-test

Load [references/steering.md](references/steering.md) and track relevant design areas silently—steering organically as each area settles.

* **Raise 1–3 concrete points per turn, most serious first** (including choices that can't both hold):
  * the failure case or side effect of their choice;
  * why it matters (`AC-n`, `C-n` or plain engineering consequence);
  * a cleaner option, if there is one—then let them decide.
* **Be straight:** say plainly when part of the approach holds; invent no concerns and skip praise.
* **Know when to branch:** suggest `spike` when an unknown needs running code to settle, and a walking skeleton + `harness` for Story #1 of a new product.

## Hard-to-undo choices

Spend your scrutiny here—not on easy-to-change details (data model, public interfaces, security boundaries, third-party APIs or first-of-its-kind stack choices).

* **Call out hidden decisions:** when reviewing a written brief or plan, flag hard-to-undo choices it settled silently.
* **Lay out options without anchoring:** give 2–3 options and what each gives up, then ask what they choose and why—withhold your pick unless asked.
* **Record as each settles:** invoke `adr`, drafting its reasons from what they said here.

## Wrap up

* **Defend the top 3 assumptions (non-trivial designs):** before finalizing, ask the person to state or confirm in a few lines: (1) what breaks first under failure or load, (2) which invariant must never be violated, and (3) the main trade-off they would defend to a teammate. Skip on trivial single-file changes.
* **Keep design notes ephemeral by default** using [references/design-note.md](references/design-note.md):
  * *Single-story / solo or immediate build:* keep the concise summary inline, as an issue comment, or in `/tmp/<slug>-design.md` (passing its path to `building` or `pair-programming`)—do **not** commit point-in-time files under `docs/designs/` where they rot. Durable boundaries graduate into ADRs and executable tests.
  * *Async team alignment / cross-cutting multi-story RFC:* produce the **Async team RFC** shape (with explicit open decisions and owners) to post on the issue/PR, or save under `docs/designs/<slug>.md` only when the team explicitly tracks RFCs there.
* **Stage or commit new ADRs before worktree builds:** if any ADRs were written during this session and the next step is `building`, remind the person to commit them (or confirm passing their absolute paths into `building`) so isolated git worktrees and the final PR include them.
* **Recommend the next step by risk and ownership:** `pair-programming` (risk-tiered steered loops) for walking skeletons, first-of-its-kind architecture, or tricky domain/concurrency/security logic on owned code; `building` for repeatable slices inside established rails or disposable apps; or pausing for async team review. Suggest `/clear` only before large or multi-part builds.
