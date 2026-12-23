# Swift harness

Two-tier Swift verification stack built on SwiftPM: a fast **Day-1 baseline** (Swift 6 strict concurrency, `-warnings-as-errors`, `swift format`, Swift Testing) plus **Hardening** checks (SwiftLint, SwiftPM module boundaries, Thread/Address Sanitizers, `gitleaks`, and flake loops) to add once the repo earns them.

Use Swift Package Manager (`Package.swift`, `swift-tools-version: 6.0`+) for libraries, CLIs, and modular app cores (using `xcodebuild` only for iOS/macOS app bundles requiring Simulator or Xcode schemes).

## 1. Day-1 baseline (start here)

* **Compiler strictness & concurrency:** use Swift 6 language mode (or enable `StrictConcurrency` and `ExistentialAny` on Swift 5.10) and treat warnings as errors (`-Xswiftc -warnings-as-errors`).
* **Formatting:** enforce consistent formatting with **`swift format`** (ships with Swift 6) and `.swift-format` (`swift format lint --strict --recursive Sources Tests`).
* **Testing (`Swift Testing`):** prefer **Swift Testing** (`import Testing`, `@Test`, `#expect`, `#require`), which runs parallel and randomized by default. Inject `Clock` (`ContinuousClock` / custom test clock) and protocols for external I/O—never `Task.sleep` for synchronization.
* **Unified `./check` script:** runs formatting, optional SwiftLint, strict build, and tests.

```bash
#!/usr/bin/env bash
#   ./check         Day-1 fast gate: format, optional SwiftLint, strict build (-warnings-as-errors), tests
#   ./check --full  ./check, plus gitleaks, Thread Sanitizer pass, and repeated flake checks
set -euo pipefail
cd "$(dirname "$0")"

mode=${1:-}
case $mode in "" | --full) ;; *) echo "usage: ./check [--full]" >&2; exit 2 ;; esac

if swift format --version >/dev/null 2>&1; then
  swift format lint --strict --recursive Sources Tests
fi
if command -v swiftlint >/dev/null && [ -f .swiftlint.yml ]; then
  swiftlint lint --strict --quiet
fi

swift test -Xswiftc -warnings-as-errors

if [ "$mode" = --full ]; then
  base_ref=${CHECK_BASE:-main}
  base=$(git merge-base HEAD "$base_ref" 2>/dev/null || git merge-base HEAD "origin/$base_ref" 2>/dev/null || true)
  command -v gitleaks >/dev/null || { echo "Install gitleaks for secret scanning" >&2; exit 1; }
  if [ -n "$base" ]; then
    gitleaks git --log-opts="$base..HEAD" --redact --no-banner .
  else
    gitleaks git --redact --no-banner .
  fi

  swift test --sanitize=thread
  for run in $(seq 5); do
    swift test -q || { echo "Flaky test failed on run $run/5" >&2; exit 1; }
  done
fi
```

*(For iOS/macOS Xcode app targets without pure SwiftPM tests, wrap `xcodebuild test -scheme <Scheme> -destination '<Simulator>' OTHER_SWIFT_FLAGS="-warnings-as-errors"` inside `./check`, adding `-enableThreadSanitizer YES` under `--full`.)*

## 2. Hardening (add only when earned)

* **Linting (`SwiftLint`):** add `.swiftlint.yml` (`swiftlint lint --strict`) enabling high-signal opt-in rules: `force_unwrapping`, `force_try`, `force_cast`, `implicitly_unwrapped_optional`, `cyclomatic_complexity`, `nesting`, `fatal_error_message`, and `unused_import`. Do not add `swiftlint:disable` without human sign-off.
* **Architectural boundaries:** model layers as separate SwiftPM targets in `Package.swift` (`Domain` has zero network/UI/persistence deps; `Adapters` depends on `Domain`; `App`/`CLI` depends on both) so the compiler enforces boundaries and blocks import cycles.
* **Sanitizers & secrets:** run `--sanitize=thread` (TSan), `--sanitize=address` (ASan for unsafe/C-interop code), and `gitleaks` in `./check --full`.
* **Git hooks, CI & brownfield:** run `./check` on `pre-push` and CI (plus TSan and `gitleaks`), pinning `.swift-version`. On brownfield repos, start with `swift format`, `SwiftLint` on changed files, and `-strict-concurrency=targeted`, then promote targets one by one to Swift 6 and `-warnings-as-errors`.
