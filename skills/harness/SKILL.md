---
name: harness
description: >-
  Use when setting up, auditing, or tightening a repository's verification harness—
  linters, formatters, typechecks, a fast ./check script, optional post-edit checks,
  or CI feedback loops (Python, TypeScript, Rust, Java, Swift, C, or other stacks)—
  or when turning a recurring bug or review finding into a permanent automated check.
  Not for scoping requirements (use align) or implementing product features.
---

# Harness

Reliable agent loops come from fast, deterministic repository checks—not longer prompts. Use this skill to bootstrap a repo's `./check` gate before iterating on features, tighten an existing repo's verification stack, or compound a recurring failure into a permanent automated check.

## 1. Audit the repository and load one language pack

Inspect build, test, and CI files (`pyproject.toml`, `package.json`, `Cargo.toml`, `build.gradle*`, `pom.xml`, `Package.swift`, `CMakeLists.txt`, `Makefile`, `.github/workflows/`, `./check`). Summarize what exists vs. what is missing in one short table.

Load **only** the language reference pack matching the repository:

* **Python:** [references/python.md](references/python.md) *(includes reusable `./check`, `conftest.py`, and 13 `.semgrep/` rules under `assets/python/`)*
* **TypeScript:** [references/typescript.md](references/typescript.md)
* **Rust:** [references/rust.md](references/rust.md)
* **Java:** [references/java.md](references/java.md)
* **Swift:** [references/swift.md](references/swift.md)
* **C:** [references/c.md](references/c.md)

Read [references/verification.md](references/verification.md) when designing test layers, fixtures, or local fakes.

## 2. Set up or tighten the harness

Propose only the pieces this repository actually needs, then apply on approval:

1. **Unified `./check` script:**
   * `./check` — fast local gate (format check, lint, strict types/compiler warnings, architectural boundary checks, unit/integration tests, and a rendered-browser smoke check on web UIs). Finishes in seconds.
   * `./check --full` — runs `./check` plus slower pre-ship checks (secret scan via `gitleaks`, dependency audit, repeated flake check, and diff-scoped mutation testing where supported). Respects `CHECK_BASE=<branch>` (default `main`).
2. **Optional single-file post-edit feedback (`./.post-edit`):**
   * If you use `hooks/post_edit_check.py`, common formatters/linters (`ruff`, `biome`, `rustfmt`, `gofmt`, `uv lock`) are auto-detected with zero config.
   * Only add an executable `./.post-edit <file>` script at the repo root when you want custom ~1–2 s single-file auto-fix/lint commands. Leave full builds and test suites to `./check`.
3. **Executable constraints and offline fakes:**
   * Encode core invariants mechanically (DB unique constraints, strict types, lint/import rules, fail-fast startup checks) instead of prose reminders.
   * Keep inner loops offline and deterministic: wire external APIs to recorded local fakes that mirror real error shapes.
4. **Brownfield repos:**
   * Enable checks progressively—lock new/touched modules to strictness and ratchet coverage upward instead of scattering ignore comments. Verify `./check` passes before finishing.

## 3. Compound a lesson into a permanent guardrail

When a bug escape or test review exposes a repeatable failure class:

1. **Pick the cheapest automatic layer first:**
   * **Type, compiler, or DB/schema constraint** — makes the bug unrepresentable.
   * **Lint, Semgrep, or architectural import rule** — fails automatically in `./check`.
   * **Regression test or recorded-fake edge case** — fails in `./check`.
   * **One-line rule in `AGENTS.md` / `CLAUDE.md`** — last resort, only when no mechanical check can express it.
2. **Prove the guardrail works:** verify it fails on the bad pattern and passes on the fixed repo.
3. **Keep rules lean:** one focused check per failure class; never bloat prompt files.
