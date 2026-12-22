# Story template

A story is a short card for a conversation and a contract for automated verification, not a design doc: hold nothing the goal and scenarios already say, and leave out how it is built (no table, module, library, host or repository).

## The user story line

"As a channel owner, I want a weekly digest of my top videos, so that I see what grew without opening the dashboard."

* **As a:** a specific role when there is one, rather than a generic "user", because the role tells a builder whose view to take.
* **I want:** what they can do, in their words, not how the product does it.
* **So that:** the result they value. (On a solo inline fast-path story, a one-line Goal is enough.)

## Executable behavioral scenarios (`AC-n`)

Write each criterion so a test runner or human clicking the live app can check it unambiguously without guessing. The rules are the person's, not what the code does today.

* **One per business rule or failure invariant,** in concrete values: not "shows the right videos" but "lists every video published in the last 7 days, newest upload breaking ties".
* **Include failure and boundary expectations:** state what happens when input is invalid, unauthorized, missing, duplicated, or an upstream step fails—including what state must remain unchanged.
* **No duplicated constraints:** link PRD constraints (`C-n`) on the `Constraints:` line instead of copying them (on a small solo app without a PRD, list 2–4 merge-checkable `C-n` constraints inline).
* **Stable IDs (`AC-1`, `AC-2`...):** tests, PRs, and review findings point at scenarios by ID, so an ID never shifts. A removed rule takes its ID with it; a new rule gets the next number.
* **Given / When / Then in real values:** `Given` sets the concrete precondition (including how that state was reached where relevant), `When` is one observable action, and `Then` states every result a user or caller sees (plus side effects and preserved state on failure). Use a table for multi-case rules, and include a non-obvious edge (tie, limit, empty, failure).
* **Non-deterministic or ranked rules:** state the hard deterministic invariants separately from the offline eval metric, threshold, labelled sample, and who labelled it.

## Template

```markdown
# <short title: what the person can do>

Agreed: <who agreed and when; omit on solo or self-requested work>
As a <role>, I want <to do what>, so that <the result they value>.

Covers: <PRD requirement IDs, such as R-2; omit when none>
Constraints: <PRD constraint IDs such as C-1, C-3, or inline merge-checkable limits when no PRD exists; omit when none>

## Acceptance scenarios

### AC-1: <one business rule or failure invariant>

Given a key that made 99 requests in the last minute through the public API
When it makes one more request
Then the request succeeds (200) and the response header reports 0 remaining

### AC-2: <failure / boundary case>

Given the same key now at 100 requests in the last minute
When it makes another request
Then the request is rejected (429) with a retry-after value, and no downstream write occurs

## Notes

- Out of scope: <what a reader would expect and this story will not do, and which story covers it>
- Depends on: <stories that must ship first, or who must sign off or supply data>
- Open question: <what isn't known, who can answer it, and the scenario it changes>
```

Leave out any Notes line with nothing in it. A story is not ready to start while an open question could change a scenario.
