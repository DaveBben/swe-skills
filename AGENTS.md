# Guide for agents

`swe-skills` is a minimal, tool-agnostic methodology and toolkit for agentic software engineering: one two-loop methodology, two earned skills (`align` and `harness`), one empirically proven independent agent (`test-reviewer`), and two lean self-contained hooks (`guard.py` and `post_edit_check.py`).

## Layout

* `METHODOLOGY.md`: the two-loop methodology (per-slice: **Align & define "done" → Design → Execute → Verify independently**; per-repo: **Harness → Ship, observe & improve**) and working rules.
* `skills/align/`: vertical slicing and edge-case grilling (`SKILL.md` + `references/edge-cases.md`).
* `skills/harness/`: `./check` verification harness setup, compounding lessons, `references/verification.md`, 6 on-demand language packs (`references/{python,typescript,rust,java,swift,c}.md`), and reusable Python check/Semgrep assets (`assets/python/`).
* `agents/test-reviewer.md`: read-only, fresh-context test auditor that proves findings against plausible wrong builds or drops them.
* `hooks/`: zero-dependency, tool-agnostic `guard.py` and `post_edit_check.py` (supporting Claude Code, Antigravity, and CLI) + `examples/{claude-settings.json,antigravity-hooks.json}`.
* `experiments/`: empirical studies backing this minimal design (`01`–`05`).
* `research/`: local git-ignored evidence notes.

## Rules for changes

* **Stay minimal and earned:** only add a skill, agent, or hook when plain methodology reliably falls short in real projects or experiments.
* **Stay tool-agnostic:** skills, agents, and hooks must not assume a single vendor's plugin manifest or per-repo config file. Keep hooks stdlib-only and compatible with both Claude Code and Antigravity stdin/stdout contracts.
* **Write plain English:** short sentences, concrete examples, one idea per bullet. Keep `METHODOLOGY.md`, `skills/*/SKILL.md`, and `agents/test-reviewer.md` concise.
* **Skills and agents cite no research:** the agents executing them don't need citations.

## Verification

Every hook self-test must pass after any change:

```bash
python3 hooks/guard.py --self-test
python3 hooks/post_edit_check.py --self-test
```
