# A new third-party API

Docs say what the vendor intends, not what a customer's setup does. Have the spike-runner tag every fact with its evidence (`read docs`, `seen in sandbox` or `seen in production`), and turn each stated vendor behaviour into a question only the business can answer—such as "push notifications can be dropped" into "how stale may our copy be before it is a defect?".

## Questions to cover

Pick the areas that could change the design or product rules:

1. **Access:** sandbox and production credentials, what the sandbox lacks, who approves production access, who signs the vendor agreement, cost, and how long consent takes on each customer's side.
2. **Auth:** the OAuth 2.0 grant (on a user's behalf, or client credentials) or API key, scopes, who consents on the customer's side, token lifetime and refresh.
3. **Limits:** rate limits and quotas per user, app and customer; the throttle response.
4. **Change delivery:** webhook, poll or both; whether a message carries data; documented delay; lost messages; subscription expiry and renewal; recovering a gap.
5. **Sync:** full or incremental, what invalidates a sync token or cursor, how deletes arrive, paging, ordering, conflicts and duplicates.
6. **Data shape:** IDs on both sides, time zones, missing fields.
7. **Failure:** outages, SLA, what our users see, the support channel.

## The thin path

The finish line is a throwaway end-to-end run through the real sandbox covering the areas above that apply—for example, authenticating and refreshing a token, writing one record, and receiving one vendor-side change by webhook or poll to measure delay. List what it left out, and record every risk that could change the build (with its evidence, owner and result) in the spike's finding on the ticket or in the message. If you want kept, production-bound code instead, build it as a walking-skeleton story rather than a spike.
