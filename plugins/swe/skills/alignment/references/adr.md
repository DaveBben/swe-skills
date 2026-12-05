# Writing an ADR

An ADR (architecture decision record) records a design decision the person, or people, already made in the chat. It is not a proposal to review. Write it after they decide, so that anyone who later asks "why is it built this way?" finds the answer next to the code.

## When

* **One for each design choice that met a test** in the skill's Design section and that the person decided.
* **Not for choices you settled yourself.** Those go in the brief's assumptions.
* **Choices decided together,** that would be revisited together, can share one ADR.

## Where

* **In the repository, beside the code,** in the folder its ADRs already use, such as `docs/adr/`. Follow the repository's own ADR format where it has one.
* **In the same merge request** as the code it records.

## Always

* **Under 80 lines.** Most fit in 30. Context is two sentences.
* **Record what was said in the chat.** Give the person's reason in their words. Where they gave none, say so; never add a reason nobody gave.
* **Never edit an accepted ADR to change its decision.** Write a new one that supersedes it, and mark the old one `superseded by <file>`, so the old reasoning stays readable.

## Shape

```markdown
# <The decision, as a short sentence>
Status: accepted <date> | superseded by <file>
Decided by: <who>, in the chat on <date>

## Context
<two sentences: the problem, and what forces a choice>

## Decision
<what was chosen, in a few sentences, with the numbers that bind it>

## Alternatives considered
* <option>: <why it was turned down>

## Trade-offs
* <what this gives up or makes harder>

## Risks
* <what could go wrong, and how anyone would notice>
```

## Example

Made up: copy the shape, not the content.

```markdown
# Serve the overperforming page from a small read-only process
Status: accepted 2026-12-04
Decided by: the developer, in the chat on 2026-12-04

## Context
The phone page reads the overperforming list, which the nightly job locks while it refreshes. A reader holding that lock for more than 60 seconds makes the refresh fail.

## Decision
A small read-only web process runs beside the nightly job, under its own service unit, with its own database role that can read only the list and the run log. Each request waits at most 2 seconds for the lock; when the wait runs out, the page says "Refreshing, back in a minute".

## Alternatives considered
* A static page the nightly job writes after each refresh: no server and no lock risk, but no "Refreshing" state, which the developer wanted.
* Reusing the shared reader role: one step fewer, but it can read every table.

## Trade-offs
* A second service to install, start and update by hand.
* The page learns of a failed refresh only from error text in the run log.

## Risks
* A change to that error text breaks the failure banner. A test pins the wording.
* A refresh longer than a minute makes "back in a minute" wrong. The job logs each refresh's length.
```
