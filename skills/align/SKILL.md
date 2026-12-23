---
name: align
description: >-
  Use first, before any design or code, when an idea, feature request, PRD, ticket,
  or new product is fuzzy or could be built two different ways ("help me scope X",
  "let's align on what to build", "write a story for X", "split this PRD into slices",
  "what edge cases am I missing", "write scenarios for X"). Interviews in rounds,
  maps and slices vertically into one user journey, grills concrete decision
  boundaries and failure cases, runs a two-products check, and produces a testable
  story with executable Given/When/Then scenarios and UAT steps. Not for pairing on
  an agreed spec (use pairing), writing tests (use writing-failing-tests), auditing
  tests (use test-reviewer), or trivial one-line edits.
---

# Align

Turn a rough idea, feature request, or PRD into a testable **story for one thin vertical slice**: what the product must do and why, with failure boundaries settled before any code. Keep implementation design out until the story is confirmed.

Load each reference file only at the step that names it.

## Choose the lane

* **Fast path (small clear change):** 2–3 concrete scenarios capture it and nothing is ambiguous. Load [references/template.md](references/template.md), propose the one-line goal, `AC-n` scenarios with real values, any obvious edge, and what is out of scope in chat. Confirm and move on.
* **Full path (new product, multi-slice, team, or risky rules):** follow steps 1–7.

## 1. Inspect reality first

* Read the ticket, PRD, thread, `README.md`, and code before asking. Never ask what a file, page, or data sample can answer.
* If an issue already exists in a tracker, fill it in there instead of opening a duplicate.
* On an existing product, check how this journey behaves today, who depends on it, and what real data looks like. Existing code is context, not the spec.
* **Spike a blocking unknown** in a scratch directory, or mock a new screen so the user reacts to a real layout. Keep the learning and discard the code. A spike that proves feasibility settles nothing else: turn the failures and thresholds it found into criteria, and still do step 4.

## 2. Frame the problem

Load [references/interview.md](references/interview.md) for how to ask.

* Ask who, what, and why open, one question at a time, with no options or recommendation.
* Get the last real case, what today's workaround costs, and what visible change proves this worked.
* Ask for three ways this could go badly a month after launch before offering risks of your own.

## 3. Slice vertically

Load [references/slicing.md](references/slicing.md) for a PRD, a whole product, or an oversized request.

* Every slice delivers one outcome a user can see. On a new product, the first is the thinnest end-to-end pass of the main journey.
* Ask *"if only some of these could ship this week, which?"* Criteria for different weeks belong in different slices.
* Write full scenarios only for the next slice. Keep later slices as one-line titles.

## 4. Grill the rules

Do this apart from headline scope choices, so a behavioral default never hides inside a big draft. Naming a topic such as "duplicates" is not enough. Pin what happens at the edge of each rule:

* **Matching:** what counts as the same (case, spaces, punctuation), shown with one match and one near miss, such as `C` and `C++`.
* **Order:** what breaks a tie.
* **Resets and retries:** what the next success gives after a failure (`pass → fail → pass`), whether a retry can be edited, and whether a pending failure blocks everything after it.
* **Time:** which clock applies, and which moment a schedule counts from when an action is late or finishes on a retry.
* **Outside services:** what the user sees when one is down, slow, refuses, or returns a blank field, and how long they wait.
* **Judgment calls** (grading, ranking, generated text): how many wrong passes and wrong fails are acceptable. Then try mixed input: a right idea with a false claim beside it, and a right answer that differs from the reference.
* **Kept state:** what survives refresh, Back, and closing the tab, and that clearing one item leaves the others alone.
* **What you left out:** for each out-of-scope item, what happens to someone who needs it. With no delete, how is a typo or a wrong generated result put right?

Load [references/edge-cases.md](references/edge-cases.md) and probe only the edges that can happen here, including side effects on other people, records, and notifications.

**How to ask:** batch 2–3 related questions. Give each a recommended answer worded so "yes" accepts it, and say what the alternative would change. Never settle a choice the user would notice without asking. End with *"what didn't I ask that I should have?"*

## 5. Draft the story

Load [references/template.md](references/template.md) and write the story to it. Every rule gets an example with real values, and every failure says what stays unchanged.

**Never move to design, pairing, or coding while an open question could change a scenario.** Resolve it, or cut that behavior to a later slice.

## 6. Check it with fresh eyes

* **Your own pass:** try to invent two visibly different builds that both obey every `AC-n`, using the table in [references/template.md](references/template.md).
* **A fresh reader, on every full-path story:** give a read-only subagent only the draft story, plus the repository path on an existing product, and none of your reasoning. Ask it: *"Name the failing tests you would write for each criterion. Wherever you would have to guess the expected result, give the question, two readings that differ, and whether the user or the builder should decide."*

Fix lines the user or the code already settled. Bring the remaining product questions back as in step 4.

## 7. Confirm, file, and hand off

* Read back the scenarios, constraints, UAT, and out-of-scope list in plain language and ask what is wrong or missing. Stop when that turns up nothing new and `Open questions` is empty.
* **Solo or untracked work:** keep the story in chat, or save it where asked (such as `spec.md`).
* **Team or tracked work:** write it to the issue tracker. Keep `Draft:` on unfilled later slices and drop it on confirmed ones, link `Depends on:` and `Blocks:`, anonymize real data if people outside the team can see it, and record `Agreed:` when whoever asked signs off.
* **Next:** offer `pairing`. If a design choice that other work will build on is still open (tables, interfaces, what goes to an outside service), ask for the user's rough approach first and critique it, rather than authoring the design for them.
