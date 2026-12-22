# Domain spike playbooks

Loaded on demand by `spike-runner`. Read only the section matching your spike.

## Connecting two systems
* Read both sides' contracts first (schemas, interfaces, auth, limits).
* Map every touchpoint with running systems (callers, locks, shared quotas, job timing).
* Prove each through the thinnest real path; mark anything unreachable `untested`.

## Third-party API
* Read auth, quota, webhook, sync, and versioning docs first; tag every fact `read docs`, `seen in sandbox`, or `seen in production`.
* Run the thinnest real sandbox path across the top risks (auth/refresh, write, webhook/poll delay, error/rate-limit response).
* Save sanitized real request, response, error, and webhook payloads (zero secrets or PII) in the scratch directory and list them under `Fixtures` so the caller can promote them into a recorded local fake.
* Turn each discovered vendor quirk into a product question for the person.

## Parameter or setting sweep ("which value works best")
* Test across the full allowed range under the same harness; report the curve, spread, and diminishing-returns knee.
* Pick on one sample and verify on a second holdout sample to avoid overfitting.

## Performance or load
* Use production-shaped data at target scale in a target-like environment (slowest supported device/network for clients) with an optimized build or benchmark harness.
* Report p50, p95, p99, and max (never mean alone), separating warm and cold runs.
* Change one variable at a time, profile hotspots, and record errors and saturation alongside latency.

## ML or eval
* Compare against a baseline on the same eval with splits frozen before run 1 (tune on validation, read test once).
* Run at least 3 seeds, confirm a constant output scores badly, calibrate any LLM judge against human labels with swapped order, read at least 20 real outputs including failures, and pin data, model snapshot, versions, seed, and prompt.

## Concurrency or failure
* One green run proves nothing. Use the language's race detector where available and stress with repeated runs, injected delays, killed processes, or dropped connections against a stated pass count. State that passing is evidence, not proof.

## Feasibility of a change
* Prototype in a scratch clone until the build and existing tests pass or the timebox ends. Report every breakage encountered, what remains, and a rough effort estimate.

## Infrastructure or cost
* Use an isolated sandbox account or namespace, tag every resource, tear everything down before reporting, and pair a short real run's billing output with the price list.

## Security (exploitability)
* Test strictly against a local or staging copy the person owns. Deliver a PoC proving impact plus a patched negative control; keep exploit details only in your report.

## UI or UX mock
* Build a throwaway clickable mock with nothing wired up behind it and report how to open it on desktop and mobile. State clearly that it is throwaway.

## Hardware or real device
* Simulators only rule things out; measure on the real device and record revision, firmware, and power state. Stop and report any step needing human hands.

## Library behavior
* Write the smallest script exercising the behavior on the exact version pinned by the repository.
