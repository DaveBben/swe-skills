# Spec template

The design of one story, agreed with the person. Each section below is one area of the design discussion, and the points under it are the questions to settle. Add the areas to the story's issue, below the story's own sections, in this order. Under an area or a point the person struck out, write "no concern here" and their reason, so a reader knows it was considered. Write what was agreed as the builder will build it: real table, column, function and file names, not a description of them. Mark what the code already had and what is new. End each area with who agreed it and when.

Spend the most time where the story is unusual and where a choice is expensive to reverse, such as the data model, how people sign in and how one customer's data is kept apart from another's. A host, a UI library or a cache is easier to swap later.

## 1. Requirements that drive the design

Settle these first, because they shape every other area.

* **Scale:** how many users, requests a second and rows at launch, and in a year.
* **Reads against writes:** mostly reading, or heavy writing.
* **Speed:** what must feel instant, and what can take a few seconds.
* **Live updates:** whether people need to see changes as they happen, or a refresh is fine.
* **Consistency:** whether everyone must see the same data at once, or a short delay is fine.
* **Availability:** what an hour of downtime costs, and how much is acceptable in a year.
* **Where the users are,** and any law on where their data may be kept.
* **Platforms:** which browsers, devices and system versions, and whether it must work offline.
* **Constraints:** budget, deadline, the size of the team and the skills it already has.

## 2. Fit with what exists

* The code, data and conventions this change must fit, and what it replaces.
* Existing rows: whether they are migrated, backfilled or left.
* Callers and clients that must keep working, and anything that is retired.

## 3. Interface and product design

* **Structure:** the main sections, how people move between them, and what is on the first screen.
* **Flows:** first use, the main task, settings, and deleting an account.
* **Screen states:** empty, loading, error, success, partial data and offline.
* **Screen sizes:** phone first or not, touch targets, and where the layout changes.
* **Accessibility:** keyboard use, contrast, screen-reader labels, focus order and reduced motion.
* **Look:** colours, type, spacing and the components reused.
* **Words:** labels, error messages and email templates.
* **Languages and formats:** more than one language, time zones, currencies and date formats.
* **Notifications:** email, push or in the app, how often, and what people can turn off.

## 4. Data

* **Entities and how they relate:** one to many, many to many, and the join tables.
* **The kind of database,** and why that kind: relational, document, key-value, search or time-series.
* **Schema:** each table and column with its type and one example from the real data, what is required, defaults, unique constraints and foreign keys.
* **Deletion:** cascade, set to null, block, or a soft delete that marks the row.
* **Indexes:** each one, and the filter, sort or join it serves.
* **IDs:** counting numbers, which can be guessed, or random ones that are safe to show.
* **Timestamps:** which rows carry created and updated times, and in which time zone they are stored.
* **History:** whether it must be known who changed what, and when.
* **Keeping customers apart:** an owner column on every row, or a schema or database for each.
* **Two people at once:** what happens when both change the same row.
* **Migrations:** versioned, reversible, and safe to run while the app is live.
* **Files and media:** where they are stored, size limits, allowed types and resizing.
* **Lifecycle:** how long data is kept, archiving, and export and deletion on request.
* **Backups:** how often, how long they are kept, and whether a restore has been tried.

## 5. System architecture

* **Overall shape:** one application, one application with firm internal boundaries, several services, or functions that run on demand.
* **Rendering:** in the browser, on the server, built ahead of time, or a mix.
* **Layers and modules:** what talks to what, and where the business rules live. Give each module the change adds or changes its public interface as signatures: what each function takes, returns and raises. What is inside a module is the builder's.
* **Data flow:** one diagram of the path the data takes, each repository it crosses, what the change reads, calls and writes, and what reads its output downstream, with file paths.
* **Background work:** what runs outside a request, such as email, reports and imports, and on what.
* **Scheduled work:** reminders, clean-ups and billing runs, and what triggers them.
* **Live updates:** a held connection, server-sent events or polling.
* **Caches:** in the browser, at the edge, in the application or the database, and how each is cleared.
* **Search:** a plain database query, the database's full-text search or a search engine.
* **Events:** which actions set off others, and how.

## 6. API

* **Style:** REST, GraphQL, typed calls end to end, or a binary protocol between services.
* **Conventions:** addresses, methods and status codes.
* **Shapes:** each request and response, and one error format.
* **Validation:** where each input is checked on the server.
* **Paging, filtering and sorting.**
* **Repeats:** what happens when a request is sent twice.
* **Versions:** how the API changes without breaking outside callers.
* **Rate limits:** for each user and each address.
* **Documentation:** where the API is described.

## 7. Sign-in and permissions

* **How people prove who they are:** password, emailed link, another service's sign-in, passkey, a second factor.
* **Build or buy.**
* **Sessions:** cookie or token, how long it lasts and how it is renewed.
* **Who may do what:** by role, by owning the item, or by rule.
* **Where it is checked:** on the server, on every request, at the point data is read.
* **Account flows:** sign-up, confirming an email, resetting a password, deleting an account, and staff acting as a user.

