# Shareable design note

A short summary (roughly 20–40 lines) of what was agreed in the conversation—shareable with teammates and usable directly by `pair-programming` or `building`.

## Rules

* **Where it goes:** `docs/designs/<slug>.md` by default, or wherever the person says (follow any existing design-doc location in the repository). Don't commit unless asked.
* **Only what was agreed:** record only modules, flows, failure handling, rollout notes, test boundaries and risks actually discussed. Omit any section that didn't come up—never invent details, fill in blanks or write "no concern here" padding.
* **Link, don't copy:** link the story/issue, PRD constraints (`C-n`) and any ADRs (`docs/adr/...`) created; don't restate their contents.
* **Point-in-time record:** a design note captures the agreed starting shape for one story or change, not a living architecture doc. Once built, the repository's code, tests and ADRs are the source of truth—never treat an older design note as binding on later stories.
* **Confirm before wrapping up:** show the note to the person or group so they can correct anything before sharing or building.
* **Optional diagram:** include a small Mermaid diagram only when it clarifies a flow or state machine they worked out—never as filler.

## Shape

Keep only the headings that have something concrete to say:

```markdown
# <Title>

**Input:** <story issue/link, PRD constraints (`C-n`), or 1-line goal> · **Date:** <YYYY-MM-DD> · **Scope:** point-in-time design note for this change
**ADRs:** <links to docs/adr/*.md created or in force, if any>

## Approach
- <2–4 bullets: modules/files touched or added, responsibilities and key data flow>

## Failure handling & limits
- <concrete cases agreed: partial writes, timeouts, retries, races, security boundaries>

## Rollout & operations
- <only if discussed: migration order, rollback, flags, key logs/metrics>

## Testing boundaries
- <cheapest test level per risk, fast local check command, any executable `C-n` fitness checks, what is real vs. faked, and what needs a live or manual check>

## Open risks & unknowns
- <risk or unknown> — <owner or spike to settle it>
```
