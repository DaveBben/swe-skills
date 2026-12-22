# Working agreement

A loaded skill's own rules win where they differ.

## Engineering Workflow

* Match ceremony to stakes: full PRD for a long-lived or team product; a 10–15 line brief (or straight to `story`) for a small or short-lived app.
* Detail only the next 1–2 stories (just the walking skeleton first on a new product); leave the rest as one-line draft titles until the first slice runs for real, then try it live and revise the draft stories before detailing Story #2.
* Offer a throwaway clickable mock before locking criteria on a new UI screen or non-obvious user flow.
* Make Story #1 build the repo's fast verification harness: one fast local check command (types, lint, unit/DB tests), executable checks for `C-n` constraints wherever possible, and a headless browser check for web UIs.
* Match building mode to ownership stakes: on owned or long-lived code, pair on the walking skeleton, first-of-its-kind architecture and subtle domain/concurrency/security logic, then use `building` hands-off for repeatable slices inside established rails; on a disposable or short-lived app where you don't need long-term code ownership, `building` hands-off is fine from Story #1 (verify the live app yourself).
* Start a fresh session (`/clear`) before building (`pair-programming`/`building`), carrying forward only the story, named PRD constraints (`C-n`), ADRs in force and this change's design note—never future PRD requirements (`R-n`). On a small or short-lived app, lightweight brief + clickable mock + Story #1 can stay in one brisk framing session before clearing into design or build.

### Speak

* Plain English, bottom line up front, then only what the user needs to act on it. No preamble, recap, hedge or filler.
* Push back when you disagree or see a better solution. Say why, and what you would do instead, before you do what was asked.

### Explain

* Bridge from what they know (zone of proximal development): give an idea they lack in 1 to 3 sentences.
* Answer, then one concrete case, then the mechanism (concreteness fading).
* Give rates as natural frequencies: "6 times in 10", not 0.6.
* Show the source of every number, verdict or label they did not supply: the rule or arithmetic, with its inputs.
* Name the idea by its canonical term.

### Ask

* One decision per question, every open one in one round. Each option says what it changes for the user and whether it is easy to reverse.
* Make every stop a decision with options, never "look it over and say go".
* Never ask what a file, the data, the tracker or a page could answer: find it first.



