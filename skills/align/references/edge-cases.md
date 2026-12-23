# Align reference: interviewing, slicing, edge cases & template

People usually know the happy path; they rarely think through empty states, races, or halfway failures until launch day. Surface concrete examples they can react to and correct quickly.

## How to ask

* **Open before closed:** ask who, what, and why open—no options or recommendation—so you don't anchor the goal.
* **Past before hypothetical:** *"walk me through the last time this happened"* (or the closest workaround used today) beats *"what would you want?"*.
* **Recommend bounded defaults on edges:** batch 2–3 closely related edge cases with a recommended default so "yes" accepts them, stating what the alternative changes.
* **Concrete values over fuzzy words:** replace *"fast"*, *"valid"*, or *"handles errors"* with real values and exact visible outcomes.
* **Probe solutions gently:** when someone names a mechanism (*"add a cache"*, *"use OAuth"*), ask why once to uncover the real need—often a simpler design eliminates entire failure classes.
* **Catch overloaded words:** flag domain terms that could mean two things (*"does 'claimed' mean temporarily reserved or permanently taken?"*).
* **Distinguish `N/A` from `unknown`:** drop topics that cannot happen; record real unknowns under `Open questions` with who can answer them.
* **Post-launch risk check:** ask *"what could go badly a month after launch?"* before adding risks they missed.

## Vertical slicing guide

A slice is the right size when one person can hold all of it in their head and verify it by trying the live app.

* **Vertical vs. horizontal:** *"host adds a gift and guest claims it"* is vertical; *"build DB schema"* or *"build API layer"* is horizontal (leave task breakdown to design and implementation).
* **Split smells:** more than ~5–6 scenarios, *"and"* joining two independent journeys, or inability to state "done" in one sentence.
* **Split axes** (pick whichever keeps every slice a real user outcome):
  * **Workflow steps:** first and last steps now, middle steps later.
  * **Business rules:** core rule now, exceptions and variations later.
  * **Data shape:** single item or one format now, bulk or extra formats later.
  * **Simple before clever:** exact match or basic view now, search/ranking/optimization later.
* **Slice order:** Slice #1 is the walking skeleton (real persistence + real UI path + `./check`). After it runs live, order remaining slices by riskiest assumption/learning first, then user value.

## Ten edge-case probes

Skip any probe that cannot occur or is already out of scope; drop rare, low-cost noise:

1. **Nothing there:** empty state, zero items, all items consumed/claimed, or first-run user.
2. **Too much / limits:** max lengths, zero or negative counts, pagination, bulk input, or overflow.
3. **Bad or hostile input:** malformed URLs/text, missing required fields, abusive content, or injection.
4. **Happens twice (idempotency):** double-click submit, browser retry, or replayed request.
5. **Two actors at once:** concurrent edits or last-item race—who wins, and what does the loser see?
6. **Not allowed:** unauthorized role, wrong/missing link or token, expired session, or another user's record.
7. **Fails halfway & post-failure state:** DB, network, or downstream error midway—what state must stay clean and untouched?
8. **Interrupted partway:** back button, page refresh, dead tab, or signed-out deep link.
9. **Time, expiry & ordering:** stale tabs, expired links/invites, timezones, and tie-breaking sort order.
10. **Lifecycle & undo:** accidental action/undo, or parent record edited/deleted after someone acted on it.

## Two-products ambiguity check

Before read-back, scan every scenario for wording that two builders could interpret differently:

* Unquantified words and vague time words (`recent`, `overnight`, `yesterday`, `reasonable`).
* Single examples that hide sort order, tie-breaking, or caps.
* Overloaded domain terms used in two senses.
* Implementation details (tables, libraries, file paths) leaked into behavioral scenarios.
* Scenarios that contradict each other or leave a blocking open question unresolved.

## Scenario template

Keep scenarios short, concrete, and free of implementation details. Treat this note as ephemeral working alignment—once implemented, the automated tests are the permanent spec. Use a markdown table when one rule has several input/output rows.

```markdown
# <Slice title>

**Goal:** <One sentence: who can do what, and why.>
**Constraints:** <Optional 1–4 merge-checkable limits, e.g., mobile viewport, no user accounts>

## Scenarios

### AC-1: <Happy path rule>
Given <exact preconditions with real values>
When <one observable action>
Then <every visible outcome and side effect>

### AC-2: <Boundary or failure case>
Given <exact preconditions>
When <invalid, concurrent, repeated, or failing action>
Then <exact rejection or recovery behavior, and what state stays unchanged>

## Out of scope (for now)
- <Deferred feature or journey>

## Open questions
- <Blocking unknown and who answers it — omit section when empty>
```

A slice is not ready to build while an open question could still change a scenario.
