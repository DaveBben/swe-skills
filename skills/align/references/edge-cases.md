# Edge-case probes

These add to the rule edges in step 4 of the skill. Skip any probe that cannot occur, and drop rare, low-cost noise. If a probe lands on something out of scope, don't add it to the slice, but do ask what a person who hits it sees and can do.

## User behavior & UI

*Skip UI-only items for APIs, CLIs, background services, or firmware.*

1. **First-time & empty states:** brand-new user, zero items (especially when there is no "next" or default to show), optional fields left blank, first boot, missing config or calibration, cold cache.
2. **Bad, messy, or hostile input:** blank vs. whitespace-only, pasted formatting or line breaks, emoji/accents/RTL text, very long strings, malformed, truncated, or out-of-range payloads, bad encoding/units/checksums, missing fields, abusive content, injection.
3. **Repeated & concurrent actions:** double-clicks or double-submits, two tabs or devices acting on a stale screen, simultaneous edits, or a last-item race. Who wins, and what does the loser see?
4. **Deep links & skipped steps:** a bookmarked or shared link opened while signed out (where do they land after signing in?), a link to a deleted or archived item, or jumping past a prerequisite step.
5. **Permissions, abuse & privacy:** signed out or session expired mid-action, wrong role or tenant, expired token, URL/ID tampering, revoked OS permission (camera, location, notifications, files), locked hardware interface, error messages revealing whether an account exists, brute-force/spam.
6. **Edits, undo & account lifecycle:** accidental action, parent record edited or deleted afterwards, stale cached state, a user deleting their account, or the only owner leaving. What happens to what they owned?
7. **Devices, accessibility & feedback:** small phone vs. wide screen, touch vs. keyboard vs. screen reader, browser autofill, where key actions (like "Add") are reachable mid-flow, loading/success/error feedback, whether typed input is kept on error, duplicate or muted notifications.

## Systems, data & runtime

8. **Limits & resource exhaustion:** zero/negative/max values, integer overflow, memory/flash/disk/queue full, rate limits, pagination, bulk input.
9. **Delivery & low-level concurrency:** duplicate, replayed, late, or out-of-order events, multi-thread/ISR contention, locks/deadlocks.
10. **Offline & flaky links:** airplane mode, sync conflicts on reconnect, dropped Bluetooth/serial/peripheral link, noisy or missing sensor readings.
11. **Halfway failures & crashes:** DB, network, or disk/flash write error midway, `SIGTERM`, app killed by the OS, connection dropped mid-stream, power loss mid-write. What must stay atomic and untouched?
12. **Clocks & expiry:** DST, local vs. UTC cutoffs, clock skew (wall vs. monotonic), expired tokens/leases/TTLs, watchdogs.
13. **Upgrades & version skew:** old client with new server (or vice versa), rolling deploys, schema/config/EEPROM migration, rollback, interrupted OTA update.
14. **Unattended failure:** with no user watching (background jobs, daemons, firmware), what is the safe resting state, what retries vs. dead-letters, and how is a human alerted?
