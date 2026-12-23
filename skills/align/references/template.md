# Story template & two-products check

Keep stories short, concrete, and free of implementation details (no tables, libraries, hosts, or file paths). Once implemented, passing tests are the permanent spec.

## Writing rules

* **Specific role:** name who acts (e.g., *channel owner*, *guest*, *API client*) instead of generic *"user"*.
* **User's intent, not legacy code:** write criteria from the user's desired rules, not what the codebase happens to do today.
* **Immutable IDs:** never renumber `AC-1`, `AC-2`, …—a removed rule retires its ID, and a new rule gets the next number.
* **Concrete preconditions, outcomes, and examples:** `Given` includes real values and how that state was reached when it matters; `When` is one observable action; `Then` states every visible outcome, side effect, and preserved state on failure. Follow with a concrete `Example` (or a markdown table). For state sequences (resets, retries, schedules) or matching rules, show a short trace (`pass → fail → pass`) or a match + non-match pair so the boundary cannot be misread.
* **Rules with no single right answer** (rankings, search, LLM grading, generated text): state the **measure**, **both error bounds** (false positives and false negatives), **labelled sample** covering each category and adversarial input, **who labelled it**, whether it must hold on freshly generated upstream inputs, and the **fallback** for blank or refused output.
* **UAT:** list concrete steps on the live product as the user meets it (phone, browser, CLI, API) and what they expect to see.

## Template

```markdown
# <Slice title: what the person can do>

Agreed: <who agreed and when; omit on solo/self-requested work>
As a <specific role>, I want <capability>, so that <outcome they value>.
*(On a solo fast-path slice, a one-line `Goal:` is enough.)*

Context: <2–3 plain-language sentences for an outside reader; omit if obvious>
Constraints: <Optional 1–4 merge-checkable limits, e.g. phone viewport, <50 ms p95, offline-first, no login>

## Acceptance scenarios

### AC-1: Allow request at the rate-limit boundary
Given an API key that made 99 requests in the last minute through the public API
When it makes one more request
Then the request succeeds (200) and the response reports 0 remaining
Example: key `k_live_1` sends request #100 at 10:00:40 → `200 OK`, `X-RateLimit-Remaining: 0`.

### AC-2: Reject request over the limit without resetting the window
Given the same key at 100 requests in the last minute
When it makes another request
Then the request fails (429) with `retry-after` seconds, no downstream write runs, and the existing window stays unchanged

## UAT
1. <Concrete step on the live product as the user meets it>
   Expected: <What the user sees>

## Notes
- Out of scope: <what a reader would expect that this slice excludes, and which later slice covers it>
- Depends on: <prerequisite slices or sign-offs; omit when none>
- Open questions: <unknown, who can answer it, and which AC-n it changes — omit when empty>
```

Never move to design, pairing, or coding while an open question could still change a scenario—resolve it or cut that behavior to a later slice.

## Two-products ambiguity check

Before read-back, try to invent two visibly different builds (**Reading A** vs. **Reading B**) for each scenario:

| Trap | Example Reading A vs. Reading B |
|---|---|
| **Vague limits or waits** | *"Shows an error"* — after 15 s, or after 6 minutes of silent retries? |
| **Equivalence & empty state** | *"Rejects duplicates"* — do extra spaces or `C` vs. `C++` collide? What shows with 0 items? |
| **Ordering & ties** | *"Most overdue first, grouped by category"* — on a tie, oldest first, A–Z, or random? |
| **Resets & transitions** | *"Failure restarts the sequence (1, 3, 7…)"* — does the next pass give 1 again, or 3? |
| **Time anchors** | *"Due in 3 days"* — counted from the old due date, submit time, or when a retry finishes? |
| **Post-failure recovery** | *"Saved and can retry"* — locked or editable? Blocks the next item or lets you skip? |
| **Preserved state scope** | *"Refresh keeps draft"* — survives Back or tab close? Does submitting item 1 wipe item 2's draft? |
| **Mixed or alternative answers** | *"Judged against the key idea"* — does the right idea plus a false claim pass? Does a different but correct answer? |
| **Needed but left out** | *"Deleting is out of scope"* — is a typo stuck forever, or rejected before it is saved? |
| **Partial or judgment output** | *"Failure includes a reason"* — what if the API/model returns blank or refuses? Are both false positives and false negatives bounded? |

Also cut overloaded domain terms, leaked implementation details (tables, libraries, paths), contradictions, and rules guessed without user confirmation.
