# Guide for agents

`swe-skills` is one Claude Code plugin, `swe`. For a whole product, a session first runs the prd skill and writes a PRD whose requirements the stories link back to. A session runs the story skill with the person, agrees what to build and why, and writes it down as a story. The spec skill then works out the design with the person and adds it to the story, which makes it a spec. The building skill then splits a spec among the plugin's agents. It is made for Claude Code only, so skills and agents may rely on Claude Code's agents, tools and frontmatter.

Definition of done: `claude plugin validate .`

## Layout

* `.claude-plugin/marketplace.json`: the marketplace, `swe-skills`, with its one plugin.
* `plugins/swe/.claude-plugin/plugin.json` and a README.
* `plugins/swe/skills/prd/`: the skill that agrees a product's problem, goals and scope, and writes a PRD of numbered high-level requirements, and `prd-template.md`. The story skill splits an agreed PRD into stories.
* `plugins/swe/skills/story/`: the skill that agrees what a change must do and why, and writes its stories, and `story-template.md`, the sections of a story. Claude loads the skill when a request fits its description, and the person can type `/swe:story`.
* `plugins/swe/skills/spec/`: the skill that holds the design discussion with the person when a story is picked up, and `spec-template.md`, the areas of the design. It adds the design to the story's issue, which makes it a spec.
* `plugins/swe/skills/building/`: the skill that builds one spec. It plans the spec as parts and builds one at a time with the person, in the session's checkout: a code-writer builds each part and stops before it pushes.
* `plugins/swe/skills/diff-review/`: the skill the person reviews a change with. `scripts/split_hunks.py` cuts the diff into hunks, `scripts/check_plan.py` checks the sittings Claude plans, and `scripts/serve.py` serves `assets/index.html` and relays questions and readings to `claude -p` with `prompts/reviewer.md`. It is self-contained, so it can move to a plugin of its own.
* `plugins/swe/skills/bug/`: the skill that reproduces, files, triages and reviews bugs, with `references/triage.md` and `references/escape.md`. It hands a fix to a code-writer.
* `plugins/swe/skills/spike/`: the skill that frames a spike with the person, runs it now or files it, and records its finding. It launches spike-runner agents to do the investigation; `references/integration.md` holds the questions for a new third-party API.
* `plugins/swe/agents/`: `explorer`, `spike-runner`, `story-reviewer`, `spec-reviewer`, `code-writer`, `code-reviewer` and `test-reviewer`. The spike-runner runs one framed spike in a scratch directory and reports what it found. Each code-writer writes the failing tests for its part of a spec, builds, launches the code-reviewer and test-reviewer together, stops for the person to read the code, then opens the merge request and watches CI.
* `plugins/swe/hooks/`: `hooks.json` runs at session start and prints `working-agreement.md` into the session. It reaches the session, not the agents it launches.
* `tools/trigger-gauge.py` checks that each skill and each agent fire on the requests meant for them and stay quiet on others, over `tools/trigger-cases.json`: about 50 phrases per part and 57 negatives, typed into a fixture repository. The target is 9 hits in 10 for each part, on the tuning phrases and again on the held-out ones. Rerun it after changing a `description`, and never copy a phrase's wording into a description.
* `experiments/` holds one folder per experiment on the plugin's design, each with a `SPEC.md` to run it again from nothing and a `RESULTS.md`. `experiments/harness/` holds the scripts, prompts and task list they share.
* `research/` is local and git-ignored. `alignment-evidence.md` says what backs each line of the skill and the agents, and how strongly. `decision-load.md` is the evidence on the person's attention, from the removed alignment skill.

## Rules for changes

* **Ground every decision.** Record in `research/alignment-evidence.md` what backs a new or changed line, how strong it is, the date, and who decided it.
* **Skills and agent prompts cite no sources.** The agents running them have never read the research.
* **The story and spec skills stay short.** Each holds the steps one change goes through, in order, and the reason for each. Keep each under 30 lines, and change it only after the same failure has happened twice. Agents can hold longer steps, because each does one job and returns.
* **Check Claude Code behaviour against its docs** (`https://code.claude.com/docs/en/<page>.md`) before relying on it, and say what you verified and what you didn't. For example, a skill's `model` applies only when the person types its command.
* **Runtime reach:** only `plugins/swe/skills/`, `plugins/swe/agents/` and `plugins/swe/hooks/working-agreement.md` reach a session or an agent. A term this repo coins is defined in the file that uses it.
* **Version:** keep the version in `plugin.json` equal to the `marketplace.json` entry, and bump both together.
* **Skill paths** in `marketplace.json` are `./skills/<skill>`, relative to the plugin's `source`, with no `..`.
* **Write plain English.** Short sentences, concrete examples, one idea per bullet.

## Testing a change

* `claude plugin validate .` passes.
* For a change to a `description`, `python3 tools/trigger-gauge.py --set all` keeps every part at 9 in 10 or better, and the negatives too. It runs about 360 headless Opus sessions, so it costs money; use `--only` while iterating.
* For a change to the skill or an agent, run it on a scratch repository with `claude --plugin-dir plugins/swe`, and say in the merge request what you saw.
