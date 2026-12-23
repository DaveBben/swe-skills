---
name: harness
description: >-
  Use when setting up, auditing, or tightening a repository's verification harness—
  linters, formatters, typechecks, a fast ./check script, git pre-push/CI gates,
  browser smoke checks, or opt-in Stop hooks (Python, TypeScript, Rust, Java,
  Swift, C, or other stacks)—or when turning a recurring bug or review finding
  into a permanent automated check. Not for scoping requirements (use align) or
  implementing product features.
---

# Harness

Reliable agent loops come from fast, deterministic repository checks—not longer prompts. Start with a lean **Day-1 baseline** that finishes in seconds, and layer on heavier checks only as the codebase earns them.

## 1. Audit the repository and load one language pack

Inspect build, test, and CI files (`pyproject.toml`, `package.json`, `Cargo.toml`, `build.gradle*`, `pom.xml`, `Package.swift`, `CMakeLists.txt`, `Makefile`, `.github/workflows/`, `./check`). Summarize what exists vs. what is missing in one short table.

Load **only** the reference matching the repository (for other stacks, apply the same two-tier pattern directly with that ecosystem's standard formatter, linter, compiler/typechecker, and test runner):

* **Python:** [references/python.md](references/python.md) *(includes optional hardening assets under `assets/python/`)*
* **TypeScript:** [references/typescript.md](references/typescript.md)
* **Rust:** [references/rust.md](references/rust.md)
* **Java:** [references/java.md](references/java.md)
* **Swift:** [references/swift.md](references/swift.md)
* **C:** [references/c.md](references/c.md)

Read [references/verification.md](references/verification.md) when designing test layers, fixtures, or local fakes.

## 2. Set up or tighten the harness in two tiers

Propose only the tier and pieces this repository actually needs, then apply on approval:

### Tier 1: Day-1 baseline (every new or active repo)
Keep `./check` fast (**under ~10 s**) so the agent runs it after every small step:
1. **Format + lint:** one fast formatter/linter (`ruff`, `biome`, `rustfmt`/`clippy`, etc.) banning lint/type suppressions and skipped tests.
2. **Strict types / compiler checks:** strict mode without fighting framework libraries.
3. **Deterministic tests:** randomized/isolated unit & integration tests with outbound network blocked and local fakes mirroring real error shapes.
4. **Unified `./check` script + universal completion gate:** `./check` runs format check, lint, typecheck, and fast tests, stopping on first failure. Wire `./check` into git **`pre-push`** and CI so every coding harness enforces the same deterministic gate without per-turn friction.

### Tier 2: Hardening (add when earned—mature apps, shared libs, or recurring bugs)
Only add a check here once the repo has real code, real users, or a bug class worth preventing mechanically:
1. **Web UI browser checks (`./check --ui`):** Playwright smoke/E2E pass asserting visible state, desktop + mobile viewports, and zero console/network errors. Keep it out of the fast inner-loop `./check`; run it per UI slice and in CI.
2. **Structural & hygiene gates:** architectural import boundaries (`import-linter`, `dependency-cruiser`, ArchUnit, workspace crates/targets), dead-code/unused-dep checks (`vulture`, `deptry`, `knip`, `cargo-machete`), custom Semgrep rules, or DB/schema constraints.
3. **Pre-ship checks (`./check --full`):** secret scanning (`gitleaks`), dependency audit, repeated flake checks on changed tests, sanitizers/fuzzers, and diff-scoped mutation testing where supported. Respects `CHECK_BASE=<branch>` (default `main`).
4. **Opt-in Stop hook (unattended autonomous runs only):** do not enable turn-end Stop hooks by default during interactive coding or pairing—they interrupt Q&A, design chats, and deliberate red-test pauses. Only add a repo-local Stop hook when explicitly requested for hands-off runs, and enforce three guards:
   * Skip unless tracked code files changed since the last passing check.
   * Guard against infinite retry loops (`stop_hook_active` in Claude Code/Codex, `continuationActive` and `terminationReason == "NO_TOOL_CALL"` in Antigravity, or a retry cap in Pi's `agent_before_settle`).
   * Run only the fast `<10 s` `./check` (never `--ui` or `--full`).
5. **Brownfield repos:** enable Tier 1 checks progressively—lock new/touched modules to strictness and ratchet coverage upward instead of scattering ignore comments. Verify `./check` passes before finishing.

## 3. Compound a lesson into a permanent guardrail

When a bug escape or review exposes a repeatable failure class:

1. **Pick the cheapest automatic layer first:**
   * **Type, compiler, or DB/schema constraint** — makes the bug unrepresentable.
   * **Lint, Semgrep, or architectural import rule** — fails automatically in `./check`.
   * **Regression test or recorded-fake edge case** — fails in `./check`.
   * **One-line rule in `AGENTS.md` / `CLAUDE.md`** — last resort, only when no mechanical check can express it.
2. **Prove the guardrail works:** verify it fails on the bad pattern and passes on the fixed repo.
3. **Keep rules lean:** one focused check per failure class; never bloat prompt files.
