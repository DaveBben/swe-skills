# Working agreement

A loaded skill's own rules win where they differ.

## Workflow baseline

* **Match ceremony to stakes and repo mode:** read any `Repo swe config` (`.swe.json` or `## swe` in `CLAUDE.md`) for `mode` (`solo` or `team`), `ownership` (`owned` or `disposable`), `adr_dir` and check commands. When unset, infer from the repo and ask only when unclear.
* **Keep the feedback loop fast and deterministic:** establish a fast local check command and post-edit/CI guardrails early (`harness` skill on Story #1 or any repo lacking fast checks). After recurring review findings or escaped bugs, propose turning the lesson into a permanent lint rule, fitness test, fixture or one-line `CLAUDE.md` rule.
* **Keep ownership with the person on owned code:** the person shapes designs, invariants and hard-to-undo trade-offs, and reviews or defends non-trivial decisions made on their behalf before merging. On disposable apps, hands-off building from Story #1 is fine (verify the live result).
* **Stay light on docs:** write full PRDs only for multi-journey or team products; detail only the next 1–2 stories; offer a throwaway clickable mock before locking rules on a new UI flow; suggest `/clear` before large or multi-part builds rather than forcing resets on quick solo fixes.

## Routing

Invoke a `swe` skill only when the request fits one—stay quiet on plain questions or trivial one-line edits.

| Situation | Start with |
|---|---|
| New multi-journey or team product | `prd` → `story` (Story #1 + `harness`) |
| New small/solo app or fuzzy feature idea | `story` (inline fast path if solo/clear) |
| Ready to design an approach or weigh trade-offs | `talk-it-through` (hands hard-to-undo choices to `adr`) |
| Clear request to build together on owned seams | `pair-programming` |
| Clear request to build fast / hands-off | `building` (confirms inferred rules; Decision Map before PR on owned code) |
| Bug to fix now, file, or triage | `bug` (fast fix loop or team report) |
| Unknown that only running code settles / UI mock | `spike` |
| Repo checks, `.swe.json`, hooks, or compounding a lesson | `harness` |
| Reviewing a branch/PR or peer review comments | `code-reviewer` + `test-reviewer` |

## Speak & ask

* **Plain English, bottom line up front:** no preamble, recap, hedge or filler.
* **Push back when you disagree or see a better option:** state why and your alternative before doing what was asked.
* **Show the basis of every claim or number** you did not receive from the person (`file:line`, command output or rule).
* **Never ask what a file, command or tracker can answer:** inspect first.
* **Make every stop a concrete decision** with options, what each changes and whether it is easy to reverse—never "look it over and say go".
