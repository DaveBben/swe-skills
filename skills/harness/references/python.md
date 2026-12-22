# Python harness

Two-tier Python verification stack using `uv`: a fast **Day-1 baseline** (<10 s) for new apps and scripts, plus **Hardening** checks (with reusable assets under `../assets/python/`) to add once a library or production service earns them.

## 1. Day-1 baseline (start here)

On a brand-new project, ask once for: package import name (`acme_tools`), one-line summary, Python floor (default `>=3.12`), and whether it has a CLI (`__main__.py`).

Start with a clean `src/` layout (`src/<pkg>/`, `tests/unit/`, `tests/integration/`) and only the fast Day-1 dev tools:
`ruff`, `mypy`, `pytest`, `pytest-randomly`, `pytest-socket`, `pytest-timeout`.

```toml
[tool.uv]
exclude-newer = "7 days"

[tool.ruff]
target-version = "py312"
src = ["src"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM", "RUF", "PTH", "S", "DTZ", "RET", "ARG", "TRY", "PLE", "PLW", "PT", "ASYNC"]
ignore = ["E501", "TRY003"]

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["S101", "S105", "S106", "ARG001"]

[tool.mypy]
mypy_path = "src"
strict = true
warn_unreachable = true
enable_error_code = ["ignore-without-code", "redundant-expr", "possibly-undefined", "unused-awaitable"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = "-ra -q --strict-markers --strict-config --disable-socket --allow-unix-socket --allow-hosts=127.0.0.1,::1"
timeout = 30
filterwarnings = ["error"]
xfail_strict = true
markers = ["slow", "integration"]
```

Start with a minimal executable `./check` (<10 s):

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

uv run ruff format --check .
uv run ruff check .
uv run mypy src tests
uv run pytest -x
```

## 2. Hardening (add only when earned)

When the repo grows into a maintained library, multi-module service, or hits recurring failure classes, layer in the hardening assets under `../assets/python/` (`check`, `conftest.py`, and `.semgrep/`):

* **Full `./check` (`--full`, `--scheduled`) & `conftest.py`:** copy `../assets/python/check` and `../assets/python/conftest.py` (Hypothesis `dev`/`ci` profiles, 1 s per-test budget, anyio task-leak check, logging restore).
* **Architectural boundaries (`import-linter`):** define exhaustive layer and independence contracts in `[tool.importlinter]` with plain-English `name` strings so violations explain the broken contract.
* **Custom `.semgrep/` rules:** copy `../assets/python/.semgrepignore` and `../assets/python/.semgrep/`, and run `uv run semgrep --config .semgrep --error --quiet --disable-nosem`.
  * **9 universal rules:** `no-noqa`, `no-type-ignore`, `no-skipped-tests`, `no-assertless-tests`, `no-wall-clock-upper-bound`, `no-suppress-in-tests`, `no-assert-in-fake`, `frozen-dataclass-mutable-field`, `logger-name-from-dunder-name`.
  * **4 project-convention rules** (omit unless centralizing exceptions/logging): `raise-project-error`, `errors-live-in-exceptions`, `no-broad-except-rewrap`, `no-logging-reconfiguration`.
* **Hygiene, coverage & mutation:** add `vulture` (dead code), `deptry` (unused/undeclared deps), `pytest-cov` (`branch = true`, `fail_under = 90`, ratcheted upward), `hypothesis` (property tests), `zizmor` (GitHub Actions security), `pip-audit`, `gitleaks`, 20× changed-test load check, and diff-scoped `mutmut` in `./check --full`.
  * On macOS, if `mutmut` segfaults with `httpx`/`requests`/`urllib`, add an autouse fixture setting `monkeypatch.setenv("no_proxy", "*")`.
* **Pre-commit & CI:** run fast checks (`ruff`, `gitleaks`, `uv-lock`, `lint-imports`) on `pre-commit` and heavier checks (`mypy`, `semgrep`, `vulture`, `pytest -x`) on `pre-push` and CI (with `HYPOTHESIS_PROFILE=ci`).
* **Brownfield repos:** start with Tier 1 (`ruff`, `mypy`, `pytest`, `deptry`), set `fail_under` 1 point below current coverage, and add universal `.semgrep/` rules scoped to touched packages first.
