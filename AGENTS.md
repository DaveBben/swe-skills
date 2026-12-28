# Guide for agents

`swe-skills` is a minimal, tool-agnostic methodology and toolkit for agentic software engineering: one two-loop methodology, three earned skills (`align`, `pairing`, and `writing-failing-tests`), two independent agents (`code-reviewer` and `test-reviewer`), and one lean self-contained safety hook (`guard.py`). Repository verification harnesses belong in per-language template/harness plugins (such as `python-template`), not here.

## Layout

* `README.md`: the two-loop methodology (per-slice: **Align & define "done" → Design → Execute in small committed portions → Verify independently**; per-repo: **Repository harness → Ship, observe & improve**), working rules, toolkit index, and cross-harness setup.
* `skills/align/`: canonical portable skill for story interviewing, vertical slicing/mapping, decision-boundary grilling, and two-products checks (`SKILL.md` + on-demand `references/{interview,slicing,edge-cases,template}.md`).
* `skills/pairing/`: canonical portable skill for building an agreed story together one behavioral portion at a time, settling choices before each portion, writing failing tests first, committing to a branch before moving to the next portion, and ending with both reviews and a merge request.
* `skills/writing-failing-tests/`: canonical portable skill for writing honest red-first tests (`SKILL.md` + on-demand `references/test-levels.md`).
* `agents/code-reviewer.md`: read-only, fresh-context reviewer of the code that proves its findings or drops them. Both reviewers are slow, so they run once, when a merge request is about to be opened.
* `agents/test-reviewer.md`: read-only, fresh-context test auditor that proves findings against plausible wrong builds or drops them.
* `hooks/`: zero-dependency, tool-agnostic `guard.py` (supporting Claude Code, Antigravity, Codex, DeepSeek Harness bridges, and CLI), thin zero-dep TypeScript shims (`pi-guard.ts` for Pi and `opencode-guard.ts` for OpenCode) that delegate to `guard.py`, and `examples/{claude-settings.json,antigravity-hooks.json,codex-hooks.json,dsh-cordis-patch.yml}`.
* `.claude-plugin/`: thin Claude Code plugin & marketplace manifests (`marketplace.json`, `plugin.json`, `hooks.json`) pointing at the root canonical `skills/`, `agents/`, and `hooks/guard.py` with no symlinks or duplication (also consumable by DeepSeek Harness's `@deepseek-ai/dsh-hooks-claude-code` bridge).
* `plugin.json` & `hooks.json`: thin Antigravity native plugin manifest and root hook registration pointing at `./hooks/guard.py`.
* `.codex-plugin/plugin.json` & `.agents/plugins/marketplace.json`: thin Codex plugin & marketplace manifests pointing at the repo root.
* `package.json`: thin Pi package manifest (`"pi"`) exposing `./skills`, `./hooks/pi-guard.ts`, and both `./agents/*.md`.
* `experiments/`: empirical studies backing this minimal design (`01`–`06`).
* `research/`: local git-ignored evidence notes.

## Rules for changes

* **Stay minimal and earned:** only add a skill, agent, or hook when plain methodology reliably falls short in real projects or experiments.
* **Stay tool-agnostic:** canonical `skills/`, `agents/`, and `hooks/guard.py` must not assume a single vendor's plugin manifest or per-repo config file. Keep `guard.py` stdlib-only and keep TypeScript shims zero-dependency; never duplicate rules outside `guard.py`.
* **Keep versions in sync:** keep `version` identical across `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, `plugin.json`, `.codex-plugin/plugin.json`, and `package.json`, and bump all five together.
* **Write plain English:** short sentences, concrete examples, one idea per bullet. Keep `README.md`, `skills/*/SKILL.md`, and `agents/*.md` concise.
* **Skills and agents cite no research:** the agents executing them don't need citations.

## Verification

Run the hook self-test and plugin validators after any change:

```bash
python3 hooks/guard.py --self-test
agy plugin validate .
claude plugin validate .
```
