# PRD template

A PRD is written in the product's words for a reader who joined this week. It says what the product must do and the limits it works within, never how. A hook loads it into every session, so it stays under 9,500 characters. Define each term, acronym and internal name at first use. Write "none" under a section with nothing in it, so a reader knows it was considered.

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

<A target that needs time or real use to measure, such as "at most one false wake a week", goes here, checked after launch.>

## Requirements

- **R-1:** <one capability or limit, in a sentence, such as "Users can save items for later", "Works on a phone" or "Handles 10,000 people at once">

## Constraints

Limits every story must keep. They are the definition of done: each story is checked against them before it merges, and stories name them by ID without copying them.

- **C-1:** <one limit, with its number and how it is checked, such as "A spoken reply starts within 1.5 s of the last word, timed on the Raspberry Pi", "No audio or transcript leaves the house", or "Runs with the internet unplugged">

<Also: budget, deadline, law and regulation, platforms, and who it must work for, such as screen-reader users, each as its own C-n.>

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

* **Over 200 lines or 9,500 characters,** or a term, acronym or point the outsider check could not restate.
* **A solution, not a problem:** a problem or goal that names a feature, or a problem with no real case behind it.
* **Users with no role** or job to be done.
* **A success measure with no number,** baseline, date, or record that measures it.
* **Vague words,** such as fast, easy, intuitive or scalable, with no number.
* **A constraint nobody can check before a story merges,** or one with no ID. A target only time or real use can measure is a success measure.
* **No non-goals.**
* **Story detail in the PRD:** acceptance criteria, Given/When/Then examples, screens or step-by-step behaviour. Move each to the story that covers its requirement.
* **Design in the PRD:** a framework, table, host or architecture. It belongs in a decision record, written when the person settles it with the talk-it-through skill.
* **A requirement with no ID,** or one whose ID changed.
* **Requirements that contradict** each other or what the product does today.
* **Nobody named to agree a change,** or a review or data another team supplies with no wait stated.
* **Life after launch missing:** nobody named to run, maintain, update or pay for it.
* **An unknown that could kill the product:** settle it with a spike, by the spike skill, before any story.
* **Stale:** a line that shipped stories or measured results now contradict.
