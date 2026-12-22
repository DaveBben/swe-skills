# Guide for agents

`swe-skills` is one Claude Code plugin, `swe`, for a human-led workflow: the person designs and drives, and Claude reviews their design and pairs with them, so they can own what gets built. For a new product, a session first runs the prd skill and writes a PRD with requirements (`R-n`) and constraints (`C-n`). The story skill agrees thin stories with the person. A hook loads the ADRs in force into every session. The person (or a small group) works out the approach with the talk-it-through skill, which steers and stress-tests their design, hands hard-to-undo choices to the adr skill, and writes a short shareable design note under `docs/designs/`. The pair-programming skill has Claude pair with them test-first. When they would rather stay hands-off, the building skill hands the parts to code-writer agents (test-first on fast local checks), merges them, runs local CI-parity checks, has the code-reviewer and test-reviewer check the merged change (or each part on large builds), and opens one merge request for the whole change. It must work for one person on their own project and for a team. It is made for Claude Code only, so skills and agents may rely on Claude Code's agents, tools and frontmatter.

Definition of done: `claude plugin validate .`

## Layout

* `.claude-plugin/marketplace.json`: the marketplace, `swe-skills`, with its one plugin.
* `plugins/swe/.claude-plugin/plugin.json` and a README.
* `plugins/swe/skills/prd/`: the skill that agrees a new product's problem, goals, scope and constraints, and writes a PRD of numbered requirements and constraints, and `prd-template.md`. The story skill splits an agreed PRD into stories.
* `plugins/swe/skills/story/`: the skill that agrees what a change must do and why, and writes its stories, `story-template.md`, the sections of a story, and `splitting.md`, how to slice one thin. Claude loads the skill when a request fits its description, and the person can type `/swe:story`.
* `plugins/swe/skills/talk-it-through/`: the skill that steers and stress-tests the design a person or small group works out, using `references/steering.md` to track design areas silently and `references/design-note.md` to write a short shareable design note under `docs/designs/`. It hands each hard-to-undo choice to the adr skill.
* `plugins/swe/skills/adr/`: the skill that records one decision as `docs/adr/<decision-name>.md`, in the person's reasons, with `references/long-form.md`.
* `plugins/swe/skills/pair-programming/`: the skill that pairs with the person on code, test-first, on the story or PRD it is given, one step at a time, checks the story's constraints, and launches the code-reviewer and test-reviewer together before its merge request. `references/verification.md` lists the kinds of check, from unit tests to production, and when each pays.
* `plugins/swe/skills/building/`: the skill that builds a change hands-off: it plans the story, document or bare request as parts and has code-writer agents build them in parallel worktrees where files don't overlap, then merges the parts, runs local CI-parity checks, has the code-reviewer and test-reviewer check the merged change (or each part on large builds), opens one merge request and fixes its pipeline.
* `plugins/swe/skills/bug/`: the skill that reproduces, files, triages and reviews bugs, with `references/triage.md` and `references/escape.md`. It pairs on a fix.
* `plugins/swe/skills/spike/`: the skill that frames a spike with the person, runs it now or files it, and records its finding. It launches spike-runner agents to do the investigation; `references/integration.md` holds the questions for a new third-party API.
* `plugins/swe/agents/`: `explorer`, `spike-runner`, `story-reviewer`, `code-writer`, `code-reviewer` and `test-reviewer`. The code-writer builds one part test-first and hands back its branch (running its own review when invoked standalone or when `building` requests per-part review on large builds). The spike-runner runs one framed spike in a scratch directory and reports what it found. The code-reviewer and test-reviewer review a branch together, read-only, before a paired merge request, on a merged `building` branch (or per part on large builds), or when the person asks.
* `plugins/swe/hooks/`: `hooks.json` runs at session start. It prints `working-agreement.md`, which holds how Claude speaks, explains, asks and routes across workflow phases, and runs `adr_index.py`, which lists the ADRs in force. They reach the session, not the agents it launches.
* `tools/trigger-gauge.py` checks that each skill and each agent fire on the requests meant for them and stay quiet on others, over `tools/trigger-cases.json`: about 50 phrases per part and the negatives, typed into a fixture repository. The target is 9 hits in 10 for each part, on the tuning phrases and again on the held-out ones. Rerun it after changing a `description`, and never copy a phrase's wording into a description.
* `experiments/` holds one folder per experiment on the plugin's design, each with a `SPEC.md` to run it again from nothing and a `RESULTS.md`. `experiments/harness/` holds the scripts, prompts and task list they share.
* `archive/` holds retired parts, out of the plugin: the spec skill and the spec-reviewer agent.
* `research/` is local and git-ignored. `alignment-evidence.md` says what backs each line of the skill and the agents, and how strongly. `decision-load.md` is the evidence on the person's attention, from the removed alignment skill.

## Rules for changes

* **Ground every decision.** Record in `research/alignment-evidence.md` what backs a new or changed line, how strong it is, the date, and who decided it.
* **Skills and agent prompts cite no sources.** The agents running them have never read the research.
* **The story and talk-it-through skills stay short.** Each holds the steps one change goes through, in order, and the reason for each. Keep each under 150 lines, and change it only after the same failure has happened twice. Agents can hold longer steps, because each does one job and returns.
* **Check Claude Code behaviour against its docs** (`https://code.claude.com/docs/en/<page>.md`) before relying on it, and say what you verified and what you didn't. For example, a skill's `model` applies only when the person types its command.
* **Runtime reach:** only `plugins/swe/skills/`, `plugins/swe/agents/` and what `plugins/swe/hooks/` prints reach a session or an agent. A term this repo coins is defined in the file that uses it.
* **Version:** keep the version in `plugin.json` equal to the `marketplace.json` entry, and bump both together. A project stays on the version it started with until it ends.
* **Skill paths** in `marketplace.json` are `./skills/<skill>`, relative to the plugin's `source`, with no `..`.
* **Write plain English.** Short sentences, concrete examples, one idea per bullet.

## Testing a change

* `claude plugin validate .` passes.
* For a change to a `description`, `python3 tools/trigger-gauge.py --set all` keeps every part at 9 in 10 or better, and the negatives too. It runs about 360 headless Opus sessions, so it costs money; use `--only` while iterating.
* For a change to the skill or an agent, run it on a scratch repository with `claude --plugin-dir plugins/swe`, and say in the merge request what you saw.
