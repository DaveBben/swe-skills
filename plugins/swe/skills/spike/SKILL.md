---
name: spike
description: "Use first, instead of investigating or experimenting in this conversation, whenever a question has to be settled by trying before something is decided or built, or a spike is to be framed, filed, reviewed or recorded: measuring something against a real API or database, trying whether two systems work together or whether something locks, loses data, breaks or scales, comparing settings or approaches by running them, timing or load-testing, checking how a library or API really behaves in a case that matters, or a throwaway prototype, clickable mock or mock-up of a page or email to react to. People say 'try it', 'find out whether', 'measure', 'does it actually', 'proof of concept', 'mock up', 'throwaway', 'write a spike for whether Postgres full-text search is fast enough', 'create a spike ticket that blocks the export story', 'is this spike well framed' or 'what do we need to learn about the Stripe API before we commit'. Also when the story or talk-it-through skill meets an unknown that could change a criterion or a hard-to-undo choice. Not for a fact one document, the source or one read-only command answers, which an explorer agent finds; not for the real change; not for debugging why something already broke. Supports quick informal local checks as well as framed spikes run via spike-runner in a scratch directory, saving sanitized API traces as reusable test fixtures."
---
# Spike

A spike is a timeboxed experiment whose result changes a decision. If docs, source code, or one read-only command answers it, launch `explorer` instead and say so briefly.

## Size ceremony to the experiment

* **Informal quick check (solo or ~5-minute local sanity check):** skip the formal 4-line frame and tracker ticket. Confirm the one question and bar in a single sentence, launch `spike-runner` in a scratch directory (or run a tiny local script inline if trivial), report the measured answer, and move on.
* **Framed spike (team, filed for later, third-party API, costly/risky, or performance/ML):** follow steps 1–6 below.

## Framed spike steps

1. **Frame it in four lines** (propose your recommendation and let the person adjust):
   ```text
   Decision: pass → <next step>; fail → <next step>
   Question: <falsifiable outcome with its bar, plus data size, load and environment where relevant>
   Finish line: <script printing pass/fail against the bar, or the person's verdict for UI mocks>
   Timebox: <attempts, minutes or spend limit if run now; 1–3 days if filed>
   ```
   For a new third-party API, pull risks from [references/integration.md](references/integration.md). For a throwaway UI clickable mock, skip a numeric bar and set `Finish line` to the person clicking through on desktop/mobile.
2. **Check the frame** and fix any failure: pass and fail lead to the same step; nothing can miss the bar (except UI mocks); scale/perf uses toy data or omits environment; multiple independent questions aren't split; question won't fit timebox; or it ships a real user feature instead of throwaway learning code.
3. **Run now or file for later:** in team mode or when deferred, file a `spike` ticket holding the four lines and blocking the story it unblocks, then stop.
4. **Run via `spike-runner` agents** so raw scripts and logs stay out of context:
   * Ask before granting external credentials, sandbox accounts, or live writes.
   * Launch one `spike-runner` per independent question in parallel; compare approaches inside one agent so measurements match.
5. **Record the finding and harvest reusable fixtures:**
   * Report outcome against the bar, measurement conditions vs. production, surprises, dead ends, decisions made, and open gaps. A spent timebox is `inconclusive`—propose extending, dropping, or deferring.
   * **Harvest API fixtures (Digital Twin):** for third-party API spikes, save sanitized real request/response payloads, error responses, and rate-limit/webhook shapes as reusable test fixtures (e.g. under `tests/fixtures/<service>/`) so subsequent agent loops can test against faithful local fakes offline. Keep all other spike code throwaway—never merge it.
6. **Feed back to the decision:** update the story, invoke `adr` if a hard-to-undo choice settled, or file follow-ups via `story`, and close any spike ticket.

To review an existing spike, check it against step 2 and list each gap with its fix without editing unless asked.
