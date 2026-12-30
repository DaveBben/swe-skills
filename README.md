# swe-skills

A minimal, tool-agnostic methodology and toolkit for agentic software engineering: **one lightweight two-loop methodology, 3 earned skills, 2 independent reviewers, and 1 lean safety hook.**

Works with Claude Code, Antigravity, Codex, Pi, OpenCode, DeepSeek Harness, Cursor, or any coding agent that reads markdown files and runs shell commands.

---

## The methodology

Keep this in plain English—copy the two loops and working rules below into a project's `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`, and reach for skills or agents only where plain prompts reliably fall short.

Agentic work runs as **two loops**: a fast loop per thin slice, and a compounding loop per repository.

### Per-slice loop

#### 1. Align and define "done"
Agree on the problem, why it matters, **one thin vertical slice**, and **checkable acceptance criteria** before writing code.
* Write "done" in a form something can verify—executable `Given / When / Then` scenarios with concrete examples, a test table, short multi-step traces, or golden outputs. An agent cannot verify its work against a vague goal.
* Grill decision boundaries inside each rule upfront—exact matching (case, spaces, punctuation), zero-item empty states, tie-breaking order, what happens after a reset/retry, time anchors, max waits/fallbacks, preserved-state scope on Back/refresh, and what is out of scope.
* If an unknown blocks alignment (API behavior, feasibility, or a new UI flow), run a quick throwaway **spike** first—keep the answer, discard the code, and return to grilling the remaining criteria.
* Resolve all open questions that could change a scenario before moving to design or coding.
* Before agreeing, judge 2–3 real cases yourself, including a borderline one, without seeing the agent's answer first. Saying "yes" to a recommendation is easy to do without picturing the result. Your answers become the story's examples, and then its tests.
* Load [`skills/align/SKILL.md`](skills/align/SKILL.md) to interview in rounds, map and slice vertically, grill boundaries, judge real cases, and run a two-products check.

#### 2. Design
Start with your rough approach (even a few lines) and have the agent critique it rather than author the whole design, so the architecture stays yours to debug and evolve.
* Have the agent push back on concrete risks to `AC-n` and bring you the 2–3 choices that are yours: ones that reach outside the repo, would be wrong without anyone noticing, turn on taste or context it can't see, or will have other things built on them (data model, interfaces, external contracts)—even when they are cheap to change today. It should say plainly when the approach holds.
* Keep the plan brief (a few bullets in chat or the PR description); only save a durable note for choices that later work will build on.

#### 3. Execute in small committed portions
Build one small behavioral portion at a time—either pairing interactively or in tight red-green loops—so you always understand and trust the code.
* **Pair by default on code you own:** load [`skills/pairing/SKILL.md`](skills/pairing/SKILL.md) to walk through ordered portions, settle choices before each portion, update the story when rules settle, save every check as a test, and **commit each green portion to a branch before moving to the next**.
* **Write honest failing tests first:** load [`skills/writing-failing-tests/SKILL.md`](skills/writing-failing-tests/SKILL.md) to protect real wiring, production defaults, non-zero state transitions, rendered UI navigation, overlapping concurrency, and crash-mid-write atomicity—and verify every test fails on its rule assertion before implementing.
* **Keep context clean:** start a fresh session (`/clear`) for each slice—and between align/design and coding when context gets long—so stale logs don't degrade execution.
* **Checkpoint and reset on loops:** if 2–3 fix attempts loop on the same failure, `git reset` to the last green commit and rethink fresh instead of layering patches on broken code.
* **Rule:** a portion is not done until `./check` passes.

#### 4. Verify independently
*"The agent says it works" isn't evidence.* Escalate verification in order:
1. **Fast deterministic checks (`./check`):** format, lint, strict types, and unit/integration tests—keep it fast (<10 s) so you run it constantly.
2. **Browser and live check (UI or user-facing changes):** exercise the running app in a rendered browser (checking visible state, desktop + mobile viewports, and zero console/network errors), then try it live on your own device before picking the next slice.
3. **Fresh-context reviews, once, when opening a merge request:** run [`agents/code-reviewer.md`](agents/code-reviewer.md) on the code and [`agents/test-reviewer.md`](agents/test-reviewer.md) on its tests, together and each in its own fresh context. Give them the story and the branch, never the conversation, so they judge the work by its acceptance criteria. They also trace callers, downstream services, and data contracts, because many bugs aren't visible in the diff. The code reviewer also flags any new branch, validation, or abstraction that no criterion or real input needs. They are slow, so don't run them on single portions, and skip them for trivial changes. If the repo has a second-model review, it runs at this point too.

