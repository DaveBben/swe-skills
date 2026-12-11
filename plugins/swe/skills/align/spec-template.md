# Spec template

A spec covers one journey: a person starts somewhere and ends with a result they value. Keep these sections, in this order. Write "none" under a section with nothing in it, so a reader knows it was considered.

Start with a title, the repository and its base branch. When the request was split, say which spec this is, and which specs must be built before it.

## What

What the person can do once this is built, and what they see, from start to end. Two or three sentences.

## Why

The reason, quoted in the asker's own words. Then how they will use it, and what would make them stop trusting it.

## Data flow

One diagram: the path the change takes, each repository it crosses, what it reads, calls and writes, and what reads its output downstream. Mark what is new, and give file paths.

## New values

A table of each new value and where it comes from.

## Acceptance criteria

The rules the change must meet, each with an ID: `AC-1`, `AC-2` and so on. A test, a merge request and a review finding point at a rule by its ID, so an ID never changes. A rule that is removed takes its ID with it, and a new rule gets the next number. The builder writes a test for each one, so each needs an example with exact values, taken from the real data where there is any:

* **AC-1: <the rule, in one sentence>**
  * GIVEN <what is there> WHEN <what happens> THEN <the exact result>

Give a rule a second example where it has an edge, such as a tie, a limit or an empty input. Where the change has them, include: input that matches nothing raises an error, and a new setting stops start-up when it is empty or a placeholder.

## Pre-mortem

Each reason this went badly a month after it shipped. The person's reasons come first, marked as theirs, then yours. Beside each, give the ID of the criterion that answers it. When no test can show it, call it a risk and say how it will be checked on the real thing.

## Unknowns

What isn't known yet, the search or spike that would settle each, and the decision it changes. A spec is not ready to build while an unknown could change a criterion.

## Implementation decisions

A table of each decision, what was chosen, and who chose it: the person or you. The person's come first, then yours with the riskiest first. It holds:

* each module the change adds or changes, and its interface: what it takes, what it returns and what it raises. What is inside a module is the builder's;
* stored data: each new table, column and key, how long rows are kept, and who can read them;
* each contract with something outside the change, such as an API, a file format, a setting or a vendor;
* anything else that takes more than new code to undo.

## Testing decisions

* The level each criterion is tested at, by ID: on plain values, against the database, or through the page or command. Pick the cheapest level that fails on a wrong build.
* The existing tests and fixtures to build on, and any that are too slow to reuse.
* What is faked and what is real.
* What no test can prove, and the check on the real thing that stands in for it.

## Out of scope

What this spec leaves out. Where another spec covers it, name that spec.
