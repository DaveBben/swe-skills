# Spec template

A spec covers one journey: a person starts somewhere and ends with a result they value. Keep these sections, in this order. Write "none" under a section with nothing in it, so a reader knows it was considered.

Start with a title, the repository and its base branch. When the request was split, say which spec this is, and which specs must be built before it. When it came from a document someone else owns, such as a requirements document, add a Covers line: the items in it this spec answers, by their number or a link. Don't copy them, because a copy drifts.

## What

What the person can do once this is built, and what they see, from start to end. Two or three sentences.

## Why

The reason, quoted in the asker's own words. Then how they will use it, and what would make them stop trusting it.

## Data

A table of each value the change reads, makes or stores. For each: where it comes from, its type with one example from the real data, where it is kept and for how long, and who can read it. Mark what is new.

## Data flow

One diagram: the path the data takes, each repository it crosses, what the change reads, calls and writes, and what reads its output downstream. Mark what is new, and give file paths.

## Failures

What the running change does when a step breaks. A table of each step in the flow that can fail, such as an outside call, bad input, a limit that is reached or a run that stops halfway. For each: what the person sees, what is kept and what is undone, whether it is tried again, and the ID of the criterion that proves it.

## Acceptance criteria

The rules the change must meet, each with an ID: `AC-1`, `AC-2` and so on. A test, a merge request and a review finding point at a rule by its ID, so an ID never changes. A rule that is removed takes its ID with it, and a new rule gets the next number. The builder writes a test for each one, so each needs an example with exact values, taken from the real data where there is any:

* **AC-1: <the rule, in one sentence>**
  * GIVEN <what is there> WHEN <what happens> THEN <the exact result>

Give a rule a second example where it has an edge, such as a tie, a limit or an empty input. Where the change has them, include: input that matches nothing raises an error, and a new setting stops start-up when it is empty or a placeholder.

## Pre-mortem

Each reason this went badly a month after it shipped. The person's reasons come first, marked as theirs, then yours. Beside each, give the ID of the criterion that answers it. When no test can show it, call it a risk and say how it will be checked on the real thing.

## Unknowns

What isn't known yet, the search or spike that would settle each, who will do it, with its ticket when that isn't you, and the decision it changes. A spec is not ready to build while an unknown could change a criterion.

## Implementation decisions

A table of each decision, what was chosen, and who chose it: the person or you. The person's come first, then yours with the riskiest first. It holds:

* each module the change adds or changes, and its interface: what it takes, what it returns and what it raises. What is inside a module is the builder's;
* stored data: each choice under Data that is hard to change once rows exist, such as a key, what a column means or how long rows are kept;
* each contract with something outside the change, such as an API, a file format, a setting or a vendor;
* anything else that takes more than new code to undo.

## Testing decisions

* The level each criterion is tested at, by ID: on plain values, against the database, or through the page or command. Pick the cheapest level that fails on a wrong build.
* The existing tests and fixtures to build on, and any that are too slow to reuse.
* What is faked and what is real.
* What no test can prove, and the check on the real thing that stands in for it.

## Rollout and deployment

How the change reaches the people who use it, in order: each migration and backfill, each new setting or secret and where it is set, which repository or service goes out first, and whether it starts switched off. Then how to tell it is working once live, and how to turn it off or go back, with what happens to data written in the meantime.

## Out of scope

What this spec leaves out. Where another spec covers it, name that spec.
