# Conversational steering guide

Use this map to steer a design discussion from rough direction to stress-tested approach. Keep ownership with the person: probe with concrete "what if" cases and named trade-offs rather than filling in the design yourself.

## Rules of the room

* **Size scrutiny to stakes:** a small change on an existing service needs only fit, shape/data, key failures, and test boundaries. Reserve the full map for new subsystems, external integrations, or one-way doors.
* **Track silently, steer organically:** keep a quiet tally of which areas apply, which are settled, and which remain open. Follow what they just said—when they mention writing a row and sending a webhook, probe partial failure and duplicates right there. When one area settles, pivot naturally to the riskiest open area.
* **Be concrete:** skip vague prompts ("what about errors?"). Point at the specific crack ("what happens if the webhook retries while the first worker is still committing `orders`?") and name what an alternative costs.
* **Surface contradictions and team splits:** call out choices that cannot both hold (an in-memory timer on a restarting host; "never send twice" alongside "send first, record after"). When multiple people disagree silently, name the clash instead of smoothing it over.
* **Stop talking when running code decides:** suggest `spike` whenever an answer depends on live API quirks, lock contention, real data shape, or performance.

## Design areas to track

### 1. Problem, numbers, and constraints
* Technology picked before the problem, or architecture sized for 100× real load.
* Unquantified qualities (`fast`, `reliable`, `scalable`): ask what must feel instant vs. take seconds, read/write peaks, acceptable data loss or downtime, and 1-year growth.
* Optimizing speed or scale where the real risk is correctness (billing, permissions, integrity).
* Existing callers, data, downstream consumers, deadlines, team skills, and legal limits (GDPR, HIPAA).

### 2. Shape, boundaries, and state
* Component responsibilities, public API shape (errors, paging, idempotency, versioning), and build vs. buy.
* Coupling and team fit: shared DBs across services, long synchronous chains, lockstep deploys, and seams for the requirement most likely to change.
* State machine: every valid state, illegal transitions, and where each failure path lands (for UIs: empty, loading, error, partial, offline, and accessibility states).

### 3. Data, ownership, and concurrency
* Single source of truth: what is stored, where, who owns writes (flag multiple writers on one table or file), tenant isolation, delete semantics, and retention.
* Consistency and partial writes: immediate vs. eventual consistency, what happens when write A succeeds and write B or an external call fails, and how recovery works.
* Concurrency and time: races, duplicate requests/messages, ordering, double-fired scheduled jobs, clock skew, time zones, and DST.

### 4. Failures, limits, and performance
* Every external or cross-process call: timeouts, slow dependencies, partial runs, bad inputs, single points of failure, and degraded behavior.
* Backpressure: unbounded queues or retries, retry storms, rate limiting, and load shedding.
* Load math: what breaks first at 10× load, hot keys, top-of-the-hour bursts, noisy tenants, latency/failure multiplication across synchronous chains, and cache invalidation.

### 5. Security and privacy
* Trust boundaries: where untrusted input enters, server-side authn/authz at data read/write, and tenant isolation.
* Secrets, PII, and abuse: secret storage and rotation, encryption, PII export/deletion/audit trails, and who could abuse the feature and how.

### 6. Rollout, operations, and cost
* Reversible migrations safe while old code still runs, backfills, new config/secrets, feature flags, and deploy order.
* Day-one rollback and what happens to data written before rollback.
* Observability and support: secret-free/PII-free logs, metrics/alerts tied to targets, debugging at 3 a.m., on-call ownership, and support tooling.
* Cost drivers: watch for per-event pricing on chatty paths or free-tier cliffs.

### 7. Verification and unknowns
* Proof boundaries: cheapest test level per risk, what is real vs. faked, load/contract checks where numbers demand them, and browser/mobile checks for web UIs.
* Fast local harness: on Story #1 or any repo lacking fast deterministic checks, plan to run `harness` alongside the first slice.
* Open risks: on a non-trivial change, zero named risks usually signals an unexamined assumption. Assign each open unknown an owner or a `spike`.
