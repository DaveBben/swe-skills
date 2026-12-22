# swe-skills

A Claude Code plugin (`swe`) for building software at agentic speed while keeping code ownership with you—solo or on a team.

## Install

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

Start a new session or run `/reload-plugins`.

**Not sure what to run?** Just describe what you want in plain English—or type `/swe:start` (optionally `/swe:start <your goal>`) and Claude will inspect the repo and route you to the right step.

---

## Quick reference: what to run, inputs, outputs

| What you want | Run / say | Inputs you give | Outputs you get |
|---|---|---|---|
| **Route from anywhere** | `/swe:start [goal]` | Optional goal or blank | Repo status + recommended next skill (hands off on yes) |
| **Scope a new multi-journey/team product** | `/swe:prd` or *"write a PRD for X"* | Problem, users, constraints, goals | `docs/prd/<slug>.md` with `R-n` requirements, `C-n` constraints, success measures |
| **Scope a feature or small app** | `/swe:story` or *"let's scope X"* | Idea, ticket, or PRD | Thin vertical slice with executable `AC-n` scenarios (inline for solo; tracker issue for teams) |
| **Design the approach** | `/swe:talk-it-through` or *"poke holes in my design"* | Your rough approach + story/goal | Stress-tested design, top-3 assumption defense, ADRs for hard-to-undo choices, ephemeral design note (or async team RFC) |
| **Record a hard-to-undo decision** | `/swe:adr` or *"record why we chose X over Y"* | Choice + your rationale/trade-off | `<adr_dir>/<name>.md` with your reasons + executable `Detector` check |
| **Set up language checks / compound a lesson** | `/swe:harness` or *"set up the repo harness"* | New or existing repo (Python, TypeScript, Rust, Java, Swift, C) or recurring bug/review lesson | `./check` (`--full`), language linters/types/architecture checks (incl. Python `.semgrep/` & `conftest.py`), `.swe.json`, `.worktreeinclude` |
| **Build together & own risky seams** | `/swe:pair-programming <issue or path>` | Story, PRD, or change goal | Fast autonomous loops on plumbing + human-generated invariants/logic on tight seams, live check, stakes-gated review, branch/PR |
| **Build fast / mostly hands-off** | `/swe:building <issue, path, or request>` | Story, doc, or plain request | Confirmed `AC-n`, parallel/single-part build, CI-parity checks, `code-reviewer` + `test-reviewer`, pre-PR **Decision Map** (owned code), verified branch or PR with **Proof & evidence** |
| **Reproduce, fix, or file a bug** | `/swe:bug` or *"fix/file bug: X"* | Symptom, repro clue, or backlog | Deterministic failing repro → immediate fix + harness guardrail (solo/now) OR structured bug ticket/triage (team/later) |
| **Test an unknown or mock a UI** | `/swe:spike` or *"try whether X works"* | Question + pass/fail bar (or UI flow) | Measured answer in scratch dir (never merged); sanitized third-party API traces saved for recorded local fakes |
| **Review any branch/PR or peer comments** | *"review this PR"* / *"help respond to these review comments"* | Branch/PR (spec optional) | `code-reviewer` + `test-reviewer` findings proven against code/tests, or accept/push-back guidance for teammate comments |

---

## What the flow looks like

### 1. Greenfield project (new repo)

**Small or solo app** (skip the PRD):
1. **Story #1 (walking skeleton) + harness:** run `/swe:story` → confirm 2–4 inline scenarios for the thinnest end-to-end vertical slice (plus a throwaway clickable UI mock via `/swe:spike` first if building a new UI), and run `/swe:harness` to set up your language's `./check`, linters, types, and `.swe.json` from commit 1. Leave later features as one-line draft titles.
2. **Design (if needed):** run `/swe:talk-it-through` when there are real architectural seams (records key choices as ADRs).
3. **Build Story #1:** run `/swe:pair-programming` on owned code (or `/swe:building` from Story #1 on a disposable app) → **try the live app**, revise your draft titles, then ship repeatable later slices fast via `/swe:building`.

**Multi-journey or team product:**
1. Run `/swe:prd` → outputs `docs/prd/<slug>.md` (validated by a read-only `explorer` fresh-reader check).
2. Run `/swe:story` → splits `R-n` into ordered slices, detailing only Story #1 in the issue tracker and leaving the rest as draft tickets.
3. Run `/swe:talk-it-through` → stress-tests the architecture, records ADRs, and optionally emits an **Async team RFC** for teammate review.
4. Build Story #1 walking skeleton + `/swe:harness`, verify live, then iterate story by story (`pair-programming` for novel/risky seams, `building` for slices inside established rails).

### 2. Brownfield feature (existing repo)

Pick the entry point that matches how clear the work is:

* **Fuzzy idea ("I want customers to export invoices"):**
  `story` (agree executable `AC-n` scenarios) → `talk-it-through` (if non-trivial seams or schema/API choices) → `pair-programming` or `building`.
* **Clear feature on risky or core owned code (auth, billing, concurrency, migrations):**
  `talk-it-through` (optional) → `pair-programming` (you generate the key invariants/test cases/core logic; Claude runs fast autonomous loops on boilerplate) → try live → `code-reviewer` + `test-reviewer`.
