# Story template

## Writing rules

* **Leave out implementation:** no tables, libraries, hosts, or file paths.
* **Name a specific role** (*channel owner*, *guest*, *API client*), not *"user"*.
* **Write what the user intends,** not what the code happens to do today.
* **Never renumber `AC-n`:** a removed rule retires its ID, and a new rule gets the next number.
* **Given / When / Then:** `Given` has real values, and how that state was reached when it matters. `When` is one observable action. `Then` states every visible outcome, every side effect, and what stays unchanged on failure.
* **Give every rule an example with real values,** or a table. For resets, retries, and schedules, show a short trace (`pass → fail → pass`). For matching, show a match and a near miss.
* **For rules with no single right answer** (rankings, search, LLM grading, generated text), state the measure, the limit on wrong passes and on wrong fails, the labeled sample and who labeled it, whether it must hold on freshly generated inputs, and the fallback for blank or refused output. The sample covers each category and adversarial input.

## Template

```markdown
# <Slice title: what the person can do>

Agreed: <who agreed and when; omit on solo or self-requested work>
As a <specific role>, I want <capability>, so that <outcome they value>.
*(On the fast path, a one-line `Goal:` is enough.)*

Context: <2–3 plain sentences for an outside reader; omit if obvious>
Constraints: <1–4 limits that can be checked before merge, e.g. phone viewport, <50 ms p95, no login; omit when none>

## Acceptance scenarios

### AC-1: Allow a request at the rate limit
Given an API key that has made 99 requests in the current one-minute window (10:00:00–10:01:00)
When it makes one more request
Then the request succeeds (200) and the response reports 0 remaining
Example: key `k_live_1` sends request #100 at 10:00:40 → `200 OK`, `X-RateLimit-Remaining: 0`.

### AC-2: Reject a request over the limit without resetting the window
Given the same key at 100 requests in that window
When it makes another request
Then the request fails (429) with `retry-after` seconds, no downstream write runs, and the window stays unchanged
Example: the same key sends request #101 at 10:00:45 → `429`, `Retry-After: 15`.

## UAT
1. <Step on the live product as the user meets it: phone, browser, CLI, or API>
   Expected: <what they see>

## Notes
- Out of scope: <what a reader would expect that this slice excludes, and which later slice covers it>
- Depends on: <prerequisite slices or sign-offs; omit when none>
- Open questions: <the unknown, who can answer it, and which AC-n it changes; omit when none>
```
