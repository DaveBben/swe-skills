---
name: adr
description: "Use this skill whenever a decision must outlive the conversation: a choice costly to reverse (a library, a data shape, a boundary, a new repository), a risk accepted without a test, or an alternative rejected. Use it on: 'adr', 'capture this adr', 'this is an architecture decision', 'record this decision', 'document why we picked X over Y', 'we're going with X instead of Y', 'we accept that risk'. The talk-it-through skill calls it for each hard-to-undo choice the person makes. Writes one decision record under docs/adr/ with the person's reasons, the rejected alternatives and the test that detects the hazard. Not for weighing an approach before it is chosen, which is the talk-it-through skill."
---
# ADR

An ADR (architecture decision record) is one Markdown file under `docs/adr/` saying what was decided, why, and what it gave up. The decision is the person's: you write it down, you do not make it.

Write it when the decision is made, not at the end of the story.

## Get the reasons

Never record a reason the person has not given or confirmed. Record only alternatives, mechanisms and measurements that the person or your feedback message named.

```text
Before recording <decision>, correct anything wrong:
1. Why this? <draft>
2. What are the tradeoffs? <draft>
3. Why not <the obvious route>? <draft>
```

* **A decision already made:** draft the three answers from the conversation and the code, writing "unknown" for any you cannot draft, and put them to the person in one message to correct.
* **An open decision:** send the block with the alternatives and the tradeoff they turn on in place of the drafts. The person's answer is the reasons.
* **The agent's own choice:** state the agent's reason, the obvious alternative and the tradeoff. Ask the person to confirm, change or replace the reason.
* **The person defers:** record the agent's reason, marked as the agent's, with the line "The person deferred to the agent's recommendation."
* **Feedback, only when there is some:** send one message before writing, each point with its mechanism: a tradeoff the answer did not name, an alternative nobody considered, a hazard accepted without a test, or a reason that does not hold against the code. After the person answers, record it under "Alternatives rejected" or "What it gives up", marked as the agent's.
* **No reasons given:** write no file. Say the decision is unrecorded, and carry on with the work.

## Where it goes

* **The file:** `docs/adr/<decision-name>.md`, short and kebab-case, like `use-redis-for-rate-limiting.md`. Where the repository already keeps its ADRs elsewhere, or numbers them, follow what is there. Use the PRD's and the story's terms in the title and the file name.
* **Commit it on its own** on the current branch. On the default branch, create a branch `adr/<decision-name>` first. Never switch the branch of a checkout with uncommitted changes; ask instead.
* **An existing ADR it contradicts:** leave the old file in place, name it on the new one's `Supersedes:` line, and add `Superseded by: <new path>` to the old one.

## Write it like this

Match the example's sections, order and density.

* **Short form:** the default.
* **Long form:** only when the decision accepts a hazard or follows an incident; read [references/long-form.md](references/long-form.md) and match it. Leave out a section with nothing to say.
* **Detector:** the test that fails when the decision is broken, or the test the change will add and what it asserts. When no test can detect it, write `none` and what a reader would have to watch instead.
* **Every ADR has a Story line,** the issue of the story that prompted it, or `none`, **and a Supersedes line.**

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
**Supersedes:** none.
```
