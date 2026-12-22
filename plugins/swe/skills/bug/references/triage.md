# Triage a backlog of bugs

Read the open bugs by the person's label or query, else `bug`.

* **Per bug, check in order:**
  1. **Duplicate:** search existing bugs first so duplicates are closed early.
  2. **Reproducible:** run the reproduction only when validity or severity is in doubt and the decision depends on it.
  3. **Severity:** judge from user harm (`live harm`, `wrong result, no workaround`, `wrong result with a workaround`, `cosmetic`).
  4. **Decision:** pick a proposed decision from the report template's list.
* **Live harm** skips the queue: propose containment first.
* **Keep `Status: unconfirmed` bugs in a separate group** from confirmed ones.
* **Present one summary table**—`| Bug | Severity | Decision | Why |`—for the person to review and edit before updating any tickets. Explicitly flag any `won't fix` rows or `story` rows that need a product call.
* **Group escape analysis:** when several open bugs hit the same file or share a fault pattern, run one shared escape analysis using [escape.md](escape.md) for the group rather than repeating it per ticket.
