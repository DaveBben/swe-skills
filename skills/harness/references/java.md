# Java harness

Two-tier Java verification stack built on Gradle (or Maven when already present): a fast **Day-1 baseline** (Spotless, `-Xlint:all -Werror`, randomized JUnit 5) plus **Hardening** checks (Error Prone + NullAway, SpotBugs, ArchUnit, JaCoCo, jqwik, Testcontainers, `gitleaks`, and Pitest) to add once the repo earns them.

Use the repository wrapper (`./gradlew` on Gradle, `./mvnw` on Maven; default to Gradle Kotlin DSL on greenfield repos) and pin the Java LTS toolchain explicitly (e.g., Java 21 or 25).

## 1. Day-1 baseline (start here)

* **Compiler strictness:** compile with `-Xlint:all`, `-Werror`, and `-parameters`.
* **Formatting:** wire **Spotless** (`com.diffplug.spotless` with Palantir Java Format or `google-java-format`) for deterministic formatting (`spotlessCheck` / `spotlessApply`).
* **Testing (`JUnit 5`):** configure `src/test/resources/junit-platform.properties` for randomized ordering and tight unit timeouts, and inject `java.time.Clock` rather than calling `Instant.now()` directly:
  ```properties
  junit.jupiter.testclass.order.default=org.junit.jupiter.api.ClassOrderer$Random
  junit.jupiter.testmethod.order.default=org.junit.jupiter.api.MethodOrderer$Random
  junit.jupiter.execution.timeout.default=2 s
  ```
* **Unified `./check` script:** runs formatting, strict compilation, and tests through the wrapper.

```bash
#!/usr/bin/env bash
#   ./check         Day-1 fast gate: format, compile (-Werror), static checks & JUnit
#   ./check --full  ./check, plus gitleaks, repeated flake pass, and Pitest mutation check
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
    for run in $(seq 5); do
      ./gradlew test --rerun-tasks -q || { echo "Flaky test failed on run $run/5" >&2; exit 1; }
    done
    if ./gradlew tasks --all -q | grep -q '^pitest '; then
      ./gradlew pitest || echo "pitest: inspect surviving mutants in build/reports/pitest/"
    fi
  fi
fi
```

## 2. Hardening (add only when earned)

* **Compile-time null safety:** wire **Error Prone** (`net.ltgt.errorprone`) + **NullAway** (`com.uber.nullaway`) with JSpecify `@NullMarked` package annotations so null-dereference bugs fail at compile time.
* **Static analysis:** add **SpotBugs** (with FindSecBugs for web/SQL) and/or **Checkstyle / PMD** for complexity and bug patterns. Never scatter `@SuppressWarnings` without human sign-off.
* **Architectural boundaries (`ArchUnit`):** run ArchUnit rules as JUnit 5 tests to enforce package layering, zero cycles (`slices().matching("<base>.(*)..").should().beFreeOfCycles()`), and domain independence from framework/I/O packages.
* **Coverage, properties, real DBs & mutation:** enforce a ratcheted **JaCoCo** branch coverage floor (`jacocoTestCoverageVerification`), use **jqwik** for property tests, **Testcontainers** for real database tests (never substitute H2 for Postgres/MySQL), and diff-scoped **Pitest** (`info.solidsoft.pitest` + `pitest-junit5-plugin`) in `./check --full`.
* **Git hooks, CI & brownfield:** run `./check` on `pre-push` and `./gradlew --no-daemon spotlessCheck check` + `gitleaks` in CI. On brownfield repos, start with Spotless + `-Xlint:all` + randomized JUnit 5; adopt NullAway per package with `@NullMarked`, wrap legacy architectural debt in ArchUnit's `FreezingArchRule`, and set JaCoCo `fail_under` 1 point below baseline.
