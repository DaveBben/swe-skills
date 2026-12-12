# Story template

A story covers one journey: a person starts somewhere and ends with a result they value. It is written in the product's words, for a reader outside the conversation. Leave out how it is built: no table, module, library or host. The spec skill adds the design below these sections when the story is picked up.

## Acceptance criteria

You write the criteria from the person's answers. The rules in them are the person's.

* **One per business rule,** in the product's words and measurable: not "is fast" but "under 200 ms at 1,000 rows".
* **Each has an ID:** `AC-1`, `AC-2` and so on. A test, a merge request and a review finding point at a rule by its ID, so an ID never changes. A rule that is removed takes its ID with it, and a new rule gets the next number.
* **A Given/When/Then example in real values,** taken from the real data where there is any. The Given says how its state came about, the When is one action, and the Then states every result the rule decides. A rule with several cases gets a table, one row per case. Give a rule a second example where it has an edge, such as a tie, a limit or an empty input.
* **A check someone can run** for each criterion, written as what a person or a caller can see, so it still holds when the design changes.
* **A rule with no single right answer,** such as a grouping, a ranking, a match or generated text, as a threshold over a labelled sample: the measure, the threshold, the sample and who labelled it, plus a `by eye:` read of real output.
* **A user acceptance test (UAT)** for the story: how the person will see it work on the real system, with real accounts and services, read-only or as a dry run where it writes.
* **Follow the person's rule,** not what the code does today.
* **Mark an open question `unknown`,** with who can answer it.

## Template

Keep these sections, in this order. Write "none" under a section with nothing in it, so a reader knows it was considered.

```markdown
# <what a person can do once this is built: an outcome, not a task>

Repository: <name>, base branch <branch>
Covers: <the items this story answers in a document someone else owns, by number or link, never copied; leave the line out when there is none>

## Why

<who hits this, what they do today, what changes once it ships, and why now, quoted in the asker's own words; then what would make them stop trusting it>

## What

<the journey from start to end: where the person starts, what they do and what they see; 2 or 3 sentences>

## Context

<2 or 3 sentences for a reader outside the team: what this part of the product does today, and related work or decisions>

## Acceptance criteria

* **AC-1: <one business rule>**
  Given a key that made 99 requests in the last minute, through the public API
  When it makes one more
  Then the request succeeds and the response says 0 remain
  Check: <what someone does to see it hold, or `by eye: <what to look at>`>

## UAT

<how the person sees the story work on the real system: the accounts, services and data it uses, and whether it is read-only, a dry run or a write they approve>

## Pre-mortem

- <a reason this went badly a month after it shipped, the person's first and marked as theirs, then yours; beside each, the ID of the criterion that answers it, or "risk:" and how it will be checked on the real thing>

## Out of scope

- <what a reader would expect here and this story will not do; where another story covers it, name that story>

## Dependencies

- <which story this is when the request was split, and the stories that must be built before it; who must review, sign off or supply data, and the wait; a spike that blocks it>

## Open questions

- <one per line: what isn't known yet, who can answer it or the search or spike that would settle it, and the decision it changes>

Reach: <the page, screen or command where a person meets the new behaviour>
```

A story is not ready to design while an open question could change a criterion.
