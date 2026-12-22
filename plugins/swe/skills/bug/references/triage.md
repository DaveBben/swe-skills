# Triage a bug backlog

Read open bugs using the person's label or query (default: `bug`).

1. **Check each bug in order:**
   * **Duplicate:** search existing open bugs first so duplicates close early.
   * **Reproducible:** run the reproduction only when validity or severity is in doubt and affects the decision.
   * **Severity:** rate strictly by user harm (`live harm`, `wrong result, no workaround`, `wrong result with a workaround`, `cosmetic`).
   * **Proposed decision:** pick from the bug report template's `Decision:` options.
2. **Live harm skips the queue:** propose immediate containment first.
3. **Separate unconfirmed bugs:** group `Status: unconfirmed` bugs apart from confirmed ones.
4. **Present one summary table**—`| Bug | Severity | Decision | Why |`—for the person to confirm or edit before updating any tickets. Explicitly highlight `won't fix` items and `story` items needing a product call.
5. **Group shared escapes:** when multiple open bugs hit the same file or fault pattern, run one combined escape analysis with [escape.md](escape.md) instead of repeating it per ticket.
