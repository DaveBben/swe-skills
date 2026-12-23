# swe-skills

A minimal, tool-agnostic methodology and toolkit for agentic software engineering: **one lightweight two-loop methodology, 2 earned skills, 1 independent reviewer, and 1 lean safety hook.**

Works with Claude Code, Antigravity, Codex, Cursor, or any coding agent that reads markdown files and runs shell commands.

---

## The methodology

Keep this in plain English—copy the two loops and working rules below into a project's `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`, and reach for skills or agents only where plain prompts reliably fall short.

Agentic work runs as **two loops**: a fast loop per thin slice, and a compounding loop per repository.

### Per-slice loop

#### 1. Align and define "done"
Agree on the problem, why it matters, **one thin vertical slice**, and **checkable acceptance criteria** before writing code.
* Write "done" in a form something can verify—executable `Given / When / Then` scenarios, a test table, a measurable metric, or golden example outputs. An agent cannot verify its work against a vague goal.
* Surface failure and edge cases upfront (empty states, limits, retries, concurrency, auth, halfway failures, interruptions, expiry, undo), and state what is out of scope for now.
* If an unknown blocks alignment (API behavior, feasibility, or a new UI flow), run a quick throwaway **spike** first—keep the answer and discard the code.
* Keep slice specs ephemeral (in chat, a scratch note, or the PR description) and let passing tests become the permanent record—avoid maintaining a prose spec that drifts from code.
* Load [`skills/align/SKILL.md`](skills/align/SKILL.md) when requirements are fuzzy or you want structured slicing and edge-case grilling.

#### 2. Design
Talk through the simplest approach before coding.
* Have the agent push back on assumptions and call out the 2–3 choices that are painful to undo later (data model, concurrency/integrity boundaries, external contracts).
* Keep the plan brief (a few bullets in chat or the PR description); only save a durable note for choices that are genuinely hard to reverse.

#### 3. Execute in small slices
Build, run `./check`, and fix one piece at a time against the agreed criteria.
* **Keep context clean:** start a fresh session (`/clear`) for each slice—and between align/design and coding when context gets long—so stale logs don't degrade execution.
* **Checkpoint and reset on loops:** commit green checkpoints before risky edits. If 2–3 fix attempts loop on the same failure, `git reset` to the last green checkpoint and rethink fresh instead of layering patches on broken code.
* **Rule:** a change is not done until `./check` passes.

#### 4. Verify independently
*"The agent says it works" isn't evidence.* Escalate verification in order:
1. **Fast deterministic checks (`./check`):** format, lint, strict types, and unit/integration tests—keep it fast (<10 s) so you run it constantly.
2. **Browser and live check (UI or user-facing changes):** exercise the running app in a headless browser (`./check --ui` or a quick Playwright pass checking visible state, desktop + mobile, and zero console/network errors), then click through it yourself before picking the next slice.
3. **Fresh-context review (non-trivial or risky changes):**
   * Review the production diff in a fresh context for missing auth/access checks, untrusted input flaws, swallowed errors, and duplicated or bloated code.
   * For stateful or risky logic (auth, concurrency, money, data writes, tricky bug fixes), also run [`agents/test-reviewer.md`](agents/test-reviewer.md) in a separate fresh context to prove the tests actually fail on plausible wrong builds.

### Per-repo loop (build once, improve as you go)

#### Set up the harness
Give the agent the context, tools, permissions, and fast `./check` feedback loop it needs once per repository. Start with a **Day-1 baseline** (format, lint, strict types, tests, fast `./check`), and add heavier checks only as the repo earns them. Load [`skills/harness/SKILL.md`](skills/harness/SKILL.md) to bootstrap a stack or tighten checks.

#### Ship, observe, and improve
When something fails in review, live use, or production:
1. Fix the output.
2. Compound the lesson into the cheapest permanent guardrail so it does not recur—**type/schema constraint → lint/static check → regression test → one-line prose rule** as a last resort.

Periodically run a small **cleanup slice** to delete dead code, merge duplicated helpers, and reverse structural drift before it compounds.

### Working rules

* **Match ceremony to stakes:** skip this loop for typos, one-line fixes, and pure questions. Don't create tickets, PRDs, or config files you won't maintain.
* **Plain English, bottom line first:** skip preamble, recap, hedging, and filler.
* **Push back when you disagree:** say why and offer a simpler or safer option before doing what was asked.
* **Trust reality over stale prose:** running code and passing checks override outdated docs; flag contradictions.
* **Inspect before asking:** never ask what a file or command can answer.
* **Make every pause a concrete decision:** batch 1–3 bounded choices with trade-offs and a recommendation so "yes" accepts fast.

