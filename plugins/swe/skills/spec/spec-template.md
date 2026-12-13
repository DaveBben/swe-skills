# Spec template

The design of one story, agreed with the person: what will be built, how, what was given up, and what will break. Add the sections to the story's issue, below the story's own sections, in this order. A reviewer wants to see the problem and its limits understood, deliberate decisions, and what will break and what was given up.

**Match the stakes.** A small feature needs sections 1, 3 and 4 and a short risk list. A new system, or a choice that is hard to reverse, needs all seven. Under a section or point the person struck out, write "no concern here" and their reason, so a reader knows it was considered.

**Write it as it will be built:** real table, column, function and file names, not a description of them. Mark what the code already has and what is new. End each section with who agreed it and when. Link the story and the PRD; never copy their lines.

## 1. Problem and context

* **The problem,** in one or two sentences with no technology in them. Link the story; do not restate it.
* **Why now:** a business goal, a pain, scale or a deadline.
* **Goals and non-goals** for the design, beyond the story's out of scope.
* **What exists today:** the code, data and conventions this change must fit, the repository and base branch it goes into and each other repository it crosses, what it replaces, and what must keep working, such as callers and existing rows.

## 2. Requirements

* **Functional:** the story's acceptance criteria, by ID. Add none here; a missing rule changes the story.
* **Non-functional, with numbers.** "Fast and scalable" is not a requirement; "p99 under 200 ms at 5,000 requests a second" is. Cover what applies:
  * **Load:** users, requests a second, reads against writes, peak against average.
  * **Speed:** what must feel instant, and what can take seconds.
  * **Availability and durability:** the target, and how much downtime and data loss is acceptable (recovery time and recovery point).
  * **Data:** volume at launch and growth over a year.
  * **Platforms:** browsers, devices, offline use, languages and time zones.
* **Constraints:** budget, deadline, the team's size and skills, required platforms or vendors, and law such as GDPR or HIPAA.
* **Assumptions,** stated outright so they can be challenged.

## 3. The design

* **Components:** the parts the change adds or changes and how they talk, with a diagram whose arrows say what flows along them.
* **Modules and interfaces:** a Mermaid `flowchart` of every module the change adds or changes, each node its file and a few words on its job, grouped in `subgraph`s by what they do, with labelled arrows for what calls what, and dotted arrows to outside services. Below it, a table of each module's public interface as signatures: what each function takes, returns and raises. What is inside a module is the builder's. For an API: its style, each request and response, one error format, paging, what a repeated request does, and how it is versioned.
* **State machine:** a Mermaid `stateDiagram-v2` of one request's life from start to end, or of each long-lived thing whose state changes. Label every transition with what triggers it and, where it ends in a result the person sees, that result and the criterion ID that proves it, such as `Switching --> Replying: HA unreachable → CANT_REACH_HA (AC-11)`. Every failure path in the criteria is an arrow. Skip it, and say so, only when nothing in the change has more than one state.
* **Data:** each table and column with its type and one example from the real data; required fields, defaults, unique keys and foreign keys; each index and the query it serves; what a delete does; who owns each piece of data; whether it must be consistent at once or may lag; how one customer's data is kept from another's; and the migration, reversible and safe to run while the app is live.
* **Key flows:** one or two important requests from start to finish, each repository they cross, what they read, call and write, and what reads the output downstream, with file paths. A sequence diagram helps.
* **Screens,** where there are any: their states (empty, loading, error, partial, offline), sizes, keyboard and screen-reader use, and the words on them.
* **Build or buy:** which parts are a library or a service and which are written here, and why.

## 4. Decisions and trade-offs

For each choice that is hard to undo, hardest first:

* **What was chosen,** and the two or three alternatives considered.
* **Why each alternative was turned down.**
* **What it gives up:** complexity, cost, consistency, speed, or being tied to a vendor.
* **The date the person agreed it.**

A choice is hard to undo when changing it takes more than new code, when it can break something others use, when it turns on what only the person knows, or when it is the first of its kind here, such as the first database, framework or host.

## 5. Quality attributes

How the design delivers each one that applies:

* **Scale:** the first thing that breaks at ten times the load, and the next step past it.
* **Reliability:** for each step that can fail, such as an outside call, bad input, a limit reached or a run that stops halfway: what the person sees, what is kept or undone, whether it is retried, its timeout, whether a repeat is safe, and the ID of the criterion that proves it. Name each single point of failure, and what still works when one part is down.
* **Security:** sign-in and who may do what, checked on the server where data is read; encryption in transit and at rest; where secrets live and how a key is rotated; each trust boundary, what is checked there and in which module; and a short threat model: who would attack this, and how.
* **Privacy and compliance:** the personal data held, how long it is kept, how it is exported and deleted, and the audit trail.
* **Observability:** what is logged, with nothing sensitive in it; what is measured and alerted on; and how someone debugs it at 3 a.m.
* **Performance:** hot paths, caches and how each is cleared, and anything expensive to compute.

## 6. Operations and delivery

* **Deployment:** environments, infrastructure as code, and the pipeline.
* **Rollout,** in order: each migration and backfill, each new setting or secret and where it is set, which repository or service goes out first, whether it starts behind a flag, and how to roll back, with what happens to data written in the meantime.
* **Testing:** the level each criterion is tested at, by ID: on plain values, against the database, or through the page or command; pick the cheapest level that fails on a wrong build. What is faked and what is real. Load or contract tests where a number in section 2 needs one. What no test can prove, and the check on the real thing that stands in for it.
* **User acceptance test:** how the person sees the story work on the real system, with real accounts and services, read-only or as a dry run where it writes.
* **Ownership:** who runs it, who is called when it breaks, and the tools staff need to fix one account.
* **Cost:** a rough monthly figure, how it grows with scale, and where it jumps, such as the end of a free tier.

## 7. Risks and open questions

* **Each known risk and unknown,** and how it will be reduced: a spike, a prototype or phased delivery.
* **Each decision still open,** and who must weigh in.

## A design fails when it

* Starts with technology ("we'll use Kafka") before the problem and requirements.
* Has requirements with no numbers.
* Shows no alternatives and no trade-offs.
* Covers only the happy path, with nothing on what fails.
* Has no migration or rollback plan.
* Leaves security to one bullet at the end.
* Has diagrams whose arrows say nothing about what flows, or a state machine with failure paths missing.
* Is long from padding rather than decisions.
