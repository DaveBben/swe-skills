# Story template

A story is a short contract for human alignment and automated testing—not a design doc. Omit anything the goal and scenarios already say, and keep implementation details out (no tables, modules, libraries, hosts, or repos).

## User story line

Example: *"As a channel owner, I want a weekly digest of my top videos, so that I see what grew without opening the dashboard."*

* **As a:** a specific role when one exists (avoid generic "user" when the role changes perspective).
* **I want:** what they can do, in their own words.
* **So that:** the outcome they value. *(On a solo inline fast-path story, a one-line Goal is enough.)*

## Executable scenarios (`AC-n`)

Write each scenario so a test runner or someone clicking the live app can verify it without guessing:

* **One rule or failure invariant per scenario** with concrete values—not "shows the right videos", but "lists every video published in the last 7 days, newest upload breaking ties".
* **Cover boundaries and failures:** specify invalid, unauthorized, missing, duplicate, or failed-downstream cases—including what state must remain unchanged.
* **Stable IDs (`AC-1`, `AC-2`…):** tests, PRs, and reviews reference scenarios by ID, so never renumber. A deleted rule retires its ID; a new rule takes the next number.
* **Concrete Given / When / Then:** `Given` sets exact preconditions, `When` is one observable action, and `Then` states every user-visible outcome, side effect, and preserved state on failure. Use a table for multi-case rules.
* **Link constraints instead of copying:** list PRD `C-n` IDs under `Constraints:` (or 2–4 inline merge-checkable limits when there is no PRD).
* **Non-deterministic or ranked behavior:** separate hard deterministic invariants from the offline eval metric, threshold, labeled sample, and who labeled it.

## Template

```markdown
# <short title: what the person can do>

Agreed: <who agreed and when; omit on solo or self-requested work>
As a <role>, I want <to do what>, so that <the outcome they value>.

Covers: <PRD R-n IDs, e.g. R-2; omit when none>
Constraints: <PRD C-n IDs, e.g. C-1, C-3, or inline merge-checkable limits when no PRD exists; omit when none>

## Acceptance scenarios

### AC-1: <one business rule or invariant>

Given an API key that made 99 requests in the last minute through the public API
When it makes one more request
Then the request succeeds (200) and the response header reports 0 remaining

### AC-2: <boundary or failure case>

Given the same key now at 100 requests in the last minute
When it makes another request
Then the request is rejected (429) with a retry-after value, and no downstream write occurs

## Notes

- Out of scope: <what a reader might expect that this excludes, and which story covers it>
- Depends on: <prerequisite stories, sign-offs, or data owners>
- Open question: <what is unknown, who can answer it, and which scenario it affects>
```

Omit empty `Notes` lines. A story is not ready to build while an open question could still change a scenario.
