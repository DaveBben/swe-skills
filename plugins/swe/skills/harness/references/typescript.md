# TypeScript harness

Strict TypeScript verification stack covering formatting, linting, strict compiler checks, dependency boundaries, dead-code/unused-dependency detection, deterministic tests, browser E2E checks, secret/vulnerability auditing, load-based flake detection, and diff-scoped mutation testing.

## 1. Core toolchain

Use the repo's existing package manager (`pnpm`, `npm`, or `bun`; default `pnpm` on greenfield repos with a committed lockfile):

* **Compiler (`tsconfig.json`):** strict mode with zero implicit gaps:
  ```json
  {
    "compilerOptions": {
      "strict": true,
      "noUncheckedIndexedAccess": true,
      "exactOptionalPropertyTypes": true,
      "noImplicitOverride": true,
      "noFallthroughCasesInSwitch": true,
      "noImplicitReturns": true,
      "noPropertyAccessFromIndexSignature": true,
      "verbatimModuleSyntax": true,
      "isolatedModules": true,
      "noEmit": true
    }
  }
  ```
* **Lint & format:** prefer **Biome** (`biome check`, single fast Rust binary) on greenfield repos; keep **ESLint (flat config + `typescript-eslint` strictTypeChecked)** + **Prettier** when already installed or when framework plugins (React, Next.js, Vue) require ESLint rules.
  * Ban `@ts-ignore`, `@ts-nocheck`, `any` (`noExplicitAny` / `@typescript-eslint/no-explicit-any`), floating promises (`no-floating-promises`), `console.log` in library code, and skipped tests (`noSkippedTests` / `vitest/no-disabled-tests`).
* **Architectural boundaries (`dependency-cruiser`):** define forbidden cross-layer imports and zero circular dependencies in `.dependency-cruiser.cjs`, naming each rule in plain English so failures explain the contract broken.
* **Dead code & unused deps (`knip`):** catches unused files, exports, types, and `package.json` dependencies in one fast pass.
* **Testing (`vitest`):**
  * Enable `sequence: { shuffle: true }`, strict `testTimeout` (e.g., `2000` ms for unit tests), branch coverage threshold (`thresholds: { branches: 85, lines: 90 }`, ratcheted upward), and block accidental outbound HTTP (e.g., `msw` with `onUnhandledRequest: 'error'` or `undici` MockAgent).
  * Property-based tests: `fast-check` (small `numRuns` locally, higher in CI).
  * Web UIs: **Playwright** E2E tests asserting accessible roles, visible state, desktop + mobile viewports, and zero console/page errors.
* **Mutation testing (`@stryker-mutator/core`):** run diff-scoped via `--since main` in `./check --full` (reported, not blocking).

## 2. Unified `./check` script

Place an executable `./check` at the repo root (adjusting `pnpm` to `npm`/`bun` if the repo uses those):

```bash
#!/usr/bin/env bash
#   ./check         format, lint, types, architecture, dead code, unit/component tests
#   ./check --full  ./check, plus audit, gitleaks, 20x changed-test load check, and Stryker --since
set -euo pipefail
cd "$(dirname "$0")"

mode=${1:-}
case $mode in "" | --full) ;; *) echo "usage: ./check [--full]" >&2; exit 2 ;; esac

pnpm run format:check
pnpm run lint
pnpm exec tsc --noEmit
[ -f .dependency-cruiser.cjs ] && pnpm exec depcruise src --config .dependency-cruiser.cjs
[ -f knip.json ] || [ -f knip.ts ] && pnpm exec knip
pnpm test -- --run

if [ "$mode" = --full ]; then
  pnpm audit --audit-level=high || echo "audit: vulnerabilities reported above (not gated)"

  base_ref=${CHECK_BASE:-main}
  base=$(git merge-base HEAD "$base_ref" 2>/dev/null || git merge-base HEAD "origin/$base_ref" 2>/dev/null || true)
  command -v gitleaks >/dev/null || { echo "Install gitleaks for secret scanning" >&2; exit 1; }
  if [ -n "$base" ]; then
    gitleaks git --log-opts="$base..HEAD" --redact --no-banner .
    changed=$(git diff --name-only --diff-filter=d "$base" -- '**/*.test.ts' '**/*.test.tsx' '**/*.spec.ts' | tr '\n' ' ')
    if [ -n "$changed" ]; then
      for run in $(seq 20); do
        # shellcheck disable=SC2086
        pnpm exec vitest run --sequence.shuffle $changed || { echo "Flaky test failed on run $run/20" >&2; exit 1; }
      done
    fi
    if [ -f stryker.config.json ] || [ -f stryker.config.mjs ]; then
      pnpm exec stryker run --since "$base" || echo "stryker: inspect surviving mutants above"
    fi
  else
    gitleaks git --redact --no-banner .
  fi
fi
```

## 3. `.swe.json` configuration

Keep `post_edit` to fast single-file formatting/linting (~1 s); leave `tsc --noEmit` to `./check`:

```json
{
  "post_edit": {
    "*.ts": "pnpm exec biome check --write {file} && pnpm exec biome check {file}",
    "*.tsx": "pnpm exec biome check --write {file} && pnpm exec biome check {file}"
  }
}
```

*(If using ESLint + Prettier: `"pnpm exec eslint --fix {file} && pnpm exec prettier --write {file} && pnpm exec eslint {file}"`.)*

## 4. Pre-commit, CI, and brownfield adoption

* **Pre-commit / CI:** run `format:check`, `lint`, `tsc --noEmit`, `depcruise`, `knip`, and `vitest` (plus Playwright smoke test on web apps) as separate CI steps, with `gitleaks` on PRs.
* **Brownfield:** enable `strict: true` and `biome`/`eslint` first without `noUncheckedIndexedAccess` if legacy errors are huge; lock new files and touched directories to full strictness and ratchet coverage upward rather than silencing rules with `@ts-ignore` or `eslint-disable`.
