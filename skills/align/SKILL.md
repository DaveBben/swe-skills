---
name: align
description: >-
  Use before designing or coding when an idea, feature request, or new app is fuzzy
  or needs concrete behavioral scenarios and edge-case grilling ("help me scope X",
  "let's align on what to build", "what edge cases am I missing", "write scenarios
  for X"). Produces one thin vertical slice with executable Given/When/Then scenarios
  and explicit failure cases. Not for implementation design, setting up tests/linters
  (use harness), or trivial one-line edits.
---

# Align

Turn a rough idea into a concrete, testable contract for **one thin vertical slice**—catching ambiguity and failure cases before any code is written. Keep implementation details out until alignment is confirmed.

## Choose the lane

* **Fast path:** when the change is already clear and 2–3 concrete scenarios cover it cleanly, skip the full interview. Propose the one-line goal, `AC-n` scenarios (plus any obvious missing edge and out-of-scope line), confirm, and move on.
* **Full align path:** when the idea is fuzzy, multi-slice, or touches risky rules (auth, money, concurrency, external APIs), follow steps 1–6 below.

## 1. Inspect reality first

Read existing code and `README.md` before asking questions. On an existing product, check how the journey behaves today, who depends on it, and what real data looks like. If an unknown blocks alignment (API behavior, feasibility, or a non-obvious UI flow), run a quick throwaway **spike** in a scratch directory—answer the question with a small runnable test or clickable mock, keep the learning, and discard the spike code.

## 2. Slice vertically

Use [references/edge-cases.md](references/edge-cases.md) to keep slices thin:

* **Vertical, not horizontal:** every slice cuts across all layers to deliver one visible user outcome (never "build backend" or "build UI").
* **Walking skeleton first:** on a new project, Slice #1 is the thinnest end-to-end pass of the main journey; order later slices by riskiest assumption first, then user value.
* **Detail just in time:** write full scenarios only for the next slice and leave later slices as one-line draft titles until the first slice runs live.
* **Split smells:** if a slice grows past ~5–6 scenarios or cannot be summarized as "done" in one sentence, split it.

## 3. Grill for rules and edge cases

Follow the interview habits and edge-case probes in [references/edge-cases.md](references/edge-cases.md):

* Ask **who, what, and why** open first (one question at a time, no anchoring), grounded in the last real case or current workaround; check for rule variations (same action, different outcome) and secondary side effects (notifications, logs, events, other affected roles).
* Probe **only edges that can actually happen** here—empty/uninitialized states, resource limits, bad/corrupt input, retries/out-of-order events, concurrency, auth/OS permissions, offline/flaky links or sensors, halfway failures and post-failure state, crashes/backgrounding/power loss, clocks/watchdogs/expiry, upgrades/version skew, undo or edited/deleted parents, and unattended fail-safe recovery.
* Batch 2–3 related edge questions with a **recommended default** worded so "yes" accepts it, stating what the alternative changes.
* Ask *"what could go badly a month after launch?"* before finalizing.

## 4. Draft the alignment contract

Write the slice inline in chat (or as an ephemeral scratch note / PR description—let passing tests become the permanent spec instead of maintaining a drifting `SPEC.md`) using the template in [references/edge-cases.md](references/edge-cases.md):

* **Goal:** one sentence stating who gets what outcome.
* **Constraints (optional):** 1–4 merge-checkable limits (e.g., mobile layout, hard latency, RAM/flash cap, offline-first, no user accounts) that feed directly into `harness`.
* **Scenarios / "done" criteria (`AC-1`, `AC-2`, …):** stable IDs with something verifiable—concrete `Given / When / Then` scenarios, a markdown table for multi-case rules, a measurable metric, or golden example outputs—covering happy path, boundaries, and failure outcomes including preserved post-failure state.
* **Out of scope** and **Open questions (if any):** drop N/A items; never start building while an open question could still change a scenario.

## 5. Run the two-products self-check

Before showing the final draft, test every scenario: **could two developers obey this text and build visibly different behavior?** Fix unquantified or time words (`fast`, `recent`, `overnight`), single examples that hide ties/ordering/caps, overloaded domain terms, leaked implementation details, and contradicting lines. Bring any remaining product ambiguities back as 1–3 batched choices.

## 6. Read back and confirm

Show the scenarios, constraints, and out-of-scope list and ask what is wrong or missing. Stop once read-back surfaces nothing new—or when the user asks to finalize now (listing any leftover gaps under `Open questions` with who can answer them)—then move on to designing the approach, setting up `harness` if needed, or implementing the slice.