* **Clear feature inside established patterns:**
  `building` → pauses once to confirm inferred `AC-n` (if bare request) → builds in a single-part fast lane or parallel worktrees → runs local CI-parity checks + integrated `code-reviewer` & `test-reviewer` → pauses at a **Decision Map** so you inspect deciding lines and defend/override trade-offs → stops at a clean local branch (solo) or opens a PR with **Proof & evidence** (team).
* **Side paths anytime:** hit a bug → `bug` (single-loop reproduce → fix → harden harness); hit an unknown → `spike` (5-minute local check or framed spike); reviewing a teammate's PR or answering review comments → ask `code-reviewer` + `test-reviewer` directly (no story required).

### 3. Solo vs. Teams

Drop a tiny `.swe.json` at the repo root (via `/swe:harness`)—or let Claude infer it—and every skill adapts automatically:

| Dimension | Solo (`"mode": "solo"`) | Team (`"mode": "team"`) |
|---|---|---|
| **Product / Story scoping** | Skip PRD on small apps; inline 2–4 scenarios in chat (zero ticket filing) | Full PRD when multi-journey; tracked issues with `Agreed:` sign-off and `story-reviewer` |
| **Design notes** | Ephemeral inline or `/tmp` summary (no committed `docs/designs/` clutter) | Ephemeral issue/PR summary or **Async team RFC** with named decision owners |
| **ADRs** | Recorded only for genuinely hard-to-undo choices; executable `Detector` | Same, committed before worktree builds so teammates and subagents see them |
| **Building output** | Stops at a verified local branch/commit (no forced self-PR or CI polling) | Linked PR with **Proof & evidence** bundle, deciding-line pointers, and stacked PR option for builds >600–800 lines |
| **Reviews & Bugs** | Stakes-gated reviews; single-loop `bug` reproduce → fix → harden | Dual `code-reviewer` + `test-reviewer` (also reviews teammate PRs & peer comments); structured bug reports & triage |
| **Ownership (`"ownership"`)** | `"owned"` pauses at Decision Map before finish; `"disposable"` runs fully hands-off from Story #1 | Defaults to `"owned"` so every PR author can defend every trade-off in peer review |

---

## Optional repo config (`.swe.json`)

Created by `/swe:harness` (or place a `## swe` bullet list in `CLAUDE.md`). Every field is optional:

```json
{
  "mode": "solo",
  "ownership": "owned",
  "adr_dir": "docs/adr",
  "fast_check_cmd": "./check",
  "ci_check_cmd": "./check --full",
  "post_edit": {
    "*.py": "ruff check --fix --ignore F401 {file} && ruff format {file} && ruff check --ignore F401 {file}",
    "pyproject.toml": "uv lock --check"
  },
  "mutation_cmd": "uv run mutmut run",
  "stop_check": false,
  "second_review": "agy",
  "pr_diff_cap": 400
}
```

* An executable `./check` at the repo root is auto-detected for `fast_check_cmd` (`./check`) and `ci_check_cmd` (`./check --full` when supported).
* `stop_check` defaults to `false` (opt-in turn-end gating so deliberate red-test pauses while pairing aren't blocked). `second_review` defaults to `"agy"` when installed on `PATH` (set `"off"` or `GATE_REVIEW=off` to disable).
* If a repo already defines its own repo-local hooks in `.claude/settings.json`, `swe` automatically defers to them so checks never run twice.

---

## What runs automatically in the background

* **Session & subagent hooks (`SessionStart`, `SubagentStart`):** load the routing table, `.swe.json`, auto-detected active ADRs (`docs/adr`, `doc/adr`, `docs/decisions`, `adr`), and shared reference paths into both your session and launched subagents.
* **Safety guard (`PreToolUse` — `guard.py`):** parses commands through shell wrappers (`env`, `bash -c`, `eval`, `xargs`, `find -exec`, `uv run`) to enforce read-only agents, block `.env` secrets, blanket `git add -A/.`, force-pushes to `main`, `--no-verify`/`SKIP=`/`core.hooksPath` hook bypasses, destructive infra commands, `pip install` in `uv` repos, and `uv add` PyPI slopsquatting.
* **PR & turn-end gates (`PreToolUse` PR, opt-in `Stop`, `SubagentStop` — `gate.py`, `subagent_stop.py`):** SHA-1 tree-state cached `./check` runs with flaky-test detection, clean worktree & probe-worktree verification, PR diff-size and multi-language check-suppression warnings, surviving-mutant reporting, and optional once-per-branch cross-model review (`agy`).
* **Post-edit backpressure (`PostToolUse` — `post_edit_check.py`):** runs matching `.swe.json` `post_edit` glob rules (or `post_edit_cmd`) on edited repo files.
* **Bounded agents (`maxTurns` set on all 6):** `explorer` (fact lookups + Ownership Map mode), `spike-runner`, `story-reviewer`, `code-writer` (green bisect-safe commits + 3-attempt stuck-loop breaker), `code-reviewer`, and `test-reviewer` (post-failure state focus + diff-scoped mutation testing).
* **Voice:** run `/voice` (or `/voice tap`) in Claude Code to talk through designs hands-free.

---

## Evidence & project hygiene

Freeze a project on one plugin version until it finishes so workflow effects stay clear. The empirical studies behind this design (why same-agent test-first beat a separate test-writer, why separate `test-reviewer` found 85% vs. 68% of seeded faults, why held-back unit tests caught 0/57, and why concise prompts matched verbose ones) live in [experiments/](experiments/); retired skills live in [archive/](archive/).

MIT license.
