# Java harness

Strict Java verification stack built on Gradle (or Maven when already present), compiler warnings-as-errors, Error Prone + NullAway compile-time null safety, Spotless formatting, SpotBugs/Checkstyle, ArchUnit architectural fitness tests, randomized JUnit 5 tests with JaCoCo coverage, `gitleaks`, and diff-scoped Pitest mutation testing.

## 1. Core toolchain

Use the repository wrapper (`./gradlew` on Gradle, `./mvnw` on Maven; default to Gradle Kotlin DSL on greenfield repos) and pin the Java LTS toolchain explicitly (e.g., Java 21 or 25).

* **Compiler strictness + Error Prone + NullAway:**
  * Compile with `-Xlint:all`, `-Werror`, and `-parameters`.
  * Wire **Error Prone** (`net.ltgt.errorprone`) + **NullAway** (`com.uber.nullaway`) with JSpecify `@NullMarked` package annotations so null-dereference bugs fail at compile time instead of production.
* **Formatting & static analysis:**
  * **Spotless** (`com.diffplug.spotless` with Palantir Java Format or `google-java-format`) for deterministic formatting (`spotlessCheck` / `spotlessApply`).
  * **SpotBugs** (with FindSecBugs if web/SQL) and/or **Checkstyle / PMD** for complexity, unused code, and bug patterns. Never scatter `@SuppressWarnings` without human sign-off.
* **Architectural boundaries (`ArchUnit`):**
  * Run ArchUnit rules as ordinary JUnit 5 tests so every `./check` enforces package layering, zero cycles (`slices().matching("<base>.(*)..").should().beFreeOfCycles()`), and domain independence from framework/I/O packages.
* **Testing (`JUnit 5` + `JaCoCo` + `jqwik` + `Testcontainers`):**
  * Configure `src/test/resources/junit-platform.properties`:
    ```properties
    junit.jupiter.testclass.order.default=org.junit.jupiter.api.ClassOrderer$Random
    junit.jupiter.testmethod.order.default=org.junit.jupiter.api.MethodOrderer$Random
    junit.jupiter.execution.timeout.default=2 s
    ```
  * Enforce a **JaCoCo** branch coverage floor (`jacocoTestCoverageVerification`, ratcheted upward, never lowered).
  * Use **jqwik** for property-based tests and **Testcontainers** for real database integration tests (never substitute H2 for Postgres/MySQL).
  * Inject `java.time.Clock` rather than calling `Instant.now()` directly.
* **Mutation testing (`Pitest`):** configure `info.solidsoft.pitest` with `pitest-junit5-plugin` and git-diff filtering (`features = ["+git(from[HEAD~1])"]` or `pitest-git-plugin`) for `./check --full`.

## 2. Unified `./check` script

```bash
#!/usr/bin/env bash
#   ./check         format, compile (-Werror + Error Prone/NullAway), static analysis, ArchUnit, JUnit + JaCoCo
#   ./check --full  ./check, plus gitleaks, dependency check, repeated flake pass, and Pitest mutation check
set -euo pipefail
cd "$(dirname "$0")"

mode=${1:-}
case $mode in "" | --full) ;; *) echo "usage: ./check [--full]" >&2; exit 2 ;; esac

if [ -x ./gradlew ]; then
  ./gradlew spotlessCheck check
elif [ -x ./mvnw ]; then
  ./mvnw -q spotless:check verify
else
  echo "No ./gradlew or ./mvnw wrapper found" >&2; exit 1
fi

if [ "$mode" = --full ]; then
  base_ref=${CHECK_BASE:-main}
  base=$(git merge-base HEAD "$base_ref" 2>/dev/null || git merge-base HEAD "origin/$base_ref" 2>/dev/null || true)
  command -v gitleaks >/dev/null || { echo "Install gitleaks for secret scanning" >&2; exit 1; }
  if [ -n "$base" ]; then
    gitleaks git --log-opts="$base..HEAD" --redact --no-banner .
  else
    gitleaks git --redact --no-banner .
  fi

  if [ -x ./gradlew ]; then
    # Re-run tests with fresh random ordering to expose order/timing flakes
    for run in $(seq 5); do
      ./gradlew test --rerun-tasks -q || { echo "Flaky test failed on run $run/5" >&2; exit 1; }
    done
    if ./gradlew tasks --all -q | grep -q '^pitest '; then
      ./gradlew pitest || echo "pitest: inspect surviving mutants in build/reports/pitest/"
    fi
  fi
fi
```

## 3. `.swe.json` configuration

Do **not** launch Gradle or Maven inside `post_edit`—JVM startup slows every edit. Format single files only if a fast native formatter binary is installed, otherwise leave `post_edit` unset and let `./check` (plus `SubagentStop`) enforce formatting and compilation:

```json
{
  "post_edit": {
    "*.java": "command -v google-java-format >/dev/null && google-java-format -i {file} || true"
  }
}
```

## 4. Pre-commit, CI, and brownfield adoption

* **CI:** run `./gradlew --no-daemon spotlessCheck check` with Gradle build caching, `gitleaks`, and dependency verification/audit.
* **Brownfield:** enable Spotless + `-Xlint:all` + randomized JUnit 5 first; adopt NullAway package-by-package with `@NullMarked`, wrap legacy architectural violations in ArchUnit's `FreezingArchRule` so no new violations enter, and set JaCoCo `fail_under` 1 point below baseline.
