# The story interview

The person knows what they want, but rarely in concrete terms. Draw it out with real cases and examples they correct. Each answer fills a part of the story, shown in brackets.

## How to ask

* **Keep turns focused:** ask one open question at a time, or group 2 to 3 closely related bounded questions, short and in the person's words, with no jargon.
* **Open before closed.** Ask who, what and why open, with no options and no recommendation, because an offered answer anchors theirs.
* **The past before the hypothetical.** "Tell me about the last time" beats "would you want". For something new, ask about the nearest workaround they use today.
* **Recommend only a bounded choice,** such as what happens on an edge case. Word it so "yes" accepts it, and say what the other option would change.
* **Follow up on every vague answer:** ask for one real example, with real values.
* **Mock new screens before locking criteria.** For a new UI screen or non-obvious user flow, offer a quick throwaway clickable HTML/UI mock via the `spike` skill before freezing Given/When/Then criteria, so the person reacts to a real layout on desktop or mobile instead of prose.
* **Ask why again** when an answer names a solution, such as "add a cache". Once or twice, not five times.
* **Say when a word could mean two things,** and ask which: does "account" mean the customer or the user?
* **Hold back a question that depends on one still open.**
* **Treat "N/A" and "I don't know" differently.** If the person says a topic does not apply, omit it and skip its follow-ups; if they don't know, mark it `unknown` with who can answer it.

## Topics to cover, in rough order

Skip anything already answered by a PRD, ticket or earlier message, and adapt past-tense prompts for brand-new features:

1. **Context & role** `[context, role]` — the last real case step by step (or nearest current workaround), who does it, and who else is affected or must approve.
2. **Goal, cost & visible change** `[I want, so that, success]` — what they are trying to get done, what the current way costs (time, errors, money; push here if vague), and what visible change proves it worked.
3. **Rules, real examples & side effects** `[Given/When/Then]` — what must always be true, one concrete example with real values per rule, variations where the same action gives a different result, and any side effects (messages, records, notifications).
4. **Applicable edges** `[edge criteria]` — batch relevant ones briefly with your recommended answer and skip any that cannot arise: nothing there; too many; halfway failure; unauthorised actor; concurrent actions; expiry or late arrival. (`story-reviewer` checks deeper edges next.)
5. **Risks** `[criteria, open questions]` — what could go badly a month after shipping; let the person answer before adding risks they missed.
6. **Scope & order** `[out of scope, order]` — what is out of scope or can wait; if multiple journeys emerge, which ships first.
7. **Read-back** `[all]` — state back the user story line, each rule with its example, and what it will not do, then ask what is wrong or missing.

Stop when the read-back turns up nothing new, or the person says to write it now; mark each gap left `unknown`, with who can answer it.
