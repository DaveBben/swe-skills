# Design note and async RFC

A brief summary (roughly 15–35 lines) of what was agreed in `talk-it-through`. Keep single-story notes ephemeral so the repository doesn't accumulate rotting design docs; add the async RFC header only when teammates need to weigh in asynchronously.

## Where it goes

* **Single story or immediate build (default):** keep inline in chat, post on the story issue, or save to `/tmp/<slug>-design.md` to hand off to `pair-programming` or `building`. Do not commit point-in-time design notes to `docs/designs/`—durable decisions live in ADRs and executable tests.
* **Cross-cutting team RFC:** post to the team's issue, PR, or RFC tracker—or save to `docs/designs/<slug>.md` (or the repo's existing RFC folder) only when the team explicitly tracks RFCs there. Never commit unless asked.

## Rules

* **Record only what was agreed:** omit any section that didn't come up—never pad with filler.
* **Link, don't copy:** reference the story/issue, `C-n` constraints, and ADR paths instead of restating them.
* **Point-in-time handoff:** once built, the code, tests, and ADRs are the source of truth.
* **Optional diagram:** add a small Mermaid diagram only if it clarifies a flow or state machine worked out in the session.

## Ephemeral design note

```markdown
# <Title>

**Input:** <story issue/link, C-n constraints, or 1-line goal> · **Date:** <YYYY-MM-DD>
**ADRs:** <paths to ADRs created or in force, if any>

## Approach
- <2–4 bullets: modules/files touched or added, responsibilities, and key data flow>

## Key invariants & assumptions defended
- <what must never be violated, what breaks first, and the main trade-off accepted>

## Failure handling & limits
- <agreed handling for partial writes, timeouts, retries, races, and security boundaries>

## Testing boundaries
- <cheapest check per risk, fast check command, executable C-n checks, real vs. fake boundaries, browser/manual checks>

## Open risks & unknowns
- <risk or unknown> — <owner or spike to settle it>
```

## Async team RFC block (add at the top only when seeking async review)

```markdown
## Decisions needed from the team
- **D-1:** <question> — Proposed: <option A> (gives up <X>) vs. <option B> (gives up <Y>) — Owner: <name> — By: <date or "before build">

## Already settled (ADRs)
- <ADR path or link> — <1-line trade-off accepted>
```
