# PRD template

Write in the product's own words for a reader who joined this week. State what the product must do and the limits it operates within—never how it is built. Define every term, acronym, and internal name on first use. Omit team-only sections (`Owner`, `Who must agree`, `Life after launch` ops) on solo projects.

## Template

```markdown
# <product or capability>: <one-line outcome>

Owner: <who approves changes; omit on solo projects> · Status: draft | in review | agreed · Date: <YYYY-MM-DD>
Release: <optional: phases, target date, budget, or hard deadline, mapped by R-n ID>

## Problem

<who hits it, what they do today, what it costs them, and why now—anchored in the last real case>

## Users

- <role>: <the job they need done>

## Goals

- <an outcome, not a feature>

## Non-goals

- <what a reader would expect that this will not do; write "none" if truly none>

## Success measures

Post-launch targets that need real use over time (never put these in Constraints or story scenarios).

- <measure> — baseline <today, or "none (new product)"> — target <value> (by <date>, if set) — measured by <event/report, or "unknown">

## Requirements

- **R-1:** <one capability or limit in a sentence, e.g. "Users can save items for later" or "Works on a phone">

## Constraints

Merge-checkable limits every story must satisfy (linked by ID, never copied). Project limits like budget, deadlines, or legal sign-off belong in `Release` or `Who must agree`.

- **C-1:** <one merge-checkable limit with its number and check, e.g. "Reply starts within 1.5 s on target hardware" or "No personal data leaves the local network">

## Life after launch

<who runs, monitors, and maintains it; content updates; ongoing cost and who pays — omit on a personal local tool>

## Who must agree

- <who signs off, reviews, or supplies data, and any expected wait — omit on solo projects>

## Risks and assumptions

- <assumption> — <how we will learn it is wrong>

## Open questions

- <question> — <who can answer it> — <requirement or goal it affects>

## Stories

<optional: maintain here only if kept current; otherwise track in the issue tracker>
- <story title and link> — covers R-1, R-2
```

## Rules a PRD breaks

* **Unclear to a fresh reader:** a term, acronym, or point the fresh-reader `explorer` check could not restate.
* **Solution instead of problem:** a problem or goal that prescribes a feature, or has no real case behind it.
* **Vague or unmeasurable targets:** a success measure missing a target or measurement plan (mark gaps `unknown`), or unquantified words like `fast`, `easy`, or `scalable`.
* **Uncheckable constraints or unstable IDs:** a `C-n` that cannot be checked before merge, or a missing/renumbered `R-n`/`C-n` ID.
* **Story detail or technical design in the PRD:** `Given/When/Then` scenarios and screens belong in stories; stacks, schemas, hosts, and architecture belong in ADRs.
* **Contradictions:** requirements that clash with each other or with existing product behavior.
* **Missing required sections:** users without roles/jobs, omitted `Non-goals`, or missing sign-offs/ops ownership on a team or deployed product.
* **Unsettled fatal unknown (blocks splitting):** an open question that could invalidate the product or core goals—resolve it with `spike` before writing stories.
* **Stale (check against repo/tracker yourself):** a line contradicted by shipped stories or measured results.
