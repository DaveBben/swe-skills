# A new third-party API

Docs say what the vendor intends, not what a real sandbox or customer setup does. Have `spike-runner` tag every fact with its evidence (`read docs`, `seen in sandbox`, or `seen in production`), and turn each stated vendor behaviour into a product question—such as "push notifications can be dropped" into "how stale may our copy be before it is a defect?".

## Questions to cover

Pick only the areas that could change the design or product rules:

1. **Access:** sandbox vs. production credentials, what sandbox lacks, approval/consent lead time, and pricing cliffs.
2. **Auth:** OAuth grant or API key, scopes, who consents, token lifetime and refresh behaviour.
3. **Limits:** rate limits and quotas per user/app/tenant, throttle headers (`Retry-After`), and error payload shape.
4. **Change delivery:** webhook, poll, or both; payload vs. ID-only; documented delay; dropped/duplicate delivery; subscription expiry; gap recovery.
5. **Sync:** full vs. incremental, cursor invalidation, deletes, paging, ordering, conflicts, and duplicates.
6. **Data shape:** IDs on both sides, time zones, nullable/missing fields, and versioning.
7. **Failure:** outages, timeouts, SLA, and what users see degraded.

## Thin path & Digital Twin fixtures

The finish line is a throwaway end-to-end run through the real sandbox touching the risks above (for example: auth + token refresh, write one record, trigger one error/rate-limit response, and receive one webhook or poll update).

* **Harvest reusable contract fixtures:** save sanitized real request/response JSON samples, webhook envelopes, and error payloads (stripped of secrets and PII) so the repo's tests and `harness` can build a deterministic local **Digital Twin** fake that refuses what the real API refuses.
* **Keep the probe script throwaway:** production client code belongs in a real story, not merged from the scratch directory.