---

## Why so little?

Most of the value comes from the methodology and clear task constraints, not a giant stack of skills. Our own empirical studies in [experiments/](experiments/) back this up:

* A two-sentence prompt hit nearly the same bug-catch rate as a full instruction stack ([Experiment 4](experiments/04-bare-prompt/RESULTS.md))—except when requirements were underspecified and the agent guessed wrong (16% vs. 10% invalid tests).
* A separate `test-reviewer` in a fresh context jumped fault detection from 68% to 85% ([Experiment 2](experiments/02-separate-test-reviewer/RESULTS.md)).
* Separate test-writers and hidden tests underperformed or caught 0/57 ([Experiment 1](experiments/01-separate-test-writer/RESULTS.md), [Experiment 3](experiments/03-held-back-tests/RESULTS.md)).

## The toolkit

Only the pieces that earn their keep:

| Piece | Path | Role |
|---|---|---|
| **Skill 1: Align** | [skills/align/SKILL.md](skills/align/SKILL.md) | Slice thin and grill for failure/edge cases before writing code |
| **Skill 2: Harness** | [skills/harness/SKILL.md](skills/harness/SKILL.md) | Bootstrap a Day-1 `./check` (with Python & TypeScript packs), add hardening checks when earned, and compound bugs into checks |
| **Agent: Test reviewer** | [agents/test-reviewer.md](agents/test-reviewer.md) | Fresh-context, read-only audit of whether tests actually fail on wrong builds |
| **Hook: Safety guard** | [hooks/guard.py](hooks/guard.py) | Optional workflow rail blocking force-push to `main`, `git add -A/.`, `--no-verify`, secret edits, and destructive infra commands |

---

## Quick setup

The canonical `skills/`, `agents/`, and `hooks/guard.py` live at the repo root with thin plugin manifests beside them, so one repository installs cleanly across harnesses with zero duplication.

### 1. Install the toolkit

* **Claude Code (plugin install):**
  ```bash
  claude plugin marketplace add DaveBben/swe-skills
  claude plugin install swe@swe-skills
  ```
  Or inside Claude Code (2.1.275+):
  ```text
  /plugin install swe --marketplace DaveBben/swe-skills
  ```
  Then start a new session or run `/reload-plugins`. Installs `swe:align`, `swe:harness`, `swe:test-reviewer`, and the `guard.py` `PreToolUse` hook automatically.
* **Antigravity (plugin install):**
  ```bash
  git clone https://github.com/DaveBben/swe-skills.git
  agy plugin install ./swe-skills
  ```
  *(Or symlink the cloned repo into `~/.gemini/config/plugins/swe` or `.agents/plugins/swe`.)* Installs `align`, `harness`, `test-reviewer`, and the `guard.py` `PreToolUse` hook automatically.
* **Codex, Cursor, and other Agent Skills harnesses:**
  ```bash
  npx skills add DaveBben/swe-skills
  ```
  *(Or symlink `skills/align` and `skills/harness` into `.agents/skills/` or `~/.agents/skills/`.)* Invoke `agents/test-reviewer.md` in a fresh chat/subagent to audit a diff's tests.

### 2. Copy the methodology (all harnesses)
Copy the methodology section above into your project's `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md` (or your global agent instructions). It is kept opt-in so installing the plugin never bloats sessions that don't need it.

### 3. Standalone safety guard hook (optional, without plugin install)
`hooks/guard.py` auto-detects Claude Code (`tool_name`) and Antigravity (`toolCall`) JSON schemas—and works as a standalone CLI—with zero per-repo config. Treat it as a convenience workflow rail, not a security boundary; pair it with OS sandboxing and native tool permissions for real isolation.

* **Claude Code:** merge [hooks/examples/claude-settings.json](hooks/examples/claude-settings.json) into `~/.claude/settings.json` (or `.claude/settings.json`), replacing `/path/to/swe-skills`.
* **Antigravity:** copy [hooks/examples/antigravity-hooks.json](hooks/examples/antigravity-hooks.json) into `~/.gemini/config/hooks.json` (or `.agents/hooks.json`), replacing `/path/to/swe-skills`. *(Note: Antigravity's `PreToolUse` payload does not include `agent_type`, so role-scoped read-only checks only apply in Claude Code and CLI `--role`.)*

---

## Testing this repo

```bash
python3 hooks/guard.py --self-test
agy plugin validate .
claude plugin validate .
```

MIT license.
