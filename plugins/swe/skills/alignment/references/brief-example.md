# Example brief

This shows the shape and the depth of a brief. The project and its answers are made up: copy the shape, not the content.

---

# Brief: a phone page for last night's overperforming videos

## Why

"Most mornings I run `select * from overperforming` in psql to see what took off overnight, looking for video ideas. It's clunky on a phone."

## Rules

1. The page shows the list from the most recent nightly run, highest score first, headed by that run's date.
   Example: at 07:30 on 4 Dec, the 03:00 run of 4 Dec listed 14 videos. The page shows those 14 under "Night of 4 Dec".
2. Two videos with the same score: the newer upload comes first.
   Example: "Cabin for $400" (score 3.4, uploaded 2 Dec) sits above "Tiny desk tour" (score 3.4, uploaded 28 Nov).
3. When the last run failed to refresh the list, a red line at the top says so and gives the list's date. The old list stays below it.
   Example: the 4 Dec refresh failed. The page reads "Not refreshed: this list is from 3 Dec", then the 3 Dec list.
4. A run that finished but found nothing is not a failure.
   Example: the 4 Dec run succeeded with no video over score 2. The page reads "Nothing took off on 4 Dec" and shows no list.
5. While the list is being refreshed, the page says "Refreshing, back in a minute" and reloads itself every 30 seconds.

## Design

A design test held: the page reads a list the nightly job locks while it refreshes, and a reader holding that lock for more than 60 seconds makes the refresh fail.

* **Targets:** the page never waits on the list's lock for more than 2 seconds. It loads in under 2 seconds on a phone over 4G.
* **Parts:** a small read-only web process beside the nightly job, with its own service unit and its own database role that can only read the list and the run log.
* **Interfaces:** it reads `overperforming`, the list, and the newest row of `runs`, the run log. It writes nothing.
* **Data it needs:** nothing stores "the refresh failed" as a flag. The run log has it only as error text, "overperforming list not refreshed". The page matches that text, and a test pins the wording.
* **Options turned down:**
  * A static page the nightly job writes after each refresh. It removes the server and the lock risk, but it cannot show rule 5's "Refreshing" state. The person chose rule 5.
  * Reusing the shared reader role. One step fewer, but that role can read every table.

## Decided by the person

* The page is reached over the person's existing Tailscale network only, with no login.
* It lives in the tracker's repository as a second entry point.
* It shows every row of the night, with no cap.

## Assumed by me, riskiest first

* A refresh takes under a minute, so "back in a minute" is true. To check before building: the refresh times in the job's logs.
* A missing channel name shows the channel's ID instead.
* Scores show one decimal place, and counts show thousands separators.

## Out of scope

* Searching all uploads.
* Hot topics and their angles: a later page.

## How it is proven

Tests, written from this brief by an agent that is not the builder. The builder can run them but not change them.

* **Integration, against a real Postgres:** rules 1 to 4, each with its example's rows. Another session holds the list's lock: the page answers "Refreshing, back in a minute" within 3 seconds, and the lock holder never waits on the page.
* **Property:** for any night's rows, the page shows every row exactly once, highest score first, ties newer first.
* **End to end:** one path. The page opens in a browser and the first title links to its video on YouTube.
* **Mutation testing** on the lines that order the list and that spot the failure text.
* **No unit tests:** every rule is a read from the database, so a unit test would only test a fake.

Acceptance:

* **By an agent that has seen only this brief:** it seeds a test database with each rule's example, opens the page in a phone-sized browser, and checks each one, and what must not happen: no "Nothing took off" on a night the refresh failed, and no wait on the lock. It keeps a screenshot of each.
* **By the person:** on their phone, away from home Wi-Fi, on the next three mornings. Only they can judge whether it beats psql.
* **Sign after release:** for a week, the person opens the page instead of psql.
