# Rust harness

Two-tier Rust verification stack: a fast **Day-1 baseline** (`rustfmt`, `clippy`, `cargo nextest`) plus **Hardening** checks (pedantic lints, workspace DAG boundaries, `proptest`, `cargo-deny`, `cargo-machete`, `gitleaks`, flake stress checks, and diff-scoped `cargo-mutants`) to add once the repo earns them.

## 1. Day-1 baseline (start here)

Configure crate- or workspace-level lints directly in `Cargo.toml` (Rust 1.74+) so every target inherits them without scattered `#![...]` boilerplate:

```toml
[workspace.lints.rust]
unsafe_code = "forbid"

[workspace.lints.clippy]
all = { level = "deny", priority = -1 }
todo = "deny"
unimplemented = "deny"
dbg_macro = "deny"
```

* **Testing:** run **`cargo nextest run`** (process-per-test isolation, per-test timeouts in `.config/nextest.toml`, e.g., `slow-timeout = { period = "2s", terminate-after = 2 }`), falling back to `cargo test`. Keep unit tests hermetic: inject clocks/traits, bind `127.0.0.1:0`, isolate temp dirs with `tempfile::TempDir`.
* **Unified `./check` script:** runs formatting, clippy, optional unused-dep check, and fast tests.

```bash
#!/usr/bin/env bash
#   ./check         Day-1 fast gate: format, clippy, optional unused deps, fast tests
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

## 2. Hardening (add only when earned)

* **Stricter lints:** add `missing_debug_implementations = "warn"`, `unreachable_pub = "warn"`, `pedantic = { level = "warn", priority = -1 }`, `unwrap_used = "deny"`, `expect_used = "deny"`, `panic = "deny"`, `print_stdout = "warn"`, `print_stderr = "warn"` (relax `module_name_repetitions` and `missing_errors_doc` if noisy; allow unwrap/expect in tests via `clippy.toml`: `allow-unwrap-in-tests = true`, `allow-expect-in-tests = true`).
* **Architectural boundaries:** split layers into Cargo workspace crates (`domain` has zero I/O deps; `adapters` depends on `domain`; `cli`/`server` sits on top) so the compiler enforces the crate DAG automatically.
* **Properties, concurrency & dependencies:** add **`proptest`** for invariants/parsers, **`loom`** or **`miri`** where unsafe/lock-free code exists, **`cargo-machete`** (unused deps), **`cargo-deny`** (`deny.toml` advisories/licenses/banned crates), **`gitleaks`**, and diff-scoped **`cargo-mutants`** in `./check --full`.
* **Git hooks, CI & brownfield:** run `./check` on `pre-push` and CI (plus `cargo deny check` and `gitleaks`), and pin the toolchain in `rust-toolchain.toml`. On brownfield repos, start with `cargo fmt --check`, `clippy::all = "deny"`, and `cargo nextest run`, then enable `unwrap_used` and `pedantic` per crate rather than adding global `#[allow(...)]`.
