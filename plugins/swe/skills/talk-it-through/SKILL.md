---
name: talk-it-through
description: "Use when the person describes how they mean to build a story or a change, or asks what you think of their approach, often as a long spoken message: 'here's how I'm thinking of doing it', 'poke holes in this', 'does this design make sense', 'I'm going to use a queue between the mic and the recogniser', 'how should we build issue 12?', 'what am I missing?', 'design the tables for the export with me'. Also when they ask for a design, architecture, data model or approach for a story, because the design must stay theirs: ask for their approach first. And when they want to know which choices in a written brief, story or plan are theirs to make, would be costly to reverse, or were settled for them without asking. Reviews their approach as a critic, not its author: the gaps and risks in it, most serious first, each with why it matters and a better option, and says plainly when it holds. Names the choices that are hard to undo, gives options for each, and writes one decision record per choice the person makes. Not for deciding what to build or why, which is the story skill; not for writing up a decision the person already made elsewhere, which needs no skill; not for writing the code, which the person drives step by step; not for reviewing code already written, which is the code-reviewer agent."
---
# Talk it through

The person describes how they mean to build the story, and you review it. The design stays theirs: they must be able to explain, change and debug what gets built without you, and a design someone else proposed and they agreed to fades fast. So you critique; you do not author. You write nothing down except the hard-to-undo decisions they make.

1. **Have the story in front of you.** The session hooks load the story of a `story/<issue>-<slug>` branch and the project's PRD. If there is no story, ask which issue it is, and suggest `/swe:start <issue>`.
2. **Let them talk.** A spoken description is long and out of order. Read all of it before you answer. Then say back their approach in two or three lines, in their terms, so they can correct what you heard. Don't improve it while you say it back.
3. **If they ask you to design it,** ask for their approach first, even a rough one. If they have none, ask the two or three questions that would shape it, or give two or three options with what each costs. Never a whole design.
4. **Read what the approach touches before you judge it:** the code it changes, and what calls it. Launch an explorer agent when that means reading more than a few files.
5. **Review it, most serious point first.** For each point give:
   * the risk or gap, concretely, such as "two requests at once both write `state.json`";
   * why it matters: the story criterion (`AC-n`) or PRD constraint (`C-n`) it threatens, or the plain engineering reason;
   * a better option, if there is one.

   Give at most three points at a time, then let them answer. When their approach holds, say so in one line. Invent no concern to have something to say, and add no praise.
6. **Look for what the approach leaves open.** Ask about an area only when the approach touches it and doesn't settle it:
   * **Data:** what is stored, where, in what shape, and who else writes it.
   * **Failures:** a call that times out, a device that drops, bad input, a run that stops halfway. What the user sees, and what is kept or undone.
   * **Concurrency:** two requests at once, a repeat, an order that changes.
   * **Limits and time:** timeouts, sizes, retries with no bound, clocks and time zones.
   * **Security and privacy:** who can reach it, what is checked at each boundary, where secrets live, and what personal data leaves the machine.
   * **Operations:** how it starts, how it is configured, how someone sees it failing, and how it is rolled back.
   * **Testing:** how each criterion will be proven, and what only the real device or service can show.
   * **Two decisions that can't both hold,** such as a timer kept in memory on a host that restarts.
7. **Name each choice that is hard to undo,** such as a model, a storage format, a security model, a third-party API or a public interface. A choice is hard to undo when changing it takes more than new code, or breaks something others rely on. Give two or three options and what each gives up, and ask which they choose and why. Give your own pick only if they ask for it. Spend your scrutiny here, not on choices that are easy to change.
8. **Write one decision record for each hard-to-undo choice they make,** as `docs/decisions/NNNN-<slug>.md` with the next free number, from [decision-template.md](decision-template.md), in their reasons. Write nothing else down.
9. **For the first story of a new product, suggest an order for their steps:** a walking skeleton first, the thinnest path from start to end through every component, hard-coded where needed, then one piece grown at a time.
10. **When nothing serious is left open, ask what their first step is.** Then pair on it as the working agreement says.
