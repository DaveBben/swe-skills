# Story template

A story covers one journey: a person starts somewhere and ends with a result they value. Keep these sections, in this order. Write "none" under a section with nothing in it, so a reader knows it was considered. Leave out how it is built: no table, module, library or host. The spec skill adds the design below these sections when the story is picked up.

Start with a title, the repository and its base branch. When the request was split, say which story this is, and which stories must be built before it. When it came from a document someone else owns, such as a requirements document, add a Covers line: the items in it this story answers, by their number or a link. Don't copy them, because a copy drifts.

## What

What the person can do once this is built, and what they see, from start to end. Two or three sentences.

## Why

The reason, quoted in the asker's own words. Then how they will use it, and what would make them stop trusting it.

## Acceptance criteria

The rules the change must meet, each with an ID: `AC-1`, `AC-2` and so on. A test, a merge request and a review finding point at a rule by its ID, so an ID never changes. A rule that is removed takes its ID with it, and a new rule gets the next number. The builder writes a test for each one, so each needs an example with exact values, taken from the real data where there is any:

* **AC-1: <the rule, in one sentence>**
  * GIVEN <what is there> WHEN <what happens> THEN <the exact result>

Give a rule a second example where it has an edge, such as a tie, a limit or an empty input. Write each rule as what a person or a caller can see, so it still holds when the design changes.

## Pre-mortem

Each reason this went badly a month after it shipped. The person's reasons come first, marked as theirs, then yours. Beside each, give the ID of the criterion that answers it. When no test can show it, call it a risk and say how it will be checked on the real thing.

## Unknowns

What isn't known yet, the search or spike that would settle each, who will do it, with its ticket when that isn't you, and the decision it changes. A story is not ready to design while an unknown could change a criterion.

## Out of scope

What this story leaves out. Where another story covers it, name that story.