### Per-repo loop (build once, improve as you go)

#### Set up the repository harness
Harness engineering belongs with the repository and its language stack—use a dedicated language template/harness skill (such as `python-template` / `python-harness` for Python, or an equivalent skill for your stack) rather than generic cross-language boilerplate. Give every repo a fast `<10 s` Day-1 `./check` (format, lint, strict types, deterministic tests), wire git `pre-push` and CI gates (plus second-model branch review where supported), and add heavier checks as the codebase earns them.

#### Ship, observe, and improve
When something fails in review, live use, or production:
1. Fix the output.
2. Compound the lesson into the cheapest permanent repo guardrail so it does not recur—**type/schema constraint → lint/static check → regression test → one-line prose rule** as a last resort.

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
* A `code-reviewer` with a separate `test-reviewer` beside it found 85% of planted test faults, against 68% for one reviewer doing both jobs ([Experiment 2](experiments/02-separate-test-reviewer/RESULTS.md)).
* Separate test-writers and hidden tests underperformed or caught 0/57 ([Experiment 1](experiments/01-separate-test-writer/RESULTS.md), [Experiment 3](experiments/03-held-back-tests/RESULTS.md)).

## The toolkit

Only the pieces that earn their keep:

| Piece | Path | Role |
|---|---|---|
| **Skill 1: Align** | [skills/align/SKILL.md](skills/align/SKILL.md) | Interview in rounds, map & slice vertically, grill decision boundaries & failure cases, and verify scenarios with a two-products check |
| **Skill 2: Pairing** | [skills/pairing/SKILL.md](skills/pairing/SKILL.md) | Build together one small behavioral portion at a time, settling choices and committing each green portion to a branch before moving on |
| **Skill 3: Writing failing tests** | [skills/writing-failing-tests/SKILL.md](skills/writing-failing-tests/SKILL.md) | Write honest red-first tests that protect wiring, defaults, non-zero state transitions, UI navigation, concurrency, and atomicity |
| **Agent: Code reviewer** | [agents/code-reviewer.md](agents/code-reviewer.md) | Fresh-context, read-only review of the code for bugs, security holes, broken callers, missed criteria, and excess code, before a merge request |
| **Agent: Test reviewer** | [agents/test-reviewer.md](agents/test-reviewer.md) | Fresh-context, read-only audit of whether tests actually fail on wrong builds, before a merge request |
| **Hook: Safety guard** | [hooks/guard.py](hooks/guard.py) | Optional workflow rail blocking force-push to `main`, `git add -A/.`, `--no-verify`, secret edits, and destructive infra commands (with thin shims for Pi and OpenCode) |

---

## Quick setup

The canonical `skills/`, `agents/`, and `hooks/guard.py` live at the repo root with thin harness manifests and shims beside them, so one repository installs cleanly across harnesses with zero duplicated rules.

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
  Then start a new session or run `/reload-plugins`. Installs `swe:align`, `swe:pairing`, `swe:writing-failing-tests`, `swe:code-reviewer`, `swe:test-reviewer`, and the `guard.py` `PreToolUse` hook automatically.
* **Antigravity (plugin install):**
  ```bash
  git clone https://github.com/DaveBben/swe-skills.git
  agy plugin install ./swe-skills
  ```
  *(Or symlink the cloned repo into `~/.gemini/config/plugins/swe` or `.agents/plugins/swe`.)* Installs `align`, `pairing`, `writing-failing-tests`, `code-reviewer`, `test-reviewer`, and the `guard.py` `PreToolUse` hook automatically.
* **Codex (plugin / skills + hook):**
  Includes `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`, plus standard root `skills/`. Install skills with `npx skills add DaveBben/swe-skills` (or `npx codex-marketplace add DaveBben/swe-skills --plugins`), and optionally merge [hooks/examples/codex-hooks.json](hooks/examples/codex-hooks.json) into `~/.codex/hooks.json` (or `.codex/hooks.json`). Run `agents/code-reviewer.md` and `agents/test-reviewer.md` in fresh subagents or sessions before a merge request.
