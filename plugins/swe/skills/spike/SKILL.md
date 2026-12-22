---
name: spike
description: "Use first, instead of experimenting in this conversation, whenever an unknown must be settled by running code before deciding or building—or when framing, filing, or reviewing a spike: measuring against a real API or database, testing whether two systems work together or lock/lose data/scale, sweeping parameters or comparing approaches by running them, benchmarking or load-testing, checking real library or API behavior, or building a throwaway clickable UI mock to react to ('try it', 'find out whether', 'measure', 'does it actually', 'proof of concept', 'mock up', 'throwaway', 'write a spike for whether Postgres full-text search is fast enough', 'create a spike ticket', 'is this spike well framed', 'what do we need to learn about the Stripe API'). Also invoked by `story` or `talk-it-through` when an unknown blocks a rule or hard-to-undo choice. Not for facts answered by a doc, source file, or read-only lookup (`explorer`); not for production code (`pair-programming` or `building`); not for debugging why existing code broke (`bug`)."
---
# Spike

A spike is a timeboxed experiment whose measured outcome changes a decision. If documentation, source code, or a single read-only command answers the question, use `explorer` instead and say so briefly.

## Choose the lane

* **Quick local check (solo or ~5-minute sanity check):** skip the four-line frame and tracker ticket. Confirm the single question and pass/fail bar in one sentence, launch `spike-runner` in a scratch directory (or run a tiny local script inline if trivial), report the measured result, and move on.
* **Framed spike (team, filed for later, third-party API, costly/risky, or performance/ML):** follow steps 1–6 below.

## Framed spike workflow

1. **Frame it in four lines** (propose a draft and let the person adjust):
   ```text
   Decision: pass → <next step>; fail → <next step>
   Question: <falsifiable outcome with its bar, plus data size, load, and environment where relevant>
   Finish line: <script printing pass/fail against the bar, or the person's verdict for UI mocks>
   Timebox: <attempts, minutes, or spend cap if run now; 1–3 days if filed>
   ```
   For a new third-party API, pick framing questions from [references/integration.md](references/integration.md). For a throwaway clickable UI mock, omit numeric bars and set `Finish line` to the person clicking through on desktop and mobile.
2. **Validate the frame:** fix any gap where pass and fail lead to the same step, nothing can miss the bar (except UI mocks), scale/perf uses toy data or omits environment, multiple independent questions are bundled together, the question won't fit the timebox, or it ships real product code instead of throwaway learning code.
3. **File or run:** in team mode or when deferred, file a `spike` ticket with the four lines blocking its parent story and stop.
4. **Run via `spike-runner`:** keep raw probe code and logs out of this conversation.
   * Ask before granting external credentials, sandbox access, or live writes.
   * Launch one `spike-runner` per independent question in parallel; keep competing options inside a single `spike-runner` so measurements share the same harness.
5. **Report and promote reusable fixtures:**
   * Report the outcome against the bar, measurement conditions vs. production, surprises, dead ends, and remaining gaps. An expired timebox is `inconclusive`—recommend extending, adjusting, or dropping.
   * **Promote third-party API fixtures:** if `spike-runner` captured sanitized real request, response, error, or webhook samples under `Fixtures`, offer to copy them into the repo (e.g. `tests/fixtures/<service>/`) to power a recorded local fake. Keep all other spike code throwaway—never merge it.
6. **Feed back to the decision:** update the story, invoke `adr` if a hard-to-undo choice settled, or slice follow-ups via `story`, and close any spike ticket.

## Reviewing an existing spike

Audit it against step 2 and list every gap with its fix without editing unless asked.
