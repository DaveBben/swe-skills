# Swift harness

Strict Swift verification stack built on Swift 6 strict concurrency, `-warnings-as-errors`, `swift format`, `SwiftLint`, SwiftPM module boundaries, Swift Testing, Thread/Address Sanitizers, and `gitleaks`.

## 1. Core toolchain

Use Swift Package Manager (`Package.swift`, `swift-tools-version: 6.0`+) for libraries, CLIs, and modular app cores (using `xcodebuild` only for iOS/macOS app bundles that require Simulator or Xcode schemes).

* **Compiler strictness & concurrency:**
  * Use Swift 6 language mode (or enable `.enableUpcomingFeature("StrictConcurrency")` and `.enableUpcomingFeature("ExistentialAny")` on Swift 5.10 packages).
  * Treat warnings as errors in `./check` and CI: `-Xswiftc -warnings-as-errors`.
* **Formatting & linting:**
  * **`swift format`** (ships with Swift 6 toolchain): enforce consistent formatting with `.swift-format` (`swift format lint --strict --recursive Sources Tests`).
  * **`SwiftLint`** (`.swiftlint.yml`, run with `--strict`): enable high-signal opt-in rules including `force_unwrapping`, `force_try`, `force_cast`, `implicitly_unwrapped_optional`, `cyclomatic_complexity`, `nesting`, `fatal_error_message`, and `unused_import`. Do not silence rules with `swiftlint:disable` without human sign-off.
* **Architectural boundaries:**
  * Model layers as separate SwiftPM targets in `Package.swift` (e.g., `Domain` has zero network/UI/persistence dependencies; `Adapters` depends on `Domain`; `App`/`CLI` depends on both). The Swift compiler enforces module boundaries and prevents import cycles automatically.
* **Testing (`Swift Testing` + Sanitizers):**
  * Prefer **Swift Testing** (`import Testing`, `@Test`, `#expect`, `#require`), which runs tests in parallel and randomized order by default.
  * Inject `Clock` (`ContinuousClock` / custom test clock) and protocols for external I/O—never `Task.sleep` for synchronization.
  * Run **`--sanitize=thread`** (TSan) and **`--sanitize=address`** (ASan) in `./check --full` to catch data races and memory bugs in unsafe/C-interop code.

## 2. Unified `./check` script

```bash
#!/usr/bin/env bash
#   ./check         format, SwiftLint, strict build (-warnings-as-errors), and tests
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

*(For iOS/macOS Xcode app targets without pure SwiftPM tests, wrap `xcodebuild test -scheme <Scheme> -destination '<Simulator>' OTHER_SWIFT_FLAGS="-warnings-as-errors"` inside `./check` with `-enableThreadSanitizer YES` under `--full`.)*

## 3. Optional fast post-edit check

Keep single-file checks to fast formatting and linting (~1 s); leave `swift build` / `swift test` to `./check`. Add an executable `./.post-edit` at the repo root if you want per-edit feedback:

```bash
#!/usr/bin/env bash
set -euo pipefail
case "$1" in
  *.swift)
    swift format --in-place "$1" 2>/dev/null || true
    command -v swiftlint >/dev/null && swiftlint lint --quiet --path "$1" || true
    ;;
esac
```

## 4. Pre-commit, CI, and brownfield adoption

* **Pre-commit / CI:** run `swift format lint --strict`, `swiftlint lint --strict`, `swift test -Xswiftc -warnings-as-errors`, `swift test --sanitize=thread`, and `gitleaks`. Pin the Swift version in `.swift-version` / CI toolchain config.
* **Brownfield:** start with `swift format`, `SwiftLint` on changed files, and `-strict-concurrency=targeted`; then promote targets one by one to Swift 6 mode and `-warnings-as-errors`.
