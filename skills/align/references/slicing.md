# Slicing guide

A slice is the right size when one person can hold all of it in their head while building it, and check it against the live system (app, API, CLI, or device).

## What makes a slice

* **Vertical, not horizontal:** *"host adds a gift and guest claims it"* or *"sensor reads a value, stores it, and serves it over the API"* is a slice. *"Build the DB schema"* or *"build the UI"* is not: groundwork no user sees goes inside the first slice that needs it.
* **The test:** if this were the only thing finished, could you show it to a user and have it mean something?
* **One checkable outcome:** a journey's main path, or one rule, variation, or failure added to an existing journey.

## Map a whole product or PRD first

Skip this for a single feature.

1. **Name the roles:** every distinct type of person who uses the system.
2. **Map each journey:** the main steps they take, in order, and the tasks under each step.
3. **Find the thinnest usable release:** the fewest slices that complete the core journey end to end, even crudely.
4. **Place each confirmed criterion in exactly one slice.** One that fits no slice is a question for the user, not an extra slice.

## When to split

* **Size:** keep a slice to about one reviewable PR or a couple of pairing sessions.
* **Smells:** more than about 6 scenarios, an "and" joining two journeys, or no way to state "done" in one sentence.
* **Unnamed concept:** many examples of one rule can also mean a concept nobody has named yet. Name it, and the scenarios shrink into one rule or table.

## How to split

Pick the split that leaves every piece a real user outcome:

* **Workflow steps:** first and last steps now, middle steps later.
* **Happy path first:** the working path now, rare recoveries later.
* **Business rules:** the core rule now (flat fee), variations later (tiered fee).
* **Data shape:** one item or format now, bulk or extra formats later.
* **Operations:** split *"manage X"* into view, add, edit, and delete.
* **Roles:** one slice per role's need.
* **Simple before clever:** exact match or a manual step now, fuzzy search, ranking, or optimization later, unless a constraint sets a hard floor.

## Order

* On a new product, the first slice runs through real storage, the real interface, and `./check`.
* Once it runs live, revise the draft titles. Put the riskiest assumption next, then user value.
