# TypeScript harness

Two-tier TypeScript verification stack: a fast **Day-1 baseline** (<10 s) for solo apps and new repos, plus **Hardening** checks to add once the codebase earns them.

Use the repo's existing package manager (`pnpm`, `npm`, or `bun`; default `pnpm` on greenfield repos with a committed lockfile).

## 1. Day-1 baseline (start here)

Keep the inner loop fast and low-friction:

* **Compiler (`tsconfig.json`):** solid strictness without fighting React/ORM/schema libraries:
  ```json
  {
    "compilerOptions": {
      "strict": true,
      "noUncheckedIndexedAccess": true,
      "noFallthroughCasesInSwitch": true,
      "noImplicitReturns": true,
      "verbatimModuleSyntax": true,
      "isolatedModules": true,
      "noEmit": true
    }
  }
  ```
* **Lint & format:** prefer **Biome** (`biome check`, single fast Rust binary) on greenfield repos; keep **ESLint (flat config + `typescript-eslint`) + Prettier** when already installed or when framework plugins (React, Next.js, Vue) require ESLint rules.
  * Ban `@ts-ignore`, `@ts-nocheck`, `any` (`noExplicitAny`), floating promises (`no-floating-promises`), and skipped tests (`noSkippedTests` / `vitest/no-disabled-tests`).
* **Testing (`vitest`):**
  * Enable `sequence: { shuffle: true }`, short unit timeout (e.g., `testTimeout: 2000`), and block accidental outbound HTTP (`msw` with `onUnhandledRequest: 'error'` or `undici` `MockAgent`).
* **Unified `./check` script:** runs format check, lint, `tsc --noEmit`, and `vitest` in seconds.

```bash
#!/usr/bin/env bash
#   ./check         Day-1 fast gate: format, lint, types, optional structural checks, unit/integration tests
#   ./check --ui    Playwright browser smoke/E2E check (run per UI slice & in CI)
#   ./check --full  ./check + --ui (if configured), audit, gitleaks, flake check, diff-scoped Stryker
set -euo pipefail
cd "$(dirname "$0")"

mode=${1:-}
case $mode in "" | --ui | --full) ;; *) echo "usage: ./check [--ui|--full]" >&2; exit 2 ;; esac

if [ "$mode" = --ui ]; then
  pnpm exec playwright test
  exit 0
fi

pnpm run format:check
pnpm run lint
pnpm exec tsc --noEmit
if [ -f .dependency-cruiser.cjs ]; then pnpm exec depcruise src --config .dependency-cruiser.cjs; fi
if [ -f knip.json ] || [ -f knip.ts ]; then pnpm exec knip; fi
pnpm test -- --run

if [ "$mode" = --full ]; then
  if [ -f playwright.config.ts ] || [ -f playwright.config.js ]; then
    pnpm exec playwright test
  fi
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

## 2. Hardening (add only when earned)

Add these once the app has real UI flows, multiple modules, or repeated bugs worth catching mechanically:

* **Web UI verification (`./check --ui`):** **Playwright** tests asserting accessible roles, visible state, desktop + mobile viewports, and zero console/page errors. Keep Playwright out of the fast inner-loop `./check`.
* **Stricter compiler flags (libraries/APIs):** add `exactOptionalPropertyTypes`, `noImplicitOverride`, and `noPropertyAccessFromIndexSignature` when framework/ORM types support them cleanly.
* **Architectural boundaries (`dependency-cruiser`):** forbid cross-layer imports and cycles in `.dependency-cruiser.cjs`, naming each rule in plain English.
* **Dead code & unused deps (`knip`):** catches unused files, exports, types, and `package.json` dependencies.
* **Coverage, properties & mutations:** ratchet Vitest thresholds upward (`branches: 85, lines: 90`), use `fast-check` for parsers/invariants, and run diff-scoped `@stryker-mutator/core` (`--since main`) in `./check --full`.
* **CI & brownfield:** run `format:check`, `lint`, `tsc --noEmit`, `vitest`, Playwright (if web UI), and `gitleaks` in CI. On brownfield repos, start with `strict: true` and lint on touched files/directories and ratchet upward instead of adding `@ts-ignore` or `eslint-disable`.
