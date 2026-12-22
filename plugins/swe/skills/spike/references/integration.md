# Framing a third-party API spike

Vendor docs describe intent, not how a real sandbox or customer account behaves. Ask `spike-runner` to tag every fact with its source (`read docs`, `seen in sandbox`, or `seen in production`), and translate every vendor quirk into a product question (for example, "webhooks can be dropped" → "how stale can our local copy be before it's a defect?").

## Risk areas to pick from

Include only the areas that could change your design or product rules:

1. **Access:** sandbox vs. production credentials, what sandbox omits, approval/consent lead times, and pricing cliffs.
2. **Auth:** OAuth grant or API key, required scopes, who grants consent, token lifetime, and refresh behavior.
3. **Limits:** rate limits and quotas per user/app/tenant, throttle headers (`Retry-After`), and error payload formats.
4. **Change delivery:** webhook, poll, or both; full payload vs. ID-only; real delay; dropped or duplicate events; subscription expiry; gap recovery.
5. **Sync:** full vs. incremental, cursor invalidation, deletes, paging, ordering, conflicts, and duplicates.
6. **Data shape:** ID formats on both sides, time zones, nullable/missing fields, and API versioning.
7. **Failure:** outages, timeouts, SLA, and degraded user experience.

## Finish line

Use a throwaway end-to-end sandbox run exercising the highest-risk items picked above (e.g., auth + refresh, one write, one triggered error/rate limit, and one webhook or poll update), capturing sanitized payload samples so the real build can test against a recorded local fake offline.
