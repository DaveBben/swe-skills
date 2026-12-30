---
name: align
description: >-
  Use first, before any design or code, whenever a request is vague or asks for a
  feature: anything that deserves a user story. That covers new behavior with rules
  still to settle, an open-ended improvement, a ticket, a PRD, or a new product, even
  when it is one short line that sounds ready to build ("add wishlists", "let customers
  leave reviews", "make checkout nicer", "write a story for X", "help me scope X",
  "split this PRD into slices", "what edge cases am I missing"). Interviews the user
  and produces a testable story for one thin vertical slice, with Given/When/Then
  scenarios and failure cases. Not for a clear task with one obvious result ("rename
  this field", "raise the upload limit to 10 MB", "add a close icon"), a bug whose
  right behavior is known, a refactor, or a question about the code. Not for building
  an agreed story together (use pairing), writing tests (use writing-failing-tests),
  or auditing tests (use test-reviewer).
---

# Align

Turn a rough idea, feature request, or PRD into a testable **story** for one thin vertical **slice**: what the product must do and why, with failure cases settled before any code. Keep implementation design out of it.

Load each reference file only at the step that names it.

## Choose the lane

* **Fast path (small clear change):** 2–3 concrete scenarios capture it and nothing is ambiguous. Load [references/template.md](references/template.md), propose the one-line goal, `AC-n` scenarios with real values, any obvious edge, and what is out of scope in chat. If a rule decides which items match, qualify, or rank, do step 5 first. Confirm, then hand off as in step 8.
* **Full path (new product, multi-slice, team, or risky rules):** follow steps 1–8.

## 1. Inspect reality first

* Read the ticket, PRD, thread, `README.md`, and code before asking. Never ask what a file, page, or data sample can answer.
* If a tracker issue already exists, fill it in instead of opening a duplicate.
* On an existing product, check how this journey behaves today, who depends on it, and what real data looks like. Existing code is context, not the story.
* **Spike a blocking unknown** in a scratch directory, or mock a new screen so the user reacts to a real layout. Keep the learning and discard the code. A spike that proves feasibility settles nothing else: turn the failures and thresholds it found into criteria, and still do step 4.

## 2. Frame the problem

Load [references/interview.md](references/interview.md). Settle who needs this and why, the last real case, what today's workaround costs, and what visible change would prove it worked.

## 3. Slice vertically

Load [references/slicing.md](references/slicing.md) for a PRD, a whole product, or a request too big for one slice.

* Every slice delivers one outcome a user can see, through every layer it needs. On a new product, the first slice is the thinnest end-to-end pass of the main journey.
* Ask *"if only some of these could ship this week, which?"* Criteria for different weeks belong in different slices.
* Write full scenarios only for the next slice. Keep later slices as one-line draft titles until it runs live.

## 4. Grill the rules

Settle the headline scope first and do this separately, so a behavioral default never hides inside a big draft. Naming a topic such as "duplicates" is not enough. Pin what happens at the edge of each rule:

* **Matching:** what counts as the same (case, spaces, punctuation), shown with one match and one near miss.
* **Order:** what breaks a tie.
* **Resets and retries:** what the next success gives after a failure (`pass → fail → pass`), whether a retry can be edited, and whether a pending failure blocks everything after it.
* **Time:** which clock applies, and which moment a schedule counts from when an action is late or finishes on a retry.
* **Outside services:** what the user sees when one is down, slow, refuses, or returns a blank field, and how long they wait.
* **Judgment calls** (grading, ranking, generated text): how many wrong passes and wrong fails are acceptable. Then try mixed input: a right idea with a false claim beside it, and a right answer that differs from the reference.
* **Kept state:** what survives refresh, Back, and closing the tab, and that clearing one item leaves the others alone.
* **What you left out:** for each out-of-scope item, what happens to someone who needs it. With no delete, how is a typo or a wrong generated result put right?

Then load [references/edge-cases.md](references/edge-cases.md) and probe only the edges that can happen here.

**How to ask:** send 2–3 related questions per message, and hold back any that depend on an unsettled answer. Give each a recommended answer worded so "yes" accepts it, and say what the alternative would change. Show the case where the choice bites: *"if we ignore punctuation, `C` and `C++` collide. Still ignore it?"* Never settle a choice the user would notice without asking. End with *"what didn't I ask that I should have?"*

## 5. Have the user judge real cases

A "yes" to your recommendation doesn't show that the user pictured the result. Before drafting, test the rules on 2–3 real cases:

* **Pick them from real data:** one ordinary case and at least one borderline case where a plausible reading of the rules gives a different result. On a new product, use the user's last real case or spike output. If you have to invent one, say so.
* **Ask before you answer:** show only the facts of each case and ask what should happen, and where the user would see it. Don't give a recommendation, a hint, or what the rules say yet. This is the one exception to step 4's recommended answers.
* **Then compare:** show what the agreed rules, and today's product if it has this journey, would do with each case. Where that differs from the user's answer, settle which is right and fix the rule. If the user isn't sure, the rule isn't settled, so go back to step 4.
* **Keep the answers:** each case becomes an `AC-n` example with its real values, so it ends up as a test.

Skip this only when no rule leaves room for a different result, and say that you skipped it.

## 6. Draft the story

Load [references/template.md](references/template.md) and write the story to it.

**Never move to design or coding while an open question could change a scenario.** Resolve it, or cut that behavior to a later slice.

## 7. Check it with fresh eyes

* **Two-products check:** for each `AC-n`, try to invent two visibly different builds that both obey it, going back through the step 4 list. Also look for words with two meanings, contradictions, implementation details, and rules the user never confirmed.
* **Fresh reader:** give a read-only subagent only the draft story, plus the repository path on an existing product, and none of your reasoning. Ask it: *"Name the failing tests you would write for each criterion. Wherever you would have to guess the expected result, give the question, two readings that differ, and whether the user or the builder should decide."*

Fix lines the user or the code already settled. Bring the remaining product questions back as in step 4.

## 8. Confirm, file, and hand off

* Read back the scenarios, constraints, UAT, and out-of-scope list in plain language and ask what is wrong or missing. Stop when that turns up nothing new and no open question is left.
* **Solo or untracked work:** keep the story in chat, or save it where asked (such as `story.md`).
* **Team or tracked work:** write it to the issue tracker. Keep `Draft:` on unfilled later slices and drop it on confirmed ones, link what it depends on and blocks, anonymize real data if people outside the team can see it, and record `Agreed:` when whoever asked signs off.
* **Next:** offer `pairing`. If the user wants it built without pairing, load the `writing-failing-tests` skill before writing any code. If a design choice that other work will build on is still open (tables, interfaces, what goes to an outside service), ask for the user's rough approach first and critique it, rather than authoring the design for them.
