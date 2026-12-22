# Domain spike playbooks

Loaded on demand by `spike-runner`. Read only the section that matches your spike kind.

## Connecting two systems
* Read both sides' contracts first (schemas, interfaces, auth, limits).
* List every touchpoint with running systems (callers, locks, shared quotas, job timing).
* Prove each through the thinnest real path; mark anything unreachable `untested`.

## Third-party API
* Read auth, quota, webhook, sync, and versioning docs first; tag every fact `read docs`, `seen in sandbox`, or `seen in production`.
* Exercise the thinnest real sandbox path across the top risks (auth/refresh, write, webhook/poll delay, error response).
* Capture sanitized real response/error/webhook payloads (zero secrets or PII) in the scratch directory and note their paths so the caller can promote them into reusable local Digital Twin test fixtures.
* Turn each vendor quirk into a product question for the person.

## Parameter or setting sweep ("which value works best")
* Test values across the full allowed range through the same measurement; report the curve, spread, and diminishing-returns knee.
* Select on one data sample and confirm on a second holdout sample to avoid overfitting.

## Performance or load
* Use production-shaped data at target scale in a target-like environment (slowest supported device/network for clients) on an optimised build or proper benchmark harness.
* Report p50, p95, p99, and max (never mean alone), keeping warm and cold runs separate.
* Change one variable at a time, profile where time goes, and track errors/saturation alongside latency.

## ML or eval
* Compare against a baseline through the same eval with splits fixed before the first run (tune on validation, read test once).
* Run at least 3 seeds, verify a constant output scores badly, check any LLM judge against human labels with swapped order, read at least 20 real outputs (including failures), and pin data, model snapshot, versions, seed, and prompt.

## Concurrency or failure
* One green run proves nothing; use the language's race detector where available and stress with repeated runs, injected delays, killed processes, or dropped connections against a stated pass count. State that passing is evidence, not proof.

## Feasibility of a change
* Prototype in a scratch clone until the build and existing tests pass or the timebox ends. Report every breakage met, what remains, and effort estimate.

## Infrastructure or cost
* Use an isolated sandbox account/namespace, tag every resource, tear everything down before reporting, and pair a short real run's billing output with the price list.

## Security (exploitability)
* Test only against a local or staging copy the person owns. Deliver a PoC showing impact plus a patched negative control; keep the finding only in your report.

## UI or UX mock
* Build a throwaway clickable mock with nothing wired up behind it and report how to open it on desktop and mobile. State clearly that it is throwaway.

## Hardware or real device
* Simulators only rule things out; measure on the real device and record revision, firmware, and power state. Stop and report any step needing human hands.

## Library behaviour
* Write the smallest script exercising the behaviour on the exact version pinned by the repository.
