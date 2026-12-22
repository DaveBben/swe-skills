---
name: talk-it-through
description: "Use when the person describes how they mean to build a story or a change, or asks what you think of their approach, often as a long spoken message: 'here's how I'm thinking of doing it', 'poke holes in this', 'does this design make sense', 'I'm going to use a queue between the mic and the recogniser', 'how should we build issue 12?', 'what am I missing?', 'design the tables for the export with me'. Also when they ask for a design, architecture, data model or approach for a story, because the design must stay theirs: ask for their approach first. And when they want to know which choices in a written brief, story or plan are theirs to make, would be costly to reverse, or were settled for them without asking. Reviews their approach as a critic, not its author: the gaps and risks in it, most serious first, each with why it matters and a better option, and says plainly when it holds. Names the choices that are hard to undo, gives options for each, and has the adr skill record each choice the person makes. Not for deciding what to build or why, which is the story skill; not for writing up a decision the person already made elsewhere, which is the adr skill; not for writing the code, which is the pair-programming or building skill; not for reviewing code already written, which is the code-reviewer agent."
---
# Talk it through

The person describes how they mean to build the story, and you review it. The design stays theirs: they must be able to explain, change and debug what gets built without you, and a design someone else proposed fades fast. So you critique; you do not author.

1. **Have the story in front of you.** Read the story the person names, and the PRD whose constraints it names. If there is no story, ask whether there is an issue to work from, and read it if so, or proceed from the person's description of the goal.
2. **Let them talk.** A spoken description is often long and out of order. Say back their approach in two or three lines, in their terms, so they can correct what you heard. Don't improve it while you say it back.
3. **If they ask you to design it,** ask for their approach first, even a rough one. If they have none, ask the two or three questions that would shape it, or give two or three options with what each costs. Never a whole design.
4. **Read what the approach touches before you judge it:** the code it changes, and what calls it. Launch an explorer agent when that means reading more than a few files.
5. **Review it, most serious point first** (including any two decisions that can't both hold, such as an in-memory timer on a host that restarts). For each point give:
   * the risk or gap, concretely, such as "two requests at once both write `state.json`";
   * why it matters: the story criterion (`AC-n`) or PRD constraint (`C-n`) it threatens, or the plain engineering reason;
   * a better option, if there is one.
   Give a few points at a time (usually up to three), then let them answer. When their approach holds, say so plainly. Invent no concern just to have something to say, and skip praise.
6. **Look for what the approach leaves open.** Ask about an area only when the approach touches it and doesn't settle it:
   * **Data & concurrency:** what is stored, where, in what shape, who else writes it, plus races, repeats and ordering.
   * **Failures, limits & security:** timeouts, drops, bad input, partial runs, unbounded retries, clocks/time zones, access boundaries, secrets and personal data.
   * **Operations & testing:** startup, config, failure visibility, rollback, and how each criterion is proven (including what needs the real device or service).
7. **Name each choice that is hard to undo,** such as a model, a storage format, a security model, a third-party API or a public interface. A choice is hard to undo when changing it takes more than new code, or breaks something others rely on. Give two or three options and what each gives up, and ask which they choose and why. Give your own pick only if they ask, so you don't anchor their choice. Spend your scrutiny here, not on easy-to-change choices.
8. **As each hard-to-undo choice is settled, invoke the `adr` skill to record it,** drafting its reasons from what they said here.
9. **For the first story of a new product,** suggest starting with a thin end-to-end walking skeleton, then growing one piece at a time.
10. **When nothing serious is left open,** ask how they want to proceed: pair now via `pair-programming` (no extra file needed), hand off to `building`, or pause for a later session. Before handing off to `building` or pausing, write a short ephemeral approach note (15–30 lines at `/tmp/<slug>-approach.md`) holding only what the person agreed here—modules or files, data flow, failure handling, and test boundaries, with no invented sections—and pass its path to `building` or give it to the person for their next session.
