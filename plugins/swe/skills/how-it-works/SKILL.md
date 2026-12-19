---
name: how-it-works
description: "Use when a story's acceptance criteria all pass and how the system works is to be written down or brought up to date, or when the person asks for the architecture or design document of what was built: 'write up how it works', 'update the architecture doc', 'document what we built', 'the story is done, what does the doc need now?'. Drafts or updates one short document, docs/architecture.md, from the code as built: the components, how a request flows through them, where data lives, what happens on failure, and links to the decision records. Every claim cites the file and line that shows it, and the person corrects the draft. Not for designing something before it is built, which is the talk-it-through skill; not for a story, which is the story skill; not for explaining one piece of code in conversation."
---
# How it works

When a story works, write down how the system now works, from the code as built. A design written before the code drifts from it; this one is read off the code, so it can be checked. It is the lasting picture of the whole system, which no single story or issue gives.

1. **Read the code as it is now,** not the story or the plan. Launch explorer agents, one per component, when there are more than a few. Trace one real request from where it enters to where it ends.
2. **Read the document there is,** `docs/architecture.md`, or what the person names. Update it in place; write no second one. Read `docs/decisions/` too.
3. **Write or update it, one page plus one short section per component:**
   * **Components:** each part, its job in one line, and its files.
   * **A request, start to end:** the path one real request takes, step by step, each step with its `file:line`. A Mermaid sequence diagram helps when more than three parts talk.
   * **Data:** what is stored, where, in what shape, and who writes it.
   * **Failures:** what happens when each outside part is down or slow, and what the user sees.
   * **Decisions:** a link to each record in `docs/decisions/`, with one line on what it settled.
4. **Cite every claim with the `file:line` that shows it.** Leave out what you could not find in the code, and list it as a question for the person.
5. **Show the person what changed, and ask them to correct it.** Ask them to explain one part in their own words first, such as how a request reaches its reply, then check their account against the document. Where they differ, find out from the code which is right, and fix the one that is wrong.
6. **Commit it with the story's merge request,** so the document and the code it describes merge together.
