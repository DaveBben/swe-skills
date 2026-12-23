# Align reference: interviewing, slicing, edge cases & template

People usually know the happy path; they rarely think through empty states, races, or halfway failures until launch day. Surface concrete examples they can react to and correct quickly.

## How to ask

* **Open before closed, one at a time:** ask who, what, and why open—one question per turn, in the user's words, with no options or recommendation—so you don't anchor the goal.
* **Hold back dependent questions:** wait to ask follow-ups whose relevance depends on a question still open.
* **Past before hypothetical:** *"walk me through the last time this happened"* (or the closest workaround used today) beats *"what would you want?"*.
* **Recommend bounded defaults on edges:** batch 2–3 closely related edge cases with a recommended default so "yes" accepts them, stating what the alternative changes.
* **Concrete values over fuzzy words:** replace *"fast"*, *"valid"*, or *"handles errors"* with real values and exact visible outcomes.
* **Check variations and side effects:** ask where the same action gives a different result (states, modes, tiers) and what secondary side effects must occur (notifications, audit logs, webhooks, events, metrics, or other affected roles).
* **Probe solutions gently:** when someone names a mechanism (*"add a cache"*, *"use OAuth"*), ask why once to uncover the real need—often a simpler design eliminates entire failure classes.
* **Catch overloaded words:** flag domain terms that could mean two things (*"does 'claimed' mean temporarily reserved or permanently taken?"*).
* **Distinguish `N/A` from `unknown`:** drop topics that cannot happen; record real unknowns under `Open questions` with who can answer them.
* **Post-launch risk check:** ask *"what could go badly a month after launch?"* before adding risks they missed.

## Vertical slicing guide

A slice is the right size when one person can hold all of it in their head and verify it against the live system (app, API, CLI, or device).

* **Vertical vs. horizontal:** *"host adds a gift and guest claims it"* (or *"sensor reads value, persists it, and exposes it over the API"*) is vertical; *"build DB schema"* or *"write driver layer"* is horizontal (leave task breakdown to design and implementation).
* **Split smells:** more than ~5–6 scenarios, *"and"* joining two independent journeys, or inability to state "done" in one sentence.
* **Split axes** (pick whichever keeps every slice a real user outcome):
  * **Workflow steps:** first and last steps now, middle steps later.
  * **Business rules:** core rule now, exceptions and variations later.
  * **Data shape:** single item or one format now, bulk or extra formats later.
  * **Simple before clever:** exact match or basic view now, search/ranking/optimization later.
* **Slice order:** Slice #1 is the walking skeleton (real end-to-end path across storage/hardware/interface + `./check`). After it runs live, order remaining slices by riskiest assumption/learning first, then user value.

## Edge-case probes

Skip any probe that cannot occur or is already out of scope; drop rare, low-cost noise:

1. **Nothing there / uninitialized:** empty state, zero items, missing config or calibration, first boot, or cold cache.
2. **Limits & resource exhaustion:** zero/negative/max values, integer overflow, memory/flash/disk/queue full, rate limits, pagination, or bulk input.
3. **Bad, corrupt, or hostile input:** malformed, truncated, or out-of-range payloads, bad encoding/units/checksums, missing fields, abusive content, or injection.
4. **Happens twice or out of order (idempotency & ordering):** duplicate webhooks/events, retries, double-submits, replayed packets, or late/out-of-order messages.
5. **Concurrent actors & races:** simultaneous writes, last-item race, multi-thread/ISR contention, or lock/deadlock—who wins, and what does the loser see?
6. **Not allowed / missing permissions:** unauthorized role or tenant, wrong/expired token, revoked OS permission (camera, location, notifications, files), or locked hardware interface.
7. **Offline, flaky links & dependency loss:** airplane mode, slow or down upstream, reconnect sync conflicts, dropped Bluetooth/serial/peripheral link, or noisy/missing sensor readings.
8. **Fails halfway & post-failure state:** DB, network, downstream, or flash/disk write error midway—what state must stay atomic, clean, and untouched?
9. **Interrupted, backgrounded, or power-lost:** process `SIGTERM`, app backgrounded or OS-killed, browser refresh/back, dropped connection mid-stream, or brownout/power loss mid-write.
10. **Time, clocks & expiry:** timezones/DST, clock skew (wall vs. monotonic clock), expired tokens/leases/TTLs, timeouts/watchdogs, and tie-breaking sort order.
11. **Upgrades, migrations & version skew:** old client talking to new server (or vice versa), rolling deploys, schema/config/EEPROM migration, rollback, or interrupted OTA update.
12. **Lifecycle, edits & undo:** accidental action/undo, parent record edited/deleted after action, or stale persisted/cached state.
13. **Unattended failure & safe fallback:** when no user is watching (background jobs, daemons, firmware), what is the safe/degraded resting state, what retries vs. dead-letters, and how is a human alerted?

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
**Constraints:** <Optional 1–4 merge-checkable limits, e.g., mobile viewport, <50 ms p95, RAM/flash cap, offline-first, no user accounts>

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
