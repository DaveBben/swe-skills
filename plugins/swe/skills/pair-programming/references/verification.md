# Verification

Pick the cheapest check that fails on a wrong build of what must hold. A unit test with a fake cannot prove "replies within 2 s" on the real device; name the check that can.

The branch's tests prove every criterion (`AC-n`). Anything past them is a suggestion: say what it would catch, and the person decides. A check that needs a live system is theirs to run or grant.

## Before production (on the branch)

| What must hold | Cheapest check that proves it |
|---|---|
| One rule, calculation, or fixed bug | Unit or regression test (the default) + repo lint/type checks |
| Public interface with cheap real dependencies, or a full user journey | Component / acceptance test; smoke test once a path works end to end |
| An invariant over all inputs, or untrusted input (uploads, parsers, network) | Property-based test or fuzz test |
| Agreement with another service or third-party API | Contract test checked on both sides |
| Latency, memory or size limit (`C-n`) | Benchmark on target-like hardware |
| Doubts about test strength on critical logic | Coverage (to spot gaps, never as a target) or mutation test on changed lines |
| User-facing screen or workflow | UI layout test + a person trying the task |
| Money, credentials, personal data, or critical invariants (locks, ledgers) | Threat model before coding; pen test before release; formal verification only where one bug is catastrophic |

## Deploy (before users reach it)

Suggest when a constraint names a load or the change replaces a live path:

* **Real dependencies & settings:** integration test deployed against real services; startup config check that fails fast on missing/placeholder values.
* **Peak load, leaks, or live parity:** load test against the constraint's number; soak test for leaks; shadow/tap-compare copies of real traffic against the old build.

## Release (as users get it)

Suggest when a change is hard to undo (e.g., migrations) or hits everyone at once—the branch may need code for these:

* **Gradual exposure:** feature flag (with tested off path), canary rollout, or traffic shaping by region/cohort.
* **Immediate visibility:** exception tracking and alerts on the new path.

## After release (time-measured success measures)

Before the merge request, check whether the branch logs or counts what the PRD's post-launch success measures need:

* **Observability & diagnostics:** request-level logs/tracing, real-user monitoring, profiling under live load, and immutable audit logs where required—enough for on-call to tell what broke and what to do.
* **Live validation:** teeing live traffic to analytics, A/B testing against a success measure, chaos testing for dependency failures, and dynamic exploration.
