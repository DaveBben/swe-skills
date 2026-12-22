---
name: adr
description: "Use this skill whenever a decision must outlive the conversation: a choice costly to reverse (a library, a data shape, a boundary, a new repository), a risk accepted without a test, or an alternative rejected. Use it on: 'adr', 'capture this adr', 'this is an architecture decision', 'record this decision', 'document why we picked X over Y', 'we're going with X instead of Y', 'we accept that risk'. The talk-it-through skill calls it for each hard-to-undo choice the person makes. Writes one decision record under the repository's ADR directory (default docs/adr/) with the person's own rationale, the rejected alternatives and an executable detector check. Not for weighing an approach before it is chosen, which is the talk-it-through skill."
---
# ADR

An ADR (architecture decision record) is one Markdown file saying what was decided, why in the person's own reasoning, what it gave up, and what automated check detects breaking it. The decision is the person's: you write it down so they can defend it later; you do not own it for them.

Write it when the decision is made, not at the end of the story.

## Require human-defendable reasons

Never finalize an ADR with `unknown` reasons or an unarticulated deferral to the agent—that creates the illusion of ownership while baking in cognitive debt. Record only alternatives, mechanisms and measurements named in the conversation.

* **A decision already made** (including during pairing or a spike): draft the three points—why this, what it gives up, and why not the obvious alternative—and ask the person to confirm or rewrite in their own words.
* **Include feedback in the same message** when you see something important (each point with its mechanism): an unnamed tradeoff, an overlooked alternative, an untested hazard, or a reason that contradicts the code. Record any kept points under "Alternatives rejected" or "What it gives up", tagged `(agent note)`.
* **An open decision:** invoke `talk-it-through` to weigh options first; record the ADR once the person chooses.
* **If the person defers or declines to state a reason:** give a two-sentence mechanism and trade-off, and ask them to state in one line what trade-off they are accepting. If they still defer (for example, pending team sign-off), write the file explicitly marked `**Status:** provisional — needs owner rationale before finalizing` rather than recording a finalized ADR with `unknown` reasons.

## Where it goes

* **The file:** `<adr_dir>/<decision-name>.md`, short and kebab-case, like `use-redis-for-rate-limiting.md`. Follow the repo's existing ADR directory (`adr_dir` in `.swe.json`, else an existing `docs/adr/`, `doc/adr/`, `docs/decisions/`, `doc/architecture/decisions/`, or `adr/`; default `docs/adr/`). The session and subagent hooks auto-index all of these into both the main session and launched subagents. Use the PRD's and story's terms in the title and filename.
* **Committing:** don't commit unless asked, and never switch branches with uncommitted changes—but if `building` will launch git worktrees next, remind the person to commit or pass the ADR path so worktrees and the PR include it.
* **An existing ADR it contradicts:** leave the old file in place, name it on the new one's `Supersedes:` line, and add `Superseded by: <new path>` to the old one.

## Write it like this

Match the example's sections and brevity.

* **Short form:** the default.
* **Long form:** when the decision accepts a hazard, follows an incident, or changes a cross-system boundary (`The problem`, `What it buys`); read [references/long-form.md](references/long-form.md) and match it. Leave out any section with nothing to say.
* **Detector (executable whenever possible):** name the automated test, lint/import rule, schema constraint or CI check that fails if the decision is broken—or the exact check this change will add (using `harness` if a new structural rule is needed). Write `none` only when no automated check is technically feasible, naming what a human reviewer must watch instead.
* **Metadata lines:** include `Status: provisional — ...` only when unowned/pending; include `Story:` when tied to an issue and `Supersedes:` when replacing an earlier ADR (omit when `none`).

```markdown
# Cap previews at one render per editor tab, not a timeout

**Decision:** Each editor tab makes at most one render call at a time, and a soft limit caps calls
across the site. A timeout cannot work: it bounds how long one call takes, and the outage came from
how many ran at once on a worker pool of 5.

**Detector:** `tests/test_render.py::test_one_render_per_tab` asserts one call per request and that
the over-limit call is refused (executable in `fast_check_cmd`).

## Alternatives rejected
- A timeout: already 30 s, and it did not prevent the outage.
- A strict global limit: the add-on cache has no atomic counter.

## What it gives up
- The site-wide limit is soft; it can briefly allow a few calls over the cap.

**Story:** #41.
```
