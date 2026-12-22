# Story interview guide

People know what they want, rarely in concrete edge-case terms. Draw out real examples they can react to and correct. Each topic maps to story sections shown in brackets.

## How to ask

* **Keep turns focused:** ask one open question at a time, or batch 2–3 closely related bounded choices. Use plain words from the person's domain.
* **Open before closed:** ask who, what, and why open—with no options or recommendation—so you don't anchor their thinking.
* **Past before hypothetical:** "walk me through the last time this happened" beats "what would you want?". For brand-new workflows, ask about the closest workaround used today.
* **Recommend only bounded choices:** on edge cases, word your recommendation so "yes" accepts it and state what the alternative changes.
* **Turn vague answers into examples:** whenever an answer uses fuzzy words, ask for one real case with real values.
* **Mock new screens early:** for a new UI or non-obvious flow, offer a throwaway clickable mock via `spike` before freezing `Given/When/Then` criteria so the person reacts to a real layout on desktop and mobile.
* **Probe solutions gently:** when they name a mechanism ("add a cache"), ask why once or twice to uncover the underlying need.
* **Catch overloaded words:** flag domain terms that could mean two things ("does *account* mean the organization or the signed-in user?").
* **Hold dependent questions:** don't ask follow-ups that depend on an unresolved choice.
* **Distinguish "N/A" from "I don't know":** drop topics that don't apply; mark unknowns `unknown` with who can answer them.

## Topics to cover

Skip anything already settled by a PRD, ticket, or prompt:

1. **Context and role** `[context, role]` — the last real case (or nearest workaround), who performs it, and who else is affected or must sign off.
2. **Goal, cost, and visible outcome** `[I want, so that, success]` — what they want to accomplish, what today's workaround costs (time, errors, money), and what visible result proves it worked.
3. **Rules, real examples, and side effects** `[Given/When/Then]` — what must always hold, one concrete example with real values per rule, variations where the same action produces a different outcome, and side effects (records, notifications, external calls).
4. **Relevant edges** `[edge scenarios]` — batch only the edges that can actually occur, with your recommended default: empty state, limits/overflow, halfway failure, unauthorized actor, concurrent actions, or time/expiry (`story-reviewer` probes deeper edges next).
5. **Risks** `[scenarios, open questions]` — ask what could go badly a month after launch before adding risks they missed.
6. **Scope and order** `[out of scope, slice order]` — what can wait, and if several journeys appear, which ships first.
7. **Read-back** `[all]` — summarize the story line, each rule with its example, and out-of-scope items, then ask what is wrong or missing.

Stop when read-back surfaces nothing new or the person says to write it now.
