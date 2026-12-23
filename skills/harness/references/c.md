# C harness

Two-tier C verification stack built on CMake + Ninja: a fast **Day-1 baseline** (`clang-format`, strict compiler warnings, mandatory ASan+UBSan, randomized CTest) plus **Hardening** checks (`clang-tidy`, `cppcheck`, TSan, libFuzzer smoke runs, `gitleaks`, and flake loops) to add once the repo earns them.

Prefer **CMake + Ninja** with `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` so `clang-tidy` gets exact compile flags (adapt `./check` to `make` if the repo already uses Make). Pin the standard explicitly (`-std=c17` or `-std=c23`).

## 1. Day-1 baseline (start here)

* **Compiler warning wall** (apply per target via `target_compile_options` in `CMakeLists.txt`):
  ```cmake
  target_compile_options(my_target PRIVATE
    -Wall -Wextra -Werror -Wpedantic
    -Wshadow -Wconversion -Wsign-conversion -Wdouble-promotion
    -Wformat=2 -Wnull-dereference -Wundef
    -Wstrict-prototypes -Wmissing-prototypes -fno-common
  )
  ```
* **Sanitizers (mandatory in C):** build and test under ASan + UBSan by default (`-O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all`) with `ASAN_OPTIONS=abort_on_error=1` and `UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1`.
* **Formatting & testing:** commit `.clang-format` (`clang-format --dry-run --Werror`) and run unit tests via **CTest** (Unity, CMocka, or Criterion) with `--output-on-failure --schedule-random --timeout 5`. Add `build/` to `.gitignore`.
* **Unified `./check` script:** runs formatting, ASan+UBSan build, optional `clang-tidy`, and randomized CTest.

```bash
#!/usr/bin/env bash
#   ./check         Day-1 fast gate: clang-format, strict ASan+UBSan build, optional clang-tidy, randomized CTest
#   ./check --full  ./check, plus cppcheck, gitleaks, 20x flake loop, and TSan build+tests
set -euo pipefail
cd "$(dirname "$0")"

mode=${1:-}
case $mode in "" | --full) ;; *) echo "usage: ./check [--full]" >&2; exit 2 ;; esac

c_files=$(git ls-files '*.c' '*.h')
if [ -n "$c_files" ] && command -v clang-format >/dev/null && [ -f .clang-format ]; then
  # shellcheck disable=SC2086
  clang-format --dry-run --Werror $c_files
fi

cmake -B build/asan -G Ninja \
  -DCMAKE_BUILD_TYPE=Debug \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DCMAKE_C_FLAGS="-O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all"
cmake --build build/asan

if command -v clang-tidy >/dev/null && [ -f .clang-tidy ]; then
  src_c=$(git ls-files 'src/*.c' 'src/**/*.c')
  if [ -n "$src_c" ]; then
    # shellcheck disable=SC2086
    clang-tidy -p build/asan --quiet $src_c
  fi
fi

ASAN_OPTIONS=abort_on_error=1 UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1 \
  ctest --test-dir build/asan --output-on-failure --schedule-random --timeout 5

if [ "$mode" = --full ]; then
  if command -v cppcheck >/dev/null; then
    cppcheck --project=build/asan/compile_commands.json \
      --enable=warning,style,performance,portability --error-exitcode=1 --quiet
  fi

  base_ref=${CHECK_BASE:-main}
  base=$(git merge-base HEAD "$base_ref" 2>/dev/null || git merge-base HEAD "origin/$base_ref" 2>/dev/null || true)
  command -v gitleaks >/dev/null || { echo "Install gitleaks for secret scanning" >&2; exit 1; }
  if [ -n "$base" ]; then
    gitleaks git --log-opts="$base..HEAD" --redact --no-banner .
  else
    gitleaks git --redact --no-banner .
  fi

  ctest --test-dir build/asan --output-on-failure --schedule-random --repeat until-fail:20 --timeout 5

  if git grep -qE 'pthread|<threads\.h>|<stdatomic\.h>' -- 'src/' 'include/' 2>/dev/null; then
    cmake -B build/tsan -G Ninja -DCMAKE_BUILD_TYPE=Debug \
      -DCMAKE_C_FLAGS="-O1 -g -fno-omit-frame-pointer -fsanitize=thread"
    cmake --build build/tsan
    ctest --test-dir build/tsan --output-on-failure --timeout 15
  fi
fi
```

## 2. Hardening (add only when earned)

* **Static analysis:** commit `.clang-tidy` enabling `bugprone-*`, `cert-*`, `clang-analyzer-*`, `misc-*`, `performance-*`, `portability-*`, `readability-*`, and `WarningsAsErrors: '*'` (disable narrow noisy checks explicitly, never silently with `NOLINT`), plus **`cppcheck`** in `./check --full`.
* **Architectural boundaries:** separate public headers (`include/<project>/`) from private headers (`src/`). Keep core logic in an OS/network-free library target linked `PRIVATE` by CLI/daemon entry points so it compiles cleanly under sanitizers and fuzzers.
* **Concurrency & fuzzing:** run a **TSan** build (`-fsanitize=thread`) whenever threads or atomics exist, and add a tiny **libFuzzer** target (`LLVMFuzzerTestOneInput` with `-fsanitize=fuzzer,address,undefined`, 10 s smoke pass) for parsers or untrusted-input boundaries.
* **Git hooks, CI & brownfield:** run `./check` on `pre-push` and under both Clang and GCC CI matrices (catching compiler-specific UB and warnings), plus TSan, `cppcheck`, `gitleaks`, and fuzz smoke runs on PRs. On brownfield repos, start with `clang-format` on touched files, ASan/UBSan, and `-Wall -Wextra`, then ratchet `-Werror`, `-Wconversion`, and `clang-tidy` target-by-target.
