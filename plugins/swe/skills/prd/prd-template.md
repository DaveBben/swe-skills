# PRD template

A PRD is written in the product's words for a reader who joined this week. It says what the product must do and the limits it works within, never how. Define each term, acronym and internal name at first use. Write "none" under a section with nothing in it, so a reader knows it was considered.

## Template

```markdown
# <product or capability>: <the outcome in one line>

Owner: <who agrees a change> · Status: draft | in review | agreed · Date: <date>
Release: <the phases or target date, and what each phase delivers, by requirement ID>

## Problem

<who hits it, what they do today, what it costs them, and why now, with the last real case>

## Users

- <role>: <the job they need done>

## Goals

- <an outcome, not a feature>

## Non-goals

- <what a reader would expect and this will not do>

## Success measures

- <measure> — baseline <today> — target <value> by <date> — measured by <the event or report that records it>

## Requirements

- **R-1:** <one capability or limit, in a sentence, such as "Users can save items for later", "Works on a phone" or "Handles 10,000 people at once">

## Constraints

<budget, deadline, law and regulation, data that may not leave, platforms, and who it must work for, such as screen-reader users>

## Life after launch

<who runs, monitors and maintains it; who updates its content and how often; what it costs to run and who pays>

## Who must agree

- <who signs off or reviews, who supplies data, and the wait>

## Risks and assumptions

- <assumption> — <how we will find out it is wrong>

## Open questions

- <question> — <who can answer it> — <the requirement or goal it changes>

## Stories

- <story title and link> — covers R-1, R-2
```

## Rules a PRD breaks

* **Over 200 lines,** or a term, acronym or point the outsider check could not restate.
* **A solution, not a problem:** a problem or goal that names a feature, or a problem with no real case behind it.
* **Users with no role** or job to be done.
* **A success measure with no number,** baseline, date, or record that measures it.
* **Vague words,** such as fast, easy, intuitive or scalable, with no number.
* **No non-goals.**
* **Story detail in the PRD:** acceptance criteria, Given/When/Then examples, screens or step-by-step behaviour. Move each to the story that covers its requirement.
* **Design in the PRD:** a framework, table, host or architecture. Move it to the spec of the story that needs it.
* **A requirement with no ID,** or one whose ID changed.
* **Requirements that contradict** each other or what the product does today.
* **Nobody named to agree a change,** or a review or data another team supplies with no wait stated.
* **Life after launch missing:** nobody named to run, maintain, update or pay for it.
* **An unknown that could kill the product:** settle it with a spike, by the spike skill, before any story.
* **Stale:** a line that shipped stories or measured results now contradict.
