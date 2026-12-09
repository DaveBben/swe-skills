# Guide for agents

`swe-skills` is one Claude Code plugin, `swe`. A long-lived session runs the alignment skill with the person and hands the work to the plugin's agents. It is made for Claude Code only, so skills and agents may rely on Claude Code's agents, tools and frontmatter.

Definition of done: `claude plugin validate .`

## Layout

* `.claude-plugin/marketplace.json`: the marketplace, `swe-skills`, with its one plugin.
* `plugins/swe/.claude-plugin/plugin.json` and a README.
* `plugins/swe/skills/alignment/`: the skill, with `references/` for the brief example and the ADR shape.
* `plugins/swe/agents/`: `spike`, `clarifier`, `decision-finder`, `code-writer`, `code-reviewer` and `test-reviewer`. The code-writer writes the failing tests, builds, launches the code-reviewer and test-reviewer together, opens the merge request and watches CI.
* `tools/trigger-gauge.py` checks that the skill and each agent fire on the requests meant for them and stay quiet on others, over `tools/trigger-cases.json`: 50 phrases per part and 57 negatives, typed into a fixture repository. The target is 9 hits in 10 for each part, on the tuning phrases and again on the held-out ones. Rerun it after changing a `description`, and never copy a phrase's wording into a description.
* `experiments/` holds one folder per experiment on the plugin's design, each with a `SPEC.md` to run it again from nothing and a `RESULTS.md`. `experiments/harness/` holds the scripts, prompts and task list they share.
* `research/` is local and git-ignored. `alignment-evidence.md` says what backs each line of the skill and the agents, and how strongly. `decision-load.md` backs the skill's section on the person's attention.

## Rules for changes

* **Ground every decision.** Record in `research/alignment-evidence.md` what backs a new or changed line, how strong it is, the date, and who decided it.
* **Skills and agent prompts cite no sources.** The agents running them have never read the research.
* **Skills are knowledge, not procedures.** The alignment skill serves a session that stays with the person for weeks. Write who decides, what always holds, what good looks like, the tools, and how much to do. Agents can follow steps, because each does one job and returns.
* **Check Claude Code behaviour against its docs** (`https://code.claude.com/docs/en/<page>.md`) before relying on it, and say what you verified and what you didn't. For example, a skill's `model` applies only when the person types its command.
* **Runtime reach:** only `plugins/swe/skills/` and `plugins/swe/agents/` reach an agent. A term this repo coins is defined in the file that uses it.
* **Version:** keep the version in `plugin.json` equal to the `marketplace.json` entry, and bump both together.
* **Skill paths** in `marketplace.json` are `./skills/<skill>`, relative to the plugin's `source`, with no `..`.
* **Write plain English.** Short sentences, concrete examples, one idea per bullet.

## Testing a change

* `claude plugin validate .` passes.
* For a change to a `description`, `python3 tools/trigger-gauge.py --set all` keeps every part at 9 in 10 or better, and the negatives too. It runs about 400 headless Opus sessions, so it costs money; use `--only` while iterating.
* For a change to the skill or an agent, run it on a scratch repository with `claude --plugin-dir plugins/swe`, and say in the merge request what you saw.
