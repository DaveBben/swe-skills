# Experiment 6: does align load when it should?

## Question

Does `align` load for vague requests, feature-level requests and anything that deserves a user story, and stay out of small, clear tasks?

## Arms

* **Old:** the `align` description in swe 2.2.0.
* **New:** the description in swe 2.2.1. Nothing else differs.

## Steps

1. Tune the description on the 24 `DEV` phrases in `phrases.py`. No phrase from either set may appear in the description.
2. Run the 75 `GATE` phrases once per arm: 40 that should load `align`, 35 that should not.

```bash
python3 run.py <plugin folder> dev
python3 run.py <plugin folder> gate out.json
```

Each phrase opens a real Claude Code session (Opus 5.6, xhigh effort) in a throwaway copy of a small shift-scheduling app, with seven other plugins on. It counts as loaded if the session calls `align` before it first tries to edit a file, finishes its answer, or reaches 12 turns.

## Primary outcome

Share of the 75 phrases handled correctly. The bar, set by Dave before the run, is 95%.

## Limits

* One run per phrase, one model, one small app.
* The phrases and their labels were written by Claude, not taken from real sessions.
* The author's own hooks, permissions and connected services are off.
