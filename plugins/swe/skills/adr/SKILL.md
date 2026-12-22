---
name: adr
description: "Use whenever a decision must outlive the conversation: a hard-to-undo choice (library, stack, data shape, architecture boundary, new repository), an accepted risk, or a rejected alternative ('adr', 'capture this adr', 'record this decision', 'write an ADR', 'document why we picked X over Y', 'we are going with X instead of Y', 'we accept that risk'). Also invoked by `talk-it-through` as hard-to-undo choices settle. Writes a concise decision record in the repository's ADR directory with the person's own rationale, rejected alternatives, and an executable detector check. Not for weighing options before a choice is made (use `talk-it-through`)."
---
# ADR

An ADR (architecture decision record) is one short Markdown file capturing what was decided, why in the person's own reasoning, what it gives up, and what automated check detects breaking it. Write it when the decision is made, not at the end of a build.

## 1. Capture human-defendable rationale

The decision belongs to the person—never finalize an ADR with `unknown` reasons or unarticulated deference to an agent. Record only reasons, alternatives, and measurements stated or confirmed in the conversation.

* **Decision already made** (including during pairing or a spike): draft three points—why this, what it gives up, and why not the obvious alternative—and ask the person to confirm or rewrite them in their own words.
* **Include critique in the same message:** if you spot an unnamed trade-off, overlooked alternative, untested hazard, or a stated reason contradicted by the code, raise it with its mechanism right there. Record any points the person keeps under `Alternatives rejected` or `What it gives up`, tagged `(agent note)`.
* **Open decision:** invoke `talk-it-through` to weigh options first, then write the ADR once the person chooses.
* **Deferred rationale:** if the person declines to state a reason, explain the mechanism and trade-off in two sentences and ask for one line on the trade-off they accept. If they still defer (for example, pending team sign-off), write the file marked `**Status:** provisional — needs owner rationale before finalizing` instead of finalizing with `unknown`.

## 2. Place and maintain the file

* **Path:** `<adr_dir>/<kebab-case-name>.md` (e.g., `use-redis-for-rate-limiting.md`), using `adr_dir` from repo config, else the repo's existing ADR folder, defaulting to `docs/adr/`. Use the PRD's and story's domain terms in the title and filename.
* **Superseding:** when a new decision contradicts an existing ADR, leave the old file in place, reference it on the new file's `**Supersedes:**` line, and add `**Superseded by:** <new path>` to the old file (session and subagent hooks automatically exclude superseded ADRs).
* **Git hygiene:** do not commit unless asked, and never switch branches with uncommitted changes.

## 3. Write it cleanly

* **Short form (default):** follow the example below.
* **Long form:** when accepting a hazard, responding to an incident, or shifting a cross-system boundary, read [references/long-form.md](references/long-form.md) to add `The problem` and `What it buys`. Omit empty sections.
* **Detector (executable whenever possible):** name the automated test, lint/import rule, schema constraint, or CI check that fails if the decision is broken—or the check this change will add (using `harness` for a new structural rule). Write `none` only when no automated check is feasible, naming what a human reviewer must verify instead.
* **Optional metadata:** include `**Status:** provisional — …` only when pending rationale, `**Story:**` when tied to an issue, and `**Supersedes:**` when replacing an earlier ADR (omit any that don't apply).

```markdown
# Cap previews at one render per editor tab, not a timeout

**Decision:** Each editor tab makes at most one render call at a time, with a soft site-wide cap.
A timeout cannot work: it bounds single-call duration, while the outage came from concurrent calls
filling a 5-worker pool.

**Detector:** `tests/test_render.py::test_one_render_per_tab` verifies one call per request and
refusal above the cap (run by `fast_check_cmd`).

## Alternatives rejected
- A timeout: already 30 s, and it did not prevent the outage.
- A strict global limit: the add-on cache has no atomic counter.

## What it gives up
- The site-wide limit is soft and can briefly allow a few calls over the cap.

**Story:** #41.
```
