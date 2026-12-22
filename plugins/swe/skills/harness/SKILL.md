---
name: harness
description: "Use when setting up, auditing or tightening a repository's agentic feedback loop and verification harness, or compounding lessons from recurring review findings or escaped bugs into permanent repo guardrails: 'set up the verification harness', 'configure .swe.json', 'add fast local checks', 'set up worktrees for parallel agents', 'make this constraint checked automatically', 'how do we stop agents making this mistake again', 'harden the repo after that bug'. Sets up `.swe.json` (solo/team mode, ownership tier, fast checks, post-edit lint/typecheck backpressure), executable architectural fitness checks for PRD constraints (`C-n`) and ADR detectors, `.worktreeinclude` for isolated worktrees, and compound guardrails from past failures. Not for writing product features (`building` or `pair-programming`) or reproducing a single bug (`bug`)."
---
# Harness

A reliable agentic loop relies on deterministic repo backpressure, not longer prompts. This skill inspects or sets up the repository's local feedback harness and compounds recurring mistakes into permanent automated checks.

## Audit the repo

Inspect the repository's build files, CI config (`.github/workflows/`, `.gitlab-ci.yml`, `Makefile`, `package.json`, `pyproject.toml`), executable `./check`, `.claude/settings.json` and `.claude/hooks/`, `.swe.json`, `CLAUDE.md`, `.worktreeinclude`, and test layout. Report what exists vs. what is missing in one short table.

* **Respect stack templates and existing repo-local hooks:** on a greenfield project where an installed stack template skill applies (such as `python-template`), defer project scaffolding there instead of reinventing language tooling. When `.claude/settings.json` already defines repo-local `PostToolUse` or `SubagentStop` hooks (and `./check`), `swe`'s hooks automatically defer to them—do not duplicate them in `.swe.json`.

## Set up or tighten the harness

Propose only the pieces this repository needs and apply them on the person's yes:

1. **Repo config (`.swe.json`, or a `## swe` block in `CLAUDE.md`):**
   ```json
   {
     "mode": "solo | team",
     "ownership": "owned | disposable",
     "adr_dir": "docs/adr",
     "fast_check_cmd": "<types + lint + fast checks in seconds; auto-detected if executable ./check exists>",
     "post_edit_cmd": "<single-file lint/format/typecheck using {file}; omit when .claude/settings.json defines PostToolUse>",
     "ci_check_cmd": "<local CI-parity command, such as ./check --full>",
     "mutation_cmd": "<optional diff-scoped mutation test command>"
   }
   ```
   Omit fields that don't apply. `post_edit_cmd` must finish in under a few seconds so editing stays snappy.
2. **Executable constraints and detectors:** turn prose PRD constraints (`C-n`) and ADR `Detector` lines into automated checks—import/layering rules (`import-linter`, `dependency-cruiser`, ESLint/Ruff rules), schema or DB constraints, fail-fast startup config checks, or headless browser smoke checks for web UIs.
3. **Parallel worktree readiness:** if parallel `code-writer` agents need gitignored local files (such as `.env.test` or local test fixtures), create or update `.worktreeinclude`, verify tests bind ephemeral ports (`:0`) and isolate DB/temp state, and add `.claude/worktrees/` to `.git/info/exclude`.
4. **Local test doubles:** where tests hit external APIs, wire sanitized recorded traces/failure fixtures (for example from a `spike`) into a deterministic local fake so inner loops run offline at full speed.

## Compound a lesson

When `code-reviewer`, `test-reviewer`, CI, or a `bug` escape analysis exposes a repeatable failure class:

1. **Pick the tightest permanent layer** (cheapest automatic prevention first):
   * **Compiler / type / schema constraint** (makes the bug unrepresentable).
   * **Lint / architectural fitness rule** (fails in `post_edit_cmd` or CI).
   * **Test fixture / Digital Twin edge case / regression test** (catches the behaviour in `fast_check_cmd`).
   * **One-line rule in `CLAUDE.md`** (last resort, only when no mechanical check can express it).
2. **Verify the guardrail fails on the bad pattern** and passes on the fixed repo before finishing.
3. **Keep it minimal:** add one focused rule per recurring failure class—never turn `CLAUDE.md` into an encyclopedia.
