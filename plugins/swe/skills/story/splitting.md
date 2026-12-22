# Slicing stories

A story is the right size when one person can hold all of it in their head while building it and verify it by trying the live result. Too big turns into code nobody designed; too thin stops being a user outcome.

## What counts as a story

* **A vertical slice:** cuts across every layer needed for one visible user outcome. "Switch kitchen lights by voice" is a story; "build the API client", "backend layer", and "UI layer" are not.
* **Not an internal task:** breaking a slice into implementation steps happens during building, not during story slicing.
* **One checkable outcome:** one journey's main path, or one rule, variation, or failure mode added to an existing journey. Distinct outcomes belong in separate stories.

## When to split

* **Different priorities:** ask "if only part of this could ship this week, which part?" Different weeks mean different stories.
* **Criteria count as a smell:** more than ~5–6 scenarios is a prompt to check for a split. Many examples of one rule often mean an unnamed concept—name the concept and the list shrinks.
* **Mental and review size:** keep a slice roughly one reviewable PR or a couple of focused sessions.
* **One-sentence done:** if the person cannot state what done looks like in one sentence, split again.

## Split axes

Pick whichever axis leaves every slice a real user outcome:

* **Workflow steps:** first and last steps now, middle steps later.
* **Business rules:** core rule now, exceptions and variations later.
* **Data shape:** single item or one format now, bulk or extra formats later.
* **Simple before clever:** exact match now, fuzzy match or ranking later.
* **Defer optimization:** ship the simple version first unless a `C-n` constraint sets a hard floor.
* **Break out unknowns:** when an unknown blocks the slice, settle it first with `spike`.

## Order

* **New product — Story #1 is the walking skeleton:** the thinnest complete pass of the main journey through every real component (real persistence, real rendered UI check where applicable, runnable path). Pair Story #1 with `harness` to establish fast local checks early.
* **Detail just in time:** on a new product, detail only Story #1 now and keep later slices as one-line draft titles. Run Story #1 live (including mobile viewports on web UIs) and revise those drafts before detailing Story #2.
* **Risk and learning first:** after the walking skeleton, order slices by what teaches the most about the riskiest assumption, then by user value.

## What stays out of story criteria

Cross-story merge limits (`C-n`) and post-launch success measures belong in the PRD (or inline under `Constraints:` on a small app with no PRD), not copied into story scenarios.
