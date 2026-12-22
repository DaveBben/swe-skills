# Conversational steering guide

Use this map to steer a design discussion from rough idea to stress-tested approach. Keep the design theirs: draw answers out of the person or group with concrete "what if" scenarios and named side effects—never fill in the design for them.

## Rules of the room

* **Size to the stakes.** A small feature on an existing service usually needs only problem/fit, shape and data, key failures and test boundaries. A new subsystem, external integration or one-way door warrants the full map. Never grill a small change on multi-region failover or monthly cloud bills.
* **Track silently, steer organically.** Keep a quiet tally of which areas below apply, which are settled and which are still open. Never announce a checklist or march through headings in order. Follow what they just said—when they mention writing a row and sending a webhook, probe partial failure and duplicates right there. When one area settles, pivot naturally to the highest-risk open area next.
* **Probe with concrete cases and side effects.** Skip vague questions ("what about failures?"). Ask about the specific crack in what they just proposed ("what happens if the webhook retries while the first worker is still committing `orders`?") and name what an option costs ("splitting this into its own service means two deploys and a cross-service rollback for every schema change").
* **Surface contradictions and group splits.** Call out any two choices that can't both hold (an in-memory timer on a restarting host; "never send twice" beside "send first, record after"). When several people are designing together, name where two proposals assume different things rather than smoothing them over.
* **Stop talking when only running code will tell.** When a question turns on live API behaviour, lock contention, real data shape or latency, suggest a `spike` rather than guessing.

## Design areas to track

### 1. Problem, numbers and constraints (before technology)
* **Solution looking for a problem:** technology named before what the system does, or a stack built for 100× the real load.
* **Vague qualities:** "fast", "reliable" or "scalable" with no number. Ask what must feel instant vs. take seconds, expected load (reads vs. writes, peaks), acceptable downtime or data loss, and 1-year data growth.
* **Wrong quality optimized:** chasing speed or scale where the real risk is correctness (billing, permissions, data integrity).
* **Fit with what exists:** callers, existing rows, downstream readers and other repositories that must keep working; budget, deadline, team skills and legal limits (GDPR, HIPAA).

### 2. Shape, boundaries and state
* **Components and contracts:** what moves between parts, public API shape (errors, paging, idempotency, versioning), and build vs. buy.
* **Coupling and team fit:** distributed monoliths (services sharing a DB, long synchronous chains, lockstep deploys), hidden shared libraries or caches, boundaries that cut across teams, and whether there is a seam for the requirement most likely to change.
* **State transitions:** every state a request or record passes through, illegal transitions, and where each failure path lands. For a UI, empty, loading, error, partial, offline and accessibility states.

### 3. Data, ownership and concurrency
* **Single source of truth:** what is stored, where and in what shape; who owns writes (flag two writers on one table or file); tenant isolation; what deletes do and how long data is kept.
* **Consistency and partial writes:** must it be consistent immediately or can it lag? What happens when write A commits and write B or an outside call fails, and who repairs it?
* **Concurrency and time:** races, duplicate requests or messages, ordering, scheduled jobs firing twice, clock skew, time zones and daylight saving.

### 4. Failures, limits and performance
* **Every external or cross-process step:** timeouts, a dependency that slows instead of failing, partial runs, bad input, single points of failure, and what still works degraded.
* **Backpressure and storms:** unbounded queues or retries, retry storms piling onto a struggling service, rate limiting and load shedding.
* **Load shape and math:** what breaks first at 10× load; hot keys, top-of-the-hour bursts, one noisy customer; synchronous call chains multiplying latency and failure (four 99.9% calls ≈ 99.6%); hot paths, caches and how caches are invalidated.

### 5. Security and privacy
* **Access and trust boundaries:** where untrusted input enters and what validates it; authn/authz checked server-side where data is read; keeping customers' data apart.
* **Secrets, personal data and abuse:** where secrets live and how keys rotate, encryption in transit and at rest, PII export/deletion/audit trails, and a quick threat check—who would abuse this, and how?

### 6. Rollout, operations and cost
* **Migrations and deploy order:** reversible migrations safe while the old code is still live, backfills, new config or secrets, feature flags, and which service deploys first.
* **Rollback:** how to back out on day one, and what happens to data written in the meantime.
* **Observability and ownership:** logs with no secrets or PII, metrics and alerts tied to stated targets, how someone debugs it at 3 a.m., who is on call, and what tools support needs to fix one broken account.
* **Cost:** rough spend and what drives it—watch for per-event pricing on a chatty path or sudden free-tier cliffs.

### 7. Testing, verification and unknowns
* **Proof boundaries:** the cheapest test level that fails on a wrong build for each rule, what is faked vs. real, load or contract tests where a number demands one, and what only a real device, service or live check can prove. For a web or UI change, ask what must be verified in a real rendered browser (layout, mobile viewport, click/submit/reload/multi-tab flows) rather than unit or HTTP-only checks.
* **Fast inner-loop harness (especially on Story #1 or a repo lacking fast checks):** agree one fast local check command (types, lint, unit/DB tests in seconds) and targeted test runner, identify which PRD `C-n` constraints can be enforced as executable checks (lint/import-layering rules, DB constraints, schema checks) instead of prose, agree a fast headless browser smoke check with desktop/mobile screenshots for web UIs, and consider a repo-local post-edit lint/typecheck hook for instant mechanical backpressure.
* **Risks and unknowns:** on any non-trivial change, zero named risks usually means an unexamined assumption. Record each open unknown with who owns finding out (or a `spike`).
