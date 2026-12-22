---
name: spike
description: "Use first, instead of investigating or experimenting in this conversation, whenever a question has to be settled by trying before something is decided or built, or a spike is to be framed, filed, reviewed or recorded: measuring something against a real API or database, trying whether two systems work together or whether something locks, loses data, breaks or scales, comparing settings or approaches by running them, timing or load-testing, checking how a library or API really behaves in a case that matters, or a throwaway prototype, clickable mock or mock-up of a page or email to react to. People say 'try it', 'find out whether', 'measure', 'does it actually', 'proof of concept', 'mock up', 'throwaway', 'write a spike for whether Postgres full-text search is fast enough', 'create a spike ticket that blocks the export story', 'is this spike well framed' or 'what do we need to learn about the Stripe API before we commit'. Also when the story or talk-it-through skill meets an unknown that could change a criterion or a hard-to-undo choice. Not for a fact one document, the source or one read-only command answers, which an explorer agent finds; not for the real change; not for debugging why something already broke. Agrees the spike's four frame lines with the person, runs it now or files it as a ticket blocking the work it unblocks, launches subagents to do the investigation in a scratch directory, and records what they found."
---
# Spike

A spike is a timeboxed question whose answer changes a decision. When a document, the source or one read-only command answers it, there is no spike: launch an `explorer` agent instead and say so briefly. This skill agrees the question with the person and records the answer. Subagents do the investigation, so the digging stays out of this conversation.

1. **Frame it with the person in four lines,** because a spike with no decision behind it or no bar to miss answers nothing:

   ```text
   Decision: pass → <next step>; fail → <next step>
   Question: <a falsifiable outcome with its bar, plus data size, load and environment where the question depends on them, such as "under 200 ms at 1,000 rows on staging">
   Finish line: <the signal that answers it, or the person's verdict where only they can judge>
   Timebox: <if run now: attempts, minutes or spend limit; if filed for later: a short cap, e.g. 1–3 days>
   ```

   Propose each line with your recommendation and let the person change it. For a new third-party API or platform, take the questions from [references/integration.md](references/integration.md). For a throwaway UI/UX clickable mock, skip a numeric bar: set `Question` to the screens and flows to react to, `Finish line` to the person clicking through on desktop/mobile to lock or revise rules, and `Timebox` to a short build cap.
2. **Check the frame.** Fix each failure with the person:
   * pass and fail lead to the same next step;
   * no result could miss the bar (not applicable to a throwaway UI/UX mock where the person's verdict is the finish line);
   * a performance, scale or data-dependent question uses toy data or omits size, load or environment;
   * it holds several independent questions (split into separate spikes);
   * the question will not fit the timebox;
   * it ships a real user-facing feature rather than throwaway learning code or an unwired mock (make it a story instead).
3. **Ask whether to run it now or file it for later.** For later, file it as a ticket labelled `spike` in the team's tracker (or save it where the person says if there is no tracker), holding the four lines and referencing the story it unblocks (as a blocking link where supported), then stop until someone picks it up. When the answer could kill the idea, write the rest of the stories after it.
4. **Run it via `spike-runner` agents** so scripts and raw output stay out of context:
   * If the spike needs external credentials, accounts or writes to live systems, ask what it may use before launching.
   * Launch one agent per independent question in one message so they run in parallel; compare approaches inside one agent so they share the same measurement.
   * Pass each agent its four lines, the repository path, and any granted permissions.
   * For a trivial local check (or if the agent cannot be launched), ask whether to run a small check inline or stop.
5. **Record the finding** on the ticket (or in the message when run now): outcome against the bar, what it was measured on and how that differs from production, surprises, dead ends, decisions made without the person, and what remains open. Claim only what was measured. Bring the person anything a subagent flags for them. A spent timebox is `inconclusive`: offer to extend it by a stated amount, drop it, or defer it, with your recommendation.
6. **Take the answer back to the decision it blocks.** Update the story or invoke the `adr` skill as needed, file any new user-facing follow-up via the `story` skill, and close the spike ticket if one was filed. Spike code stays throwaway: never merge it.

To review a spike someone wrote, check it against step 2 and list each broken rule with its fix. Change nothing without its owner's yes.
