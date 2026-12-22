---
name: adr
description: "Use this skill whenever a decision must outlive the conversation: a choice costly to reverse (a library, a data shape, a boundary, a new repository), a risk accepted without a test, or an alternative rejected. Use it on: 'adr', 'capture this adr', 'this is an architecture decision', 'record this decision', 'document why we picked X over Y', 'we're going with X instead of Y', 'we accept that risk'. The talk-it-through skill calls it for each hard-to-undo choice the person makes. Writes one decision record under docs/adr/ with the person's reasons, the rejected alternatives and the test that detects the hazard. Not for weighing an approach before it is chosen, which is the talk-it-through skill."
---
# ADR

An ADR (architecture decision record) is one Markdown file under `docs/adr/` saying what was decided, why, and what it gave up. The decision is the person's: you write it down, you do not make it.

Write it when the decision is made, not at the end of the story.

## Get the reasons

Never record a reason the person has not given or confirmed. Record only alternatives, mechanisms and measurements that the person or your feedback named.

* **A decision already made** (including during pairing or a spike): draft the three points—why this, what it gives up, and why not the obvious alternative (marking any missing point `unknown`)—and ask the person to confirm or correct them.
* **Include feedback in the same message** when you see something important (each point with its mechanism): an unnamed tradeoff, an overlooked alternative, an untested hazard, or a reason that contradicts the code. After they answer, record any kept points under "Alternatives rejected" or "What it gives up", tagged `(agent note)`.
* **An open decision:** if the choice has not been made yet, invoke the `talk-it-through` skill to weigh options first; record the ADR once the person chooses.
* **The person defers:** record the agent's reason under **Decision**, noting that the person deferred to the agent's recommendation.
* **No reasons given:** if the person still wants the decision recorded without giving reasons, mark the reasons `unknown` and write the file. If they decline to record it, carry on with the work.

## Where it goes

* **The file:** `docs/adr/<decision-name>.md`, short and kebab-case, like `use-redis-for-rate-limiting.md`. Where the repository already keeps its ADRs elsewhere, or numbers them, follow what is there (note: the session-start hook auto-indexes `docs/adr/` only). Use the PRD's and story's terms in the title and file name when present.
* **Committing:** don't commit unless asked, and never switch branches with uncommitted changes.
* **An existing ADR it contradicts:** leave the old file in place, name it on the new one's `Supersedes:` line, and add `Superseded by: <new path>` to the old one.

## Write it like this

Match the example's sections and brevity.

* **Short form:** the default.
* **Long form:** when the decision accepts a hazard, follows an incident, or changes a cross-system boundary (`The problem`, `What it buys`); read [references/long-form.md](references/long-form.md) and match it. Leave out any section with nothing to say.
* **Detector:** the test that fails when the decision is broken, or the test the change will add and what it asserts. When no test can detect it, write `none` and what a reader would have to watch instead.
* **Metadata lines:** include `Story:` when tied to a story issue, and `Supersedes:` when replacing an earlier ADR (omit either when `none`).

```markdown
# Cap previews at one render per editor tab, not a timeout

**Decision:** Each editor tab makes at most one render call at a time, and a soft limit caps calls
across the site. A timeout cannot work: it bounds how long one call takes, and the outage came from
how many ran at once on a worker pool of 5.

**Detector:** `tests/test_render.py::test_one_render_per_tab` asserts one call per request and that
the over-limit call is refused. It does not assert the cap number, which is not measured yet.

## Alternatives rejected
- A timeout: already 30 s, and it did not prevent the outage.
- A strict global limit: the add-on cache has no atomic counter.

## What it gives up
- The site-wide limit is soft; it can briefly allow a few calls over the cap.

**Story:** #41.
```
