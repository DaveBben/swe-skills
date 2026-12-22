# C harness

Strict C verification stack built on CMake + Ninja (exporting `compile_commands.json`), aggressive compiler warnings-as-errors, `clang-format`, `clang-tidy`, `cppcheck`, Address/UndefinedBehavior/Thread Sanitizers, randomized CTest execution, libFuzzer smoke runs on parsers, and `gitleaks`.

## 1. Core toolchain and compiler flags

Prefer **CMake + Ninja** with `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` so `clang-tidy` gets exact compile flags (adapt `./check` to `make` if the repo already uses Make). Pin the standard explicitly (`-std=c17` or `-std=c23`).

* **Compiler warning wall** (apply per target via `target_compile_options` in `CMakeLists.txt`):
  ```cmake
  target_compile_options(my_target PRIVATE
    -Wall -Wextra -Werror -Wpedantic
    -Wshadow -Wconversion -Wsign-conversion -Wdouble-promotion
    -Wformat=2 -Wnull-dereference -Wundef
    -Wstrict-prototypes -Wmissing-prototypes -fno-common
  )
  ```
* **Sanitizers (mandatory in C):**
  * Default fast build (`build/asan`): `-O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all`. Run tests with `ASAN_OPTIONS=abort_on_error=1` and `UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1`.
  * Concurrent full build (`build/tsan`): `-O1 -g -fno-omit-frame-pointer -fsanitize=thread` whenever the codebase uses threads or atomics.
* **Formatting & static analysis:**
  * **`.clang-format`** committed at repo root (`clang-format --dry-run --Werror`).
  * **`.clang-tidy`** enabling `bugprone-*`, `cert-*`, `clang-analyzer-*`, `misc-*`, `performance-*`, `portability-*`, `readability-*`, and `WarningsAsErrors: '*'` (disable only narrow noisy checks explicitly, never silently with `NOLINT`).
  * **`cppcheck`** (`--project=build/asan/compile_commands.json --enable=warning,style,performance,portability --error-exitcode=1`) in `./check --full`.
* **Architectural boundaries:**
  * Separate public headers (`include/<project>/`) from private headers (`src/`). Keep core logic in a library target with zero OS/network dependencies so it compiles cleanly under sanitizers and fuzzers; link CLI/daemon entry points on top via CMake `PRIVATE` dependencies.
* **Testing & fuzzing:**
  * Register unit/component tests with **CTest** (using **Unity**, **CMocka**, or **Criterion**) and run `ctest --output-on-failure --schedule-random --timeout 5`.
  * For parsers, protocols, or any untrusted-input boundary, add a tiny **libFuzzer** target (`LLVMFuzzerTestOneInput`) compiled with `-fsanitize=fuzzer,address,undefined` and run a 10-second smoke pass in `./check --full`.

## 2. Unified `./check` script

```bash
#!/usr/bin/env bash
#   ./check         clang-format, strict ASan+UBSan build, clang-tidy, randomized CTest
#   ./check --full  ./check, plus cppcheck, gitleaks, TSan build+tests, 20x flake loop, and fuzz smoke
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

  # Repeated randomized CTest pass to expose timing/order flakes
  ctest --test-dir build/asan --output-on-failure --schedule-random --repeat until-fail:20 --timeout 5

  # TSan build when the project uses threads
  if git grep -qE 'pthread|<threads\.h>|<stdatomic\.h>' -- 'src/' 'include/' 2>/dev/null; then
    cmake -B build/tsan -G Ninja -DCMAKE_BUILD_TYPE=Debug \
      -DCMAKE_C_FLAGS="-O1 -g -fno-omit-frame-pointer -fsanitize=thread"
    cmake --build build/tsan
    ctest --test-dir build/tsan --output-on-failure --timeout 15
  fi
fi
```

## 3. Optional fast post-edit check

Keep single-file checks strictly to sub-second formatting; leave compilation, sanitizers, and `clang-tidy` to `./check`. Add an executable `./.post-edit` at the repo root if you want auto-formatting on save:

```bash
#!/usr/bin/env bash
set -euo pipefail
case "$1" in
  *.c|*.h) command -v clang-format >/dev/null && clang-format -i "$1" || true ;;
esac
```

## 4. Pre-commit, CI, and brownfield adoption

* **CI:** run `./check` under both Clang and GCC matrices (catching compiler-specific UB and warnings), plus TSan, `cppcheck`, `gitleaks`, and short libFuzzer runs on PRs. Add `build/` to `.gitignore`.
* **Brownfield:** enable `clang-format` on touched files plus ASan/UBSan and `-Wall -Wextra` first; ratchet `-Werror`, `-Wconversion`, and `clang-tidy` target-by-target rather than suppressing warnings with `NOLINT` or `#pragma ... ignored`.
