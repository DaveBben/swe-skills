# Edge-case probes

Skip any probe that cannot occur, and drop rare, low-cost noise. If a probe lands on something out of scope, don't add it to the slice, but do ask what a person who hits it sees and can do. For probes that apply, pin the **decision boundary** inside the rule rather than just naming the topic.

## User behavior & UI

*Skip UI-only items for headless APIs, CLIs, background services, or firmware.*

1. **First-time & empty states:** brand-new user, zero items (especially when no "next" or default value exists), optional fields left blank, first boot, missing config or calibration, or cold cache.
2. **Bad, messy, or hostile input:** exact match/duplicate rules (case, extra spaces, punctuation like `"C"` vs. `"C++"` or `"foo-bar"` vs. `"foo bar"`), blank vs. whitespace-only, pasted formatting or line breaks, emoji/accents/RTL text, very long strings, malformed/truncated/out-of-range payloads, bad encoding/units/checksums, missing fields, abusive content, or injection.
3. **Repeated & concurrent actions:** double-clicks or double-submits, the same person in two tabs or devices acting on a stale screen, simultaneous edits, or a last-item race—who wins, and what does the loser see?
4. **Interrupted flows & deep links:** refresh, browser back/forward, navigating to another screen and returning, or closing a tab or app with unsaved changes—what survives, is it scoped per item, and what clears it? Opening a bookmarked or shared link while signed out (where they land after signing in) or to a deleted/archived item, or skipping prerequisite steps.
5. **Permissions, abuse & privacy:** signed out or session expired mid-action, unauthorized role or tenant, wrong/expired token, URL/ID tampering, revoked OS permission (camera, location, notifications, files), locked hardware interface, error messages revealing whether an account exists, or brute-force/spam.
6. **Edits, undo & account lifecycle:** accidental action/undo (and how a typo or a wrong generated result is put right when delete or edit is out of scope), parent record edited or deleted after action, stale persisted/cached state, or a user deleting their account / the only owner leaving (what happens to owned data and assignments?).
7. **Devices, accessibility & feedback:** small phone vs. wide screen, touch vs. keyboard-only vs. screen reader, browser autofill, where key actions (like "Add") are reachable mid-flow, loading/success/error feedback (and whether typed input is kept on error), and duplicate or muted/unsubscribed notifications.

## Systems, data & runtime

8. **Limits & resource exhaustion:** zero/negative/max values, integer overflow, memory/flash/disk/queue full, rate limits, pagination, or bulk input.
9. **Ordering, retries & low-level concurrency:** duplicate webhooks or events, retries (is saved input locked or editable on retry, and does a pending failure block the rest of the flow or let other items continue?), what the next success produces after a reset or failure, replayed packets, late or out-of-order messages, multi-thread/ISR contention, or locks/deadlocks.
10. **Offline, flaky links & dependency loss:** airplane mode, slow or down upstream, valid response with a blank required field or model refusal (fallback vs. failure), max wait/retry time before the user sees an error, reconnect sync conflicts, dropped Bluetooth/serial/peripheral link, or noisy/missing sensor readings.
11. **Halfway failures, crashes & power loss:** DB, network, downstream, or flash/disk write error midway (what state must stay atomic, clean, and untouched?), `SIGTERM`, app OS-killed, dropped connection mid-stream, or brownout/power loss mid-write.
12. **Time, clocks & expiry:** timezones/DST and local vs. UTC cutoffs, which timestamp anchors schedules or windows when actions are late or retried later (due vs. submit vs. completion time), clock skew (wall vs. monotonic clock), expired tokens/leases/TTLs, timeouts/watchdogs, and deterministic tie-breaking sort order.
13. **Upgrades, migrations & version skew:** old client talking to new server (or vice versa), rolling deploys, schema/config/EEPROM migration, rollback, or interrupted OTA update.
14. **Unattended failure & safe fallback:** when no user is watching (background jobs, daemons, firmware), what is the safe/degraded resting state, what retries vs. dead-letters, and how is a human alerted?
