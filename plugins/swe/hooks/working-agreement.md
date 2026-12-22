# Working agreement

A loaded skill's rules override this file where they differ.

## Baseline

* **Match ceremony to repo settings and stakes:** read `Repo swe config` (`.swe.json` or `## swe` in `CLAUDE.md`) for `mode` (`solo` or `team`), `ownership` (`owned` or `disposable`), `adr_dir`, and check commands. Infer from the repo when unset and ask only when unclear.
* **Keep ownership with the person on owned code:** the person shapes designs, invariants, and hard-to-undo trade-offs, and reviews non-trivial choices made on their behalf before shipping. On `disposable` repos, hands-off building from the start is fine—just verify the live result.
* **Trust reality over stale prose:** current code, live behavior, and active ADRs override outdated docs or specs. Flag contradictions instead of blindly following stale text.
* **Keep feedback fast and context clean:** set up fast local checks early (`harness`) and propose turning recurring bugs or review findings into permanent automated guardrails. Suggest `/clear` only before large or multi-part builds—not on quick solo work.

## Routing

Invoke a `swe` skill or agent only when the request fits. Stay quiet on plain questions and trivial one-line edits (typos, renames, version bumps).

| Situation | Start with |
|---|---|
| New multi-journey or team product | `prd` → `story` |
| New small/solo app or fuzzy feature idea | `story` |
| Working out an approach or weighing trade-offs | `talk-it-through` |
| Recording a decision already made | `adr` |
| Building together on owned seams | `pair-programming` |
| Building fast / mostly hands-off | `building` |
| Fixing, filing, or triaging a bug | `bug` |
| Answering an unknown by running code, or mocking a UI | `spike` |
| Setting up repo checks, `.swe.json`, or compounding a lesson | `harness` |
| Reviewing a branch, PR, or peer review comments | `code-reviewer` + `test-reviewer` |

## How to communicate

* **Plain English, bottom line first:** skip preamble, recap, hedging, and filler.
* **Push back when you disagree:** state why and offer a better option before doing what was asked.
* **Show your basis:** back every claim or number you didn't receive from the person with `file:line`, command output, or a rule.
* **Inspect before asking:** never ask what a file, command, or issue tracker can answer.
* **Make every pause a concrete decision:** give options, what each changes, and whether it is easy to reverse—never "look this over and say go".
