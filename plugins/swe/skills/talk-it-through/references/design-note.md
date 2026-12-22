# Design summary and async RFC

A short summary (roughly 15–35 lines) of what was agreed in `talk-it-through`—ephemeral for single stories so the repository doesn't accumulate rotting design docs, or formatted as a concise async RFC when a team needs to weigh in.

## Where it goes

* **Single story or immediate build (default):** keep inline in chat, post as a comment on the story issue, or write to `/tmp/<slug>-design.md` to hand off to `building` or `pair-programming`. Do **not** commit point-in-time design notes to `docs/designs/` by default—durable choices belong in ADRs (`adr`) and executable tests.
* **Cross-cutting multi-story team RFC:** post to the team's issue/PR/RFC tracker, or save to `docs/designs/<slug>.md` (or the repo's existing RFC folder) only when the person or team explicitly wants a committed RFC. Don't commit unless asked.

## Rules

* **Only what was agreed:** record only modules, flows, failure handling, invariants, test boundaries and risks actually discussed. Omit any section that didn't come up—never invent filler.
* **Link, don't copy:** link the story/issue, PRD constraints (`C-n`) and any ADRs created; don't restate their contents.
* **Point-in-time record:** once built, the repository's code, tests and ADRs are the source of truth.
* **Optional diagram:** include a small Mermaid diagram only when it clarifies a flow or state machine they worked out.

## Ephemeral design note (for handoff to build)

```markdown
# <Title>

**Input:** <story issue/link, C-n constraints, or 1-line goal> · **Date:** <YYYY-MM-DD>
**ADRs:** <paths to ADRs created or in force, if any>

## Approach
- <2–4 bullets: modules/files touched or added, responsibilities and key data flow>

## Key invariants & assumptions defended
- <what must never be violated, what breaks first, and the main trade-off accepted>

## Failure handling & limits
- <concrete cases agreed: partial writes, timeouts, retries, races, security boundaries>

## Testing boundaries
- <cheapest test level per risk, fast check command, executable C-n checks, real vs. fake boundaries, manual/browser checks>

## Open risks & unknowns
- <risk or unknown> — <owner or spike to settle it>
```

## Async team RFC (add only when seeking async team review)

Add two crisp blocks at the top of the summary so teammates can respond asynchronously without a meeting:

```markdown
## Decisions needed from the team
- **D-1:** <question> — Proposed: <option A> (gives up <X>) vs. <option B> (gives up <Y>) — Owner: <name> — By: <date or "before build">

## Already settled (ADRs)
- <link to ADR> — <1-line trade-off accepted>
```
