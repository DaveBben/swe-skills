# Story template

A story is a short card for a conversation, not a design doc: hold nothing the user story line and criteria already say, and leave out how it is built (no table, module, library, host or repository).

## The user story line

"As a channel owner, I want a weekly digest of my top videos, so that I see what grew without opening the dashboard."

* **As a:** a specific role when there is one, rather than a generic "user", because the role tells a builder whose view to take.
* **I want:** what they can do, in their words, not how the product does it.
* **So that:** the result they value. It is the why, so the story needs no other.

## Acceptance criteria

You write the criteria from the person's answers. The rules in them are the person's, not what the code does today.

* **One per business rule,** in real values: not "shows the right videos" but "lists every video published in the last 7 days".
* **No constraints:** link PRD constraints (`C-n`) on the `Constraints:` line instead of copying them.
* **Each has an ID:** `AC-1`, `AC-2` and so on. A test, a merge request and a review finding point at a rule by its ID, so an ID never changes. A removed rule takes its ID with it, and a new rule gets the next number.
* **Given/When/Then in real values,** taken from real data where there is any: `Given` sets the concrete precondition (including how that state was reached, where it matters), `When` is one action, and `Then` states every result a person or caller can see. Use a table (one row per case) for multi-case rules, and add a second example when a rule has a non-obvious edge such as a tie, limit, or empty input.
* **A rule with no single right answer,** such as a ranking or generated text: a threshold over a labelled sample, saying the measure, the threshold, the sample and who labelled it.

## Template

```markdown
# <short title: what the person can do>

Agreed: <who agreed and when; leave the line out when the person is the requester>
As a <role>, I want <to do what>, so that <the result they value>.

Covers: <the PRD requirement IDs or links this story answers, such as R-2; leave the line out when there is none>
Constraints: <the PRD constraint IDs this story must keep, such as C-1, C-3; leave the line out when there is none>

## Acceptance criteria

### AC-1: <one business rule>

Given a key that made 99 requests in the last minute, through the public API
When it makes one more
Then the request succeeds and the response says 0 remain

## Notes

- Out of scope: <what a reader would expect and this story will not do, and which story does it>
- Depends on: <stories that must be built first, or who must sign off or supply data>
- Open question: <what isn't known, who can answer it, and the criterion it changes>
```

Leave out a Notes line with nothing in it. A story is not ready to start while an open question could change a criterion.