* **Pi (package install):**
  ```bash
  pi install git:github.com/DaveBben/swe-skills
  ```
  *(Or local: `pi install /path/to/swe-skills`.)* Reads `package.json` (`"pi"`), loading `/skill:align`, `/skill:pairing`, `/skill:writing-failing-tests`, `/code-reviewer`, `/test-reviewer`, and the [hooks/pi-guard.ts](hooks/pi-guard.ts) `tool_call` extension delegating to `hooks/guard.py`.
* **OpenCode:**
  ```bash
  npx skills add DaveBben/swe-skills
  mkdir -p ~/.config/opencode/agents ~/.config/opencode/plugins
  ln -s /path/to/swe-skills/agents/code-reviewer.md ~/.config/opencode/agents/code-reviewer.md
  ln -s /path/to/swe-skills/agents/test-reviewer.md ~/.config/opencode/agents/test-reviewer.md
  ln -s /path/to/swe-skills/hooks/opencode-guard.ts ~/.config/opencode/plugins/swe-guard.ts
  ```
  *(Or install inside a project under `.agents/skills/`, `.opencode/agents/`, and `.opencode/plugins/`.)* `hooks/opencode-guard.ts` resolves symlinks back to `hooks/guard.py` and blocks unsafe `bash`/`edit`/`write` calls via `tool.execute.before`.
* **DeepSeek Harness (`dsh`):**
  Reads `AGENTS.md` and standard `.agents/skills/` (`npx skills add DaveBben/swe-skills`, or symlink `skills/*` into `.agents/skills/`). To enable `guard.py`, mount DeepSeek Harness's Claude Code hooks bridge against `.claude-plugin/hooks.json` using [hooks/examples/dsh-cordis-patch.yml](hooks/examples/dsh-cordis-patch.yml). Run `agents/code-reviewer.md` and `agents/test-reviewer.md` in fresh subagents or sessions before a merge request.
* **Cursor and other Agent Skills harnesses:**
  ```bash
  npx skills add DaveBben/swe-skills
  ```
  *(Or symlink `skills/align`, `skills/pairing`, and `skills/writing-failing-tests` into `.agents/skills/` or `~/.agents/skills/`.)*

### 2. Copy the methodology (all harnesses)
Copy the methodology section above into your project's `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md` (or your global agent instructions). It is kept opt-in so installing the plugin never bloats sessions that don't need it.

### 3. Standalone safety guard hook (optional, without plugin install)
`hooks/guard.py` auto-detects Claude Code/Codex (`tool_name`) and Antigravity (`toolCall`) JSON schemas—and works as a standalone CLI—with zero per-repo config. Treat it as a convenience workflow rail, not a security boundary; pair it with OS sandboxing and native tool permissions for real isolation.

* **Claude Code:** merge [hooks/examples/claude-settings.json](hooks/examples/claude-settings.json) into `~/.claude/settings.json` (or `.claude/settings.json`), replacing `/path/to/swe-skills`.
* **Antigravity:** copy [hooks/examples/antigravity-hooks.json](hooks/examples/antigravity-hooks.json) into `~/.gemini/config/hooks.json` (or `.agents/hooks.json`), replacing `/path/to/swe-skills`. *(Note: Antigravity's `PreToolUse` payload does not include `agent_type`, so role-scoped read-only checks only apply in Claude Code and CLI `--role`.)*
* **Codex:** merge [hooks/examples/codex-hooks.json](hooks/examples/codex-hooks.json) into `~/.codex/hooks.json` (or `.codex/hooks.json`), replacing `/path/to/swe-skills`.
* **DeepSeek Harness (`dsh`):** merge [hooks/examples/dsh-cordis-patch.yml](hooks/examples/dsh-cordis-patch.yml) into your `dsh` profile patch, replacing `/path/to/swe-skills`.

---

## Testing this repo

```bash
python3 hooks/guard.py --self-test
agy plugin validate .
claude plugin validate .
```

MIT license.
