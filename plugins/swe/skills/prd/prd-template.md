# PRD template

A PRD is written in the product's words for a reader who joined this week. It says what the product must do and the limits it works within, never how. Define each term, acronym and internal name at first use. Write `none` under `Non-goals` if truly none; omit team-only sections (`Owner`, `Who must agree`, `Life after launch` ops) on a solo project. For a small or short-lived app, use a lightweight brief keeping only `Problem`, `Non-goals` and `Constraints` (`C-n`).

## Template

```markdown
# <product or capability>: <the outcome in one line>

Owner: <who agrees a change; omit on a solo project> · Status: draft | in review | agreed · Date: <date>
Release: <optional: phases, target date, budget or hard deadline, and what each phase delivers by requirement ID>

## Problem

<who hits it, what they do today, what it costs them, and why now, with the last real case>

## Users

- <role>: <the job they need done>

## Goals

- <an outcome, not a feature>

## Non-goals

- <what a reader would expect and this will not do; or "none">

## Success measures

Post-launch targets that require time or real use to measure (never put these in Constraints or story criteria).

- <measure> — baseline <today, or "none (new product)"> — target <value> (by <date>, if set) — measured by <event or report, or "unknown">

## Requirements

- **R-1:** <one capability or limit in a sentence, such as "Users can save items for later" or "Works on a phone">

## Constraints

Merge-checkable limits every story keeps (linked by ID, never copied). Project-level limits like budget, deadlines or legal sign-off belong in `Release` or `Who must agree`.

- **C-1:** <one merge-checkable limit with its number and check, such as "Reply starts within 1.5 s on target hardware" or "No personal data leaves the local network">

## Life after launch

<who runs, monitors and maintains it; content updates; running cost and who pays — omit on a personal local tool>

## Who must agree

- <who signs off or reviews, who supplies data, and the wait — omit on a solo project>

## Risks and assumptions

- <assumption> — <how we will find out it is wrong>

## Open questions

- <question> — <who can answer it> — <the requirement or goal it changes>

## Stories

<optional: link stories here only if kept updated; otherwise track coverage in the issue tracker>
- <story title and link> — covers R-1, R-2
```

## Rules a PRD breaks

* **Unclear to a fresh reader:** a term, acronym or point the fresh-reader check could not restate.
* **A solution, not a problem:** a problem or goal that names a feature, or lacks a real case behind it.
* **Vague or unmeasurable targets:** a success measure with no target or recording plan (mark unknown gaps explicitly), or vague words like fast, easy or scalable with no number.
* **Uncheckable constraints or unstable IDs:** a `C-n` nobody can check before merge, or a requirement/constraint missing or changing its stable ID.
* **Story detail or design in the PRD:** acceptance criteria, Given/When/Then examples or screens belong in stories; frameworks, tables, hosts or architecture belong in ADRs.
* **Contradictions:** requirements that clash with each other or what the product does today.
* **Missing required sections:** users without roles/jobs, omitted `Non-goals`, or (on a team/deployed product) missing sign-offs or ops ownership (not required on a lightweight brief for a small or short-lived app).
* **Unsettled fatal unknown (blocks splitting):** an unknown that could invalidate the product or its core goals—settle it with a spike before writing stories.
* **Stale (check against repo/tracker):** a line that shipped stories or measured results now contradict.
