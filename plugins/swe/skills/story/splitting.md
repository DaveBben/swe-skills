# Slicing stories

A story is thin enough when the person can hold all of it in their head while building it and verify it by trying it. Too big turns into code nobody designed; too thin stops being a user-facing outcome.

## What a story is

* **A vertical slice:** cuts through every layer one outcome needs, from user action to visible result. "Switch the kitchen lights by voice" is a story; "the Home Assistant client", "the backend part" and "the UI part" are not.
* **Not a task:** breaking work into internal tasks is the person's to do while building, not a story split.
* **One checkable outcome:** covers one journey's main path, or one rule, variation or failure added to an existing journey, with criteria in real values. Multiple distinct outcomes are multiple stories.

## When to split

* **Split when the person would prioritise the criteria differently.** That is the test. Ask: "If only some of these could ship this week, which?" Criteria they would put in different weeks belong to different stories.
* **Count the criteria as a hint only.** More than about 5 or 6 is a prompt to check for a split. Many examples of one rule can also mean a concept nobody has named yet: name it, and the examples shrink.
* **Keep it small enough to hold whole in your head**—roughly one reviewable merge request or a couple of focused sessions. A story that looks larger probably holds two.
* **Split again** when the person cannot say what done looks like in one sentence.

## How to split

Pick whichever split leaves each piece a noticeable user outcome:

* **Workflow steps:** the first and last step now, the middle steps later. "Wake, hear, switch, reply" before "ask again when unclear".
* **Business rule variations:** one rule now, its variations later. "A named area" before "the speaker's own room".
* **Data variations:** one kind of input now. "One area" before "several areas in one request".
* **Simple or complex:** the simple case now, the hard cases later. "An exact area name" before "the nearest-sounding name".
* **Defer optimisation:** ship the simple version first and optimise in a later story — unless a PRD constraint (`C-n`) sets a hard floor that every story must meet.
* **Break out a spike:** when an unknown blocks the slice, a timeboxed spike answers it first, via the spike skill.

## Order

* **For a new product, the first story is the walking skeleton:** the simplest complete version of the main journey through every component, hard-coded where needed. On a web or deployed product, prove the real runtime loop—real persistence, a real rendered screen/browser check and a runnable or deployable path—not just localhost mocks. Establish the repo's fast verification harness here too: one fast local check command (types, lint and unit/DB tests in seconds), targeted single-test runs, executable checks for any `C-n` constraints that can be enforced statically or at test time, and a headless browser smoke check on web UIs. All groundwork goes into it in its thinnest form, and later stories add one rule, variation or failure at a time.
* **Detail just in time:** on a new product, write full criteria only for the walking skeleton and leave later slices as one-line draft titles—try the first slice live (including mobile on web UIs) and revise the draft stories before detailing Story #2.
* **Then order by what building it will teach first, then by value.** A story that tests the riskiest assumption comes early, even if it is used less.

## Not criteria

Merge-checkable limits across all stories (`C-n`) and post-launch targets belong in the PRD, not as story criteria (see [prd-template.md](../prd/prd-template.md)).
