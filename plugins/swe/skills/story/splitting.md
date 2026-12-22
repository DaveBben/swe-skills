# Slicing stories

A story is thin enough when the person can hold all of it in their head while building it and verify it by trying it. Too big turns into code nobody designed; too thin stops being a user-facing outcome.

## What a story is

* **A vertical slice:** cuts through every layer one outcome needs, from user action to visible result. "Switch the kitchen lights by voice" is a story; "the Home Assistant client", "the backend part" and "the UI part" are not.
* **Not a task:** breaking work into internal tasks is the person's to do while building, not a story split.
* **One checkable outcome:** covers one journey's main path, or one rule, variation or failure added to an existing journey, with executable scenarios in real values. Multiple distinct outcomes are multiple stories.

## When to split

* **Split when the person would prioritise the criteria differently.** Ask: "If only some of these could ship this week, which?" Criteria for different weeks belong to different stories.
* **Count the criteria as a hint only.** More than about 5 or 6 is a prompt to check for a split. Many examples of one rule can mean a concept nobody has named yet: name it, and the examples shrink.
* **Keep it small enough to hold whole in your head**—roughly one reviewable PR or a couple of focused sessions.
* **Split again** when the person cannot say what done looks like in one sentence.

## How to split

Pick whichever split leaves each piece a noticeable user outcome:

* **Workflow steps:** first and last step now, middle steps later.
* **Business rule variations:** one rule now, variations later.
* **Data variations:** one kind of input now, multi-item or bulk later.
* **Simple or complex:** exact match now, fuzzy match later.
* **Defer optimisation:** ship the simple version first unless a `C-n` constraint sets a hard floor.
* **Break out a spike:** when an unknown blocks the slice, settle it first via `spike`.

## Order

* **For a new product, Story #1 is the walking skeleton:** the simplest complete version of the main journey through every component, proving the real runtime loop (real persistence, real rendered browser check on web UIs, runnable/deployable path). Use the `harness` skill during Story #1 to establish `.swe.json`, one fast local check command, optional post-edit checks, executable `C-n` fitness rules, and `.worktreeinclude` for parallel agents.
* **Detail just in time:** on a new product, write full scenarios only for Story #1 and leave later slices as one-line draft titles—try Story #1 live (including mobile on web UIs) and revise the draft stories before detailing Story #2.
* **Then order by what building it will teach first, then by value.** A story that tests the riskiest assumption comes early.

## Not criteria

Merge-checkable limits across all stories (`C-n`) and post-launch targets belong in the PRD (or inline under `Constraints:` on a small solo app without a PRD), not mixed into story scenarios.
