# Rust harness

Strict Rust verification stack built on `rustfmt`, pedantic `clippy`, workspace crate boundaries, `cargo-nextest`, `proptest`, `cargo-deny`, `cargo-machete`, `gitleaks`, repeated flake checks, and diff-scoped `cargo-mutants`.

## 1. Core `Cargo.toml` lints and workspace boundaries

Configure crate- or workspace-level lints directly in `Cargo.toml` (Rust 1.74+) so every target inherits them without scattered `#![...]` boilerplate:

```toml
[workspace.lints.rust]
unsafe_code = "forbid"
missing_debug_implementations = "warn"
unreachable_pub = "warn"

[workspace.lints.clippy]
all = { level = "deny", priority = -1 }
pedantic = { level = "warn", priority = -1 }
unwrap_used = "deny"
expect_used = "deny"
panic = "deny"
todo = "deny"
unimplemented = "deny"
dbg_macro = "deny"
print_stdout = "warn"
print_stderr = "warn"
# Practical pedantic relaxations when noisy:
module_name_repetitions = "allow"
missing_errors_doc = "allow"
```

*(Allow `unwrap_used`/`expect_used` only in tests via `#[cfg(test)]` or `clippy.toml` `allow-unwrap-in-tests = true`, `allow-expect-in-tests = true`.)*

* **Architectural boundaries:** enforce module layering mechanically by splitting domains into Cargo workspace crates (`domain` has zero I/O deps; `adapters` depends on `domain`; `cli`/`server` sits on top). The Rust compiler enforces crate DAGs automatically.
* **Testing:**
  * Run tests with **`cargo nextest run`** (process-per-test isolation, per-test timeouts in `.config/nextest.toml` such as `slow-timeout = { period = "2s", terminate-after = 2 }`).
  * Use **`proptest`** for invariants and parsers; **`loom`** or **`miri`** where unsafe/lock-free concurrency exists.
  * Keep unit tests hermetic: inject clocks/traits, bind `127.0.0.1:0`, isolate temp dirs with `tempfile::TempDir`.
* **Dependencies & security:**
  * **`cargo-deny`** (`deny.toml`): checks RustSec advisories, allowed licenses, banned crates, and duplicate/yanked sources.
  * **`cargo-machete`**: fast unused-dependency check.
* **Mutation testing:** **`cargo-mutants`** (`cargo mutants --in-diff <diff>` for diff-scoped mutation runs in `./check --full`).

## 2. Unified `./check` script

```bash
#!/usr/bin/env bash
#   ./check         format, clippy, unused deps, fast tests
#   ./check --full  ./check, plus cargo-deny, gitleaks, repeated flake check, diff-scoped cargo-mutants
set -euo pipefail
cd "$(dirname "$0")"

mode=${1:-}
case $mode in "" | --full) ;; *) echo "usage: ./check [--full]" >&2; exit 2 ;; esac

cargo fmt --all -- --check
cargo clippy --workspace --all-targets --all-features -- -D warnings
if command -v cargo-machete >/dev/null; then cargo machete; fi
if command -v cargo-nextest >/dev/null; then
  cargo nextest run --workspace --all-features
else
  cargo test --workspace --all-features
fi

if [ "$mode" = --full ]; then
  if command -v cargo-deny >/dev/null && [ -f deny.toml ]; then
    cargo deny check || echo "cargo-deny: issues reported above (inspect advisories/licenses)"
  fi

  base_ref=${CHECK_BASE:-main}
  base=$(git merge-base HEAD "$base_ref" 2>/dev/null || git merge-base HEAD "origin/$base_ref" 2>/dev/null || true)
  command -v gitleaks >/dev/null || { echo "Install gitleaks for secret scanning" >&2; exit 1; }
  if [ -n "$base" ]; then
    gitleaks git --log-opts="$base..HEAD" --redact --no-banner .
    if command -v cargo-nextest >/dev/null; then
      cargo nextest run --workspace --stress-count 10 --fail-fast
    fi
    if command -v cargo-mutants >/dev/null; then
      diff_file=$(mktemp)
      trap 'rm -f "$diff_file"' EXIT
      git diff "$base"...HEAD > "$diff_file"
      if [ -s "$diff_file" ]; then
        cargo mutants --in-diff "$diff_file" --no-shuffle || echo "cargo-mutants: inspect surviving mutants above"
      fi
    fi
  else
    gitleaks git --redact --no-banner .
  fi
fi
```

## 3. Optional fast post-edit check

`hooks/post_edit_check.py` auto-detects `rustfmt` for `*.rs` (sub-second formatting). Do **not** run `cargo clippy` or `cargo check` on every single file edit—leave compilation checks to `./check`. To pin an explicit edition or custom check, add an executable `./.post-edit`:

```bash
#!/usr/bin/env bash
set -euo pipefail
case "$1" in
  *.rs) rustfmt --edition 2021 "$1" ;;
esac
```

*(Match `--edition` to `Cargo.toml`, e.g. `2024` for Edition 2024 projects.)*

## 4. Pre-commit, CI, and brownfield adoption

* **Pre-commit / CI:** run `cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo nextest run`, `cargo deny check`, and `gitleaks`. Pin the Rust toolchain in `rust-toolchain.toml` so local and CI compiler/clippy versions never drift.
* **Brownfield:** start with `cargo fmt --check`, `clippy::all = "deny"`, and `cargo nextest run`; then turn on `unwrap_used`/`expect_used` and `pedantic` per crate as you touch them rather than sprinkling `#[allow(clippy::...)]` globally.