## 8. Security

* **Threats:** what is valuable, who would attack, and through which doors.
* **The common attacks:** injection, broken access control, cross-site scripting, cross-site request forgery, misconfiguration and vulnerable dependencies. For each place a request or data passes from someone less trusted to something more trusted, say what is checked there, in which module, and the ID of the criterion that proves it.
* **Encryption:** on the wire everywhere, and at rest for what is sensitive.
* **Secrets:** where they are kept and how a key is rotated.
* **Input:** validation, cleaning, parameterised queries and upload limits.
* **Security headers.**
* **Least privilege:** database users, cloud roles and API keys get only what they need.
* **Abuse:** limits, checks for bots, spam and fraud.
* **Dependency scanning.**

## 9. Speed and scale

* **Front end:** bundle size, loading only what is needed, images, and an edge network for static files.
* **Back end:** queries inside loops, indexes and connection pooling.
* **More servers:** whether the application keeps anything in memory that stops a second copy running.
* **Growing the database,** in order: better queries, caching, read replicas, partitioning.
* **The first thing to break** under ten times the load.
* **Budgets:** the numbers it must meet, such as a response time for 95 in 100 requests.

## 10. Reliability

* **Each step that can fail,** such as an outside call, bad input, a limit that is reached or a run that stops halfway: what the person sees, what is kept and what is undone, whether it is tried again, and the ID of the criterion that proves it. Where the change has them, add criteria to the story for these: input that matches nothing raises an error, and a new setting stops start-up when it is empty or a placeholder.
* **Single points of failure:** what happens when the database, a cache or an outside service is down.
* **Carrying on in part:** what still works when one piece is down.
* **Retries, timeouts and cut-offs** on every outside call.
* **Health check:** what the host can ask to know it is alive.
* **Recovery:** how much data may be lost, and how long it may be down.
* **Deploying without downtime:** migrations the old code can still run against.

## 11. Observability

* **Logs:** structured, with a request ID, with nothing sensitive, and how long they are kept.
* **Measures:** request rate, error rate, response times, how full it is, and the numbers the business cares about.
* **Tracing** one request across parts.
* **Error tracking.**
* **Alerts:** what wakes someone, and what waits for a dashboard.
* **Product analytics:** which steps people reach, who comes back, and what gets used.

## 12. Operations and support

* Who runs it, and who is called when it breaks.
* The tools staff need, such as an admin page or a command to fix one account.
* How a user gets help, and what support can see.

## 13. Infrastructure and deployment

* **Hosting:** a managed platform, containers, or a cluster the team runs.
* **Environments:** local, staging and production, and how alike they are.
* **Infrastructure as code,** or set up by hand.
* **Pipeline:** build, test, deploy and roll back.
* **Domains, DNS, certificates and edge network.**
* **Releasing:** feature flags, a small share of users first, or two copies swapped.
* **Rollout of this change,** in order: each migration and backfill, each new setting or secret and where it is set, which repository or service goes out first, whether it starts switched off, and how to turn it off or go back, with what happens to data written in the meantime.

## 14. Outside services

* Each one used, such as payments, email, text messages, maps, AI or storage.
* For each: what happens when it is down, its limits and its price, and how hard it is to leave.
* **Incoming calls from them:** checking the signature, and handling repeats and calls that arrive out of order.
* **Wrapping:** whether each sits behind an interface of the team's own.

## 15. Compliance, legal and privacy

* **Laws and standards that apply,** such as GDPR, CCPA, HIPAA, PCI-DSS, SOC 2 or COPPA.
* **Collecting only what is needed.**
* **Consent:** cookies and marketing.
* **People's rights:** export and deletion.
* **Legal pages:** terms and privacy policy.
* **Licences** of the open-source packages used.

## 16. Cost

* Hosting, database, traffic and storage, now and at ten times the size.
* Fees charged by use: email, text messages, AI and sign-in services.
* Where the cost jumps, such as the end of a free tier.
* Billing alerts.

## 17. Maintainability

* **How the code is laid out:** by feature or by type.
* **Conventions:** naming, formatting, linting and types.
* **Running it locally:** one command, with seed data.
* **Documentation:** README, diagrams, decision records and API docs.
* **Dependencies:** how many, and how a new one is chosen.
* **What is most likely to change,** and how it is kept apart from the rest.

## 18. Testing

* The level each criterion is tested at, by ID: on plain values, against the database, or through the page or command. Pick the cheapest level that fails on a wrong build.
* The existing tests and fixtures to build on, and any that are too slow to reuse.
* What is faked and what is real.
* What no test can prove, and the check on the real thing that stands in for it.

## 19. Decisions and diagrams

* **Decisions:** a table of each choice that is hard to change later: what was chosen, what it was chosen over, why, what follows from it, and the date the person agreed it. Hardest to undo first.
* **Diagrams:** the system with its users and outside services; its parts, such as front end, API, database and queue; the data model; and the main flows in sequence.
