# Guide for agents

`swe-skills` is one Claude Code plugin, `swe`, balancing modern loop/harness engineering with active human code ownership, working cleanly both solo and on teams while avoiding unnecessary ceremony. It is made for Claude Code only, so skills, agents, and hooks rely on Claude Code's native plugin features.

Definition of done: `claude plugin validate .` and all hook `--self-test` scripts pass.

## Layout

* `.claude-plugin/marketplace.json`: the marketplace, `swe-skills`, with its one plugin (`swe`).
* `plugins/swe/.claude-plugin/plugin.json` and `plugins/swe/README.md`.
* `plugins/swe/skills/start/`: manual-only front-door router (`/swe:start`, `disable-model-invocation: true`) that inspects repo state and routes into the right skill without competing for auto-triggers.
* `plugins/swe/skills/prd/`: multi-journey/team PRD skill + `prd-template.md` (read-only `explorer` fresh-reader check).
* `plugins/swe/skills/story/`: thin vertical stories with executable behavioral scenarios (`AC-n`), inline solo fast path, `interview.md`, `splitting.md`, and `story-template.md`.
* `plugins/swe/skills/talk-it-through/`: design steering (`references/steering.md`), top-3 assumption defense, ADR handoff, and ephemeral single-story notes or async team RFCs (`references/design-note.md`) without committing rotting `docs/designs/` files by default.
* `plugins/swe/skills/adr/`: records hard-to-undo decisions in the repo's ADR dir with human-defendable rationale (`provisional` if deferred) and executable `Detector` checks (`references/long-form.md`).
* `plugins/swe/skills/harness/`: audits/bootstraps language verification stacks via on-demand packs in `references/{python,typescript,rust,java,swift,c}.md` (plus reusable Python `check`, `conftest.py`, and 13 `.semgrep/` rules in `assets/python/`), `.swe.json`, executable `C-n`/ADR checks, `.worktreeinclude`, recorded local fakes, and compounds lessons from recurring review/bug failures into permanent guardrails.
* `plugins/swe/skills/pair-programming/`: risk-tiered human-steered loops (fast autonomous loops on plumbing, human-generated invariants/logic on risky seams), stakes-gated review, optional decision-defense check, and the shared testing standard in `references/verification.md`.
* `plugins/swe/skills/building/`: fast mostly hands-off building—confirms inferred criteria on bare requests, single-part fast lane or parallel worktrees (`Mode: orchestrated` / `orchestrated-reviewed`), commits/carries uncommitted ADRs, runs local CI-parity checks once, always runs integrated `code-reviewer` + `test-reviewer` review (including cross-part review on large builds), pauses on owned code for a pre-PR Decision Map & defense gate, opens a PR with Proof & evidence (or stacked PRs on large team builds, or stops locally in solo mode), and caps CI-fix retries.
* `plugins/swe/skills/bug/`: deterministic reproduction, fast single-loop reproduce-fix-harden path for solo/immediate fixes, structured team reports/triage (`references/triage.md`), and compound escape hardening (`references/escape.md`).
* `plugins/swe/skills/spike/`: informal 5-minute checks or 4-line framed spikes via `spike-runner`, saving sanitized third-party API traces (`references/integration.md`) for recorded local fakes, plus on-demand domain playbooks (`references/playbooks.md`).
* `plugins/swe/agents/`: 6 bounded agents (`maxTurns` set on all; `disallowedTools` on read-only agents): `explorer` (fact lookup + Ownership Map mode), `spike-runner`, `story-reviewer` (accepts issue, file path, or inline criteria), `code-writer` (green bisect-safe commits, working-tree red check, `standalone`/`orchestrated`/`orchestrated-reviewed` modes, 3-attempt stuck-loop breaker), `code-reviewer` (spec-optional, teammate PR + comment-response mode, no redundant full-suite rerun), and `test-reviewer` (spec-optional, post-failure state focus, mutation-first).
* `plugins/swe/hooks/`: `hooks.json` registers `SessionStart` (`working-agreement.md` + `adr_index.py`), `SubagentStart` (`adr_index.py --subagent`, injecting `.swe.json`, auto-detected ADRs, and shared reference paths), `PreToolUse` (`guard.py` shell-parsed read-only/secret/git-add/hook-bypass/prod/`uv` slopsquatting guard + `gate.py pr` cached `./check --full`/diff-cap/suppression/mutant/optional `agy` second-model review gate), `PostToolUse` (`post_edit_check.py` running `.swe.json` `post_edit` glob rules or `post_edit_cmd`), `Stop` (`gate.py stop`, opt-in via `"stop_check": true`), and `SubagentStop` (`subagent_stop.py` enforcing clean worktrees, cached fast checks across edited repos, and probe-worktree cleanup). Note: Claude Code ignores `hooks`, `permissionMode`, and `mcpServers` in plugin agent frontmatter, so all plugin hooks live in `hooks.json`.
* `tools/trigger-gauge.py` and `tools/trigger-cases.json`: trigger accuracy test suite.
* `experiments/`: empirical experiments backing plugin design (`01`–`05`).
* `archive/`: retired `spec` skill and `spec-reviewer` agent.
* `research/`: local git-ignored evidence log (`alignment-evidence.md`, `decision-load.md`).

## Rules for changes

* **Ground every decision.** Record in `research/alignment-evidence.md` what backs a new or changed line, how strong it is, the date, and who decided it.
* **Skills and agent prompts cite no sources.** The agents running them have never read the research.
* **The story and talk-it-through skills stay short.** Keep each under 150 lines, and avoid duplicating shared rules across agents—put shared testing standards in `plugins/swe/skills/pair-programming/references/verification.md`.
* **Check Claude Code behaviour against its docs** (`https://code.claude.com/docs/en/<page>.md`) before relying on it, and say what you verified and what you didn't.
* **Runtime reach:** only `plugins/swe/skills/`, `plugins/swe/agents/` and what `plugins/swe/hooks/` prints reach a session or an agent. A term this repo coins is defined in the file that uses it.
* **Version:** keep the version in `plugin.json` equal to the `marketplace.json` entry, and bump both together.
* **Skill paths** in `marketplace.json` are `./skills/<skill>`, relative to the plugin's `source`, with no `..`.
* **Write plain English.** Short sentences, concrete examples, one idea per bullet.

## Testing a change

* `claude plugin validate .` passes.
* Every hook script self-test passes: `python3 plugins/swe/hooks/adr_index.py --self-test`, `guard.py --self-test`, `gate.py --self-test`, `post_edit_check.py --self-test`, `subagent_stop.py --self-test`.
* `python3 tools/trigger-gauge.py --self-test` passes. For a change to a `description`, rerun `python3 tools/trigger-gauge.py --only <changed> --set all` (costs API money).
* For a workflow change, test on a scratch repository with `claude --plugin-dir plugins/swe`.
