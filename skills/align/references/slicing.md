# Vertical slicing & story mapping guide

A slice is the right size when one person can hold all of it in their head while building it and verify it against the live system (app, API, CLI, or device).

## What makes a slice

* **Vertical, not horizontal:** *"host adds a gift and guest claims it"* (or *"sensor reads value, persists it, and exposes it over the API"*) is vertical; *"build DB schema"*, *"build API"*, or *"build UI"* is horizontal. Groundwork no user sees lives inside the first slice that needs it, never as a slice of its own.
* **The test:** if this slice were the only thing finished, could you show it to a user and have it mean something?
* **One checkable outcome:** covers a journey's main path, or one rule, variation, or failure mode added to an existing journey.

## Map a whole product or PRD first

Skip to **When to split** for a single feature. For a new product or multi-journey PRD:

1. **Identify the roles:** every distinct type of person who uses the system (customer, admin, owner).
2. **Map each journey:** the main steps they take in order, from start to finish, and the tasks under each step.
3. **Find the thinnest usable release (MVP):** the smallest set of slices that completes the core journey end to end, even crudely.
4. **Place each confirmed criterion in exactly one slice.** A criterion that fits no slice is a question for the user, not an extra slice you invent.

## When to split

* **Priority test:** ask *"if only some of these could ship this week, which?"* Criteria in different weeks belong in different slices.
* **Mental and review size:** keep a slice roughly one reviewable PR or a couple of focused pairing sessions.
* **Count as a hint, not a law:** more than ~5–6 scenarios, `"and"` joining two independent journeys, or inability to state "done" in one sentence usually signals a split.
* **Unnamed concept check:** many examples of one rule can also mean a concept nobody has named yet—name it, and the scenarios shrink into one rule or table.

## Split axes

Pick whichever axis keeps every piece a real user outcome:

* **Workflow steps:** first and last steps now, middle steps later.
* **Happy path first:** core working path now, rare error recoveries or variations later.
* **Business rules:** core rule now (flat fee), exceptions and variations later (tiered or distance fee).
* **Data shape:** single item or one format now, bulk or extra formats later.
* **CRUD operations:** split *"manage X"* into view, add, edit, and delete.
* **User roles:** one slice per distinct role's need.
* **Simple before clever:** exact match or manual step now, fuzzy search, ranking, or optimization later (unless a constraint sets a hard floor).
* **Break out unknowns:** settle a blocking unknown with a quick throwaway spike before splitting further.

## Slice order & detail

* **Walking skeleton first:** on a new product, Slice #1 is the simplest end-to-end pass through real storage, interface, and `./check`.
* **Detail just in time:** write full scenarios only for the next slice (Story #1 on a new product); leave later slices as one-line draft titles until the current slice runs live.
* **Risk, then value:** once Slice #1 runs live, revise draft titles and order later slices by riskiest assumption/learning first, then user value.
