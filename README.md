# swe-skills

A minimal, tool-agnostic methodology and toolkit for agentic software engineering: **one lightweight two-loop methodology, 2 earned skills, 1 independent reviewer, and 2 lean hooks.**

Works with Claude Code, Antigravity, Codex, Cursor, or any coding agent that reads markdown files and runs shell commands.

---

## Philosophy

Most of the value in agentic engineering comes from the **methodology** and **clear task constraints**, not a giant stack of skills. Our own empirical studies in [experiments/](experiments/) back this up:

* A two-sentence prompt hit nearly the same bug-catch rate as a full instruction stack ([Experiment 4](experiments/04-bare-prompt/RESULTS.md))—except when requirements were underspecified and the agent guessed wrong (16% vs. 10% invalid tests).
* A separate `test-reviewer` in a fresh context jumped fault detection from 68% to 85% ([Experiment 2](experiments/02-separate-test-reviewer/RESULTS.md)).
* Separate test-writers and hidden tests underperformed or caught 0/57 ([Experiment 1](experiments/01-separate-test-writer/RESULTS.md), [Experiment 3](experiments/03-held-back-tests/RESULTS.md)).

So this repository keeps only what empirically earns its keep:

| Piece | Path | Role |
|---|---|---|
| **Methodology** | [METHODOLOGY.md](METHODOLOGY.md) | Two-loop guide: per-slice (**Align & define "done" → Design → Execute → Verify independently**) + per-repo (**Harness → Ship, observe & improve**) |
| **Skill 1: Align** | [skills/align/SKILL.md](skills/align/SKILL.md) | Slice thin and grill for failure/edge cases before writing code |
| **Skill 2: Harness** | [skills/harness/SKILL.md](skills/harness/SKILL.md) | Bootstrap `./check` + language stacks (`Python`, `TypeScript`, `Rust`, `Java`, `Swift`, `C`) and compound bugs into checks |
| **Agent: Test reviewer** | [agents/test-reviewer.md](agents/test-reviewer.md) | Fresh-context, read-only audit of whether tests actually fail on wrong builds |
| **Hook 1: Safety guard** | [hooks/guard.py](hooks/guard.py) | Blocks force-push to `main`, `git add -A/.`, `--no-verify`, secret edits, destructive infra commands, and `uv` slopsquatting |
| **Hook 2: Post-edit check** | [hooks/post_edit_check.py](hooks/post_edit_check.py) | Optional ~1 s single-file formatter/linter (`./.post-edit` or zero-config auto-detect for `ruff`, `biome`, `rustfmt`, `gofmt`, `uv lock`) |

---

## Quick setup

### 1. Methodology
Copy or link [METHODOLOGY.md](METHODOLOGY.md) into your project's `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md` (or keep it in your global agent instructions).

### 2. Skills & reviewer agent
Symlink or copy `skills/` and `agents/` into your tool's discovery directory:

* **Antigravity:**
  ```bash
  mkdir -p ~/.gemini/config/skills
  ln -s /path/to/swe-skills/skills/align ~/.gemini/config/skills/align
  ln -s /path/to/swe-skills/skills/harness ~/.gemini/config/skills/harness
  ```
  *(Or place under `.agents/skills/` inside a project.)*
* **Claude Code:**
  ```bash
  mkdir -p ~/.claude/skills ~/.claude/agents
  ln -s /path/to/swe-skills/skills/align ~/.claude/skills/align
  ln -s /path/to/swe-skills/skills/harness ~/.claude/skills/harness
  ln -s /path/to/swe-skills/agents/test-reviewer.md ~/.claude/agents/test-reviewer.md
  ```
* **Codex / Cursor / other tools:** point your skills folder at `skills/` and invoke `agents/test-reviewer.md` in a fresh chat/subagent to audit a diff's tests.

### 3. Lean hooks (optional)
Both hooks auto-detect Claude Code (`tool_name`) and Antigravity (`toolCall`) JSON schemas—and also work as standalone CLI tools—with zero per-repo JSON config.

* **Claude Code:** merge [hooks/examples/claude-settings.json](hooks/examples/claude-settings.json) into `~/.claude/settings.json` (or `.claude/settings.json`), replacing `/path/to/swe-skills`.
* **Antigravity:** copy [hooks/examples/antigravity-hooks.json](hooks/examples/antigravity-hooks.json) into `~/.gemini/config/hooks.json` (or `.agents/hooks.json`), replacing `/path/to/swe-skills`.
* **Disable post-edit checks temporarily:** set `POST_EDIT_CHECK=off`.
* **Customize per-repo post-edit checks:** add an executable `./.post-edit` script at the repo root (called as `./.post-edit <file>`).

---

## Testing this repo

```bash
python3 hooks/guard.py --self-test
python3 hooks/post_edit_check.py --self-test
```

MIT license.
