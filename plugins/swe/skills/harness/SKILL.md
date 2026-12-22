---
name: harness
description: "Use when setting up, auditing, or tightening a repository's verification harness, linters, formatters, typechecks, `./check` script, `.swe.json`, or CI feedback loop—for a new or existing repo (Python, TypeScript, Rust, Java, Swift, C, or other stacks)—or when compounding recurring review findings or escaped bugs into permanent repo guardrails ('set up the verification harness', 'set up linters and checks for this Python/Rust/Java/Swift/C/TS project', 'scaffold a new Python project', 'configure .swe.json', 'add fast local checks', 'set up worktrees for parallel agents', 'make this constraint checked automatically', 'how do we stop agents making this mistake again', 'harden the repo after that bug'). Not for building product features (`building` or `pair-programming`) or reproducing a single bug (`bug`)."
---
# Harness

Reliable agent loops come from fast, deterministic repository checks—not longer prompts. Use this skill to bootstrap a new project's quality gates, harden an existing repository's verification harness, or turn a recurring mistake into a permanent automated check.

## 1. Audit the repository and load the matching language pack

Inspect build and CI files (`.github/workflows/`, `.gitlab-ci.yml`, `pyproject.toml`, `package.json`, `Cargo.toml`, `build.gradle*`, `pom.xml`, `Package.swift`, `CMakeLists.txt`, `Makefile`), executable `./check`, `.swe.json`, `.pre-commit-config.yaml`, `CLAUDE.md`, `.worktreeinclude`, and test layout. Summarize what exists vs. what is missing in one short table.

Load **only** the language reference pack(s) matching the repository:

* **Python:** [references/python.md](references/python.md) *(includes reusable `./check`, `conftest.py`, and 13 `.semgrep/` rules under `assets/python/`)*
* **TypeScript:** [references/typescript.md](references/typescript.md)
* **Rust:** [references/rust.md](references/rust.md)
* **Java:** [references/java.md](references/java.md)
* **Swift:** [references/swift.md](references/swift.md)
* **C:** [references/c.md](references/c.md)

**Do not copy Claude Code hook scripts into target repositories:** `swe`'s plugin hooks (`guard.py`, `gate.py`, `post_edit_check.py`, `subagent_stop.py`) already run globally across repos and read `./check` and `.swe.json`. If a repo already has its own repo-local `.claude/settings.json` hooks, `swe` automatically defers to them.

## 2. Set up or tighten the harness

Propose only the pieces this repository needs and apply them on the person's yes:

1. **Unified `./check` script:**
   * `./check` — fast local gate (format check, lint, strict types/compiler warnings, architectural boundary checks, dead code/unused deps, and unit/component tests). Finishes in seconds.
   * `./check --full` — runs `./check` plus slower pre-PR checks (dependency vulnerability audit, secret scan via `gitleaks`, repeated changed-test flake detection under load, and diff-scoped mutation testing where supported). Respects `CHECK_BASE=<branch>` (default `main`).
2. **Repo config (`.swe.json`, or a `## swe` bullet list in `CLAUDE.md`):**
   ```json
   {
     "mode": "solo | team",
     "ownership": "owned | disposable",
     "adr_dir": "docs/adr",
     "fast_check_cmd": "./check",
     "ci_check_cmd": "./check --full",
     "post_edit": {
       "*.ext": "<single-file auto-fix/lint check using {file}; finishes in ~1-2s>"
     },
     "mutation_cmd": "<optional diff-scoped mutation command>",
     "stop_check": false,
     "second_review": "agy",
     "pr_diff_cap": 400
   }
   ```
   Omit fields that use defaults: an executable `./check` auto-populates `fast_check_cmd` and `ci_check_cmd`; `stop_check` defaults to `false` (enable when you want turn-end blocking); `second_review` defaults to `"agy"` when installed (set `"off"` to disable); `pr_diff_cap` defaults to `400` (`0` disables the diff-size prompt). Keep `post_edit` commands single-file and fast (~1–2 s); leave whole-repo builds to `./check`.
3. **Executable constraints and ADR detectors:** turn prose `C-n` constraints and ADR `Detector` lines into automated checks—layer/import contracts, custom Semgrep/lint rules, schema/DB constraints, fail-fast startup config checks, or headless browser smoke checks for web UIs.
4. **Parallel worktree readiness:** if parallel `code-writer` worktrees need gitignored local files (such as `.env.test` or fixtures), add them to `.worktreeinclude`, ensure tests bind ephemeral ports (`:0`) and isolate DB/temp state, and add `.claude/worktrees/` to `.git/info/exclude`.
5. **Recorded local fakes:** where tests talk to external APIs, wire sanitized recorded traces and failure responses (such as fixtures from a `spike`) into a deterministic local fake so inner loops run offline.
6. **Brownfield adoption:** on existing repos with legacy debt, enable checks progressively—fix clean modules or isolate legacy violations explicitly rather than adding blanket suppressions—and verify `./check` passes before finishing.

## 3. Compound a lesson into a permanent guardrail

When `code-reviewer`, `test-reviewer`, CI, or a bug escape exposes a repeatable failure class:

1. **Pick the tightest permanent layer** (cheapest automatic enforcement first):
   * **Type, compiler, or schema constraint** — makes the bug unrepresentable.
   * **Lint, Semgrep, or architectural fitness rule** — fails automatically in `post_edit` or `./check`.
   * **Regression test or recorded-fake edge case** — fails in `./check`.
   * **One-line `CLAUDE.md` rule** — last resort, only when no mechanical check can express it.
2. **Prove the guardrail works:** verify it fails on the bad pattern and passes on the fixed repo before finishing.
3. **Keep rules lean:** add one focused check per failure class; never bloat `CLAUDE.md`.
