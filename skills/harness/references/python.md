# Python harness

Battle-tested Python verification stack using `uv`, strict `ruff`, strict `mypy`, `import-linter`, custom `.semgrep/` rules, `vulture`, `deptry`, `pytest` (randomized, socket-blocked, time-budgeted, Hypothesis profiles), `zizmor`, `pip-audit`, `gitleaks`, 20× tests-under-load flake detection, and diff-scoped `mutmut`.

Reusable assets sit beside this file under `../assets/python/`:
* `check` — executable `./check` (`--full`, `--scheduled`)
* `conftest.py` — Hypothesis `dev`/`ci` profiles, 1 s per-test budget, anyio task-leak check, logging restore
* `.semgrepignore` and `.semgrep/` — 13 custom static rules with test fixtures

## 1. Greenfield project bootstrap

When starting a brand-new kept Python project, ask once for: package import name (`acme_tools`, yielding dist `acme-tools` and base error `AcmeToolsError`), one-line summary, Python floor (default `>=3.12`), and whether it has a CLI (`__main__.py`).

Set up a clean `src/` layout:
* `pyproject.toml` (hatchling build backend, `src/<pkg>`, `[tool.uv] exclude-newer = "7 days"`, `required-version = ">=0.9.17"`)
* `src/<pkg>/__init__.py`, `py.typed`, `exceptions.py` (root `<ProjectError>`), `logger.py` (single `setup_logging()`), and `__main__.py` (if CLI)
* `tests/conftest.py` copied from `../assets/python/conftest.py`, `tests/unit/`, `tests/integration/`
* Copy `../assets/python/check` to `./check` (`chmod +x check`)
* Run `uv lock && uv sync && uv run pre-commit install`

## 2. Core `pyproject.toml` gates

Install dev tools in `[dependency-groups] dev`:
`ruff`, `mypy`, `import-linter`, `semgrep`, `vulture`, `deptry`, `pytest`, `pytest-cov`, `pytest-randomly`, `pytest-socket`, `pytest-timeout`, `hypothesis`, `mutmut`, `pip-audit`, `pre-commit`, and (when `.github/workflows/` exists) `zizmor`.

Apply these strict configurations (keeping `requires-python`, `ruff.target-version`, and the lowest CI matrix Python version locked together):

```toml
[tool.uv]
exclude-newer = "7 days"
required-version = ">=0.9.17"

[tool.ruff]
target-version = "py312"
src = ["src"]
extend-exclude = ["vulture_whitelist.py", ".semgrep"]

[tool.ruff.lint]
preview = true
explicit-preview-rules = true
select = [
    "E", "F", "I", "UP", "B", "SIM", "RUF", "PTH", "PERF", "S",
    "A", "C4", "DTZ", "PIE", "RET", "TC", "ARG", "FURB", "TRY", "PLE",
    "PLW", "PLR", "BLE", "C90", "N", "PGH", "PT", "TID", "G", "LOG",
    "EM", "RSE", "SLF", "FBT", "FLY", "T20", "ANN", "ERA", "W", "ASYNC",
    "ISC", "INP", "YTT", "EXE", "PLR1702", "RUF029",
]
ignore = ["E501", "EM101", "EM102", "TRY003", "A002", "A003"]

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.ruff.lint.pylint]
max-nested-blocks = 4

[tool.ruff.lint.flake8-annotations]
allow-star-arg-any = true

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["S101", "S105", "S106", "ARG001", "PLR2004", "INP001"]
"src/<pkg>/__main__.py" = ["T201"]

[tool.mypy]
mypy_path = "src"
strict = true
warn_unreachable = true
enable_error_code = [
    "ignore-without-code",
    "redundant-expr",
    "truthy-bool",
    "possibly-undefined",
    "unused-awaitable",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = "-ra -q --strict-markers --strict-config --disable-socket --allow-unix-socket --allow-hosts=127.0.0.1,::1"
timeout = 60
filterwarnings = ["error"]
xfail_strict = true
markers = ["slow", "integration"]

[tool.coverage.run]
source = ["src"]
branch = true

[tool.coverage.report]
show_missing = true
fail_under = 90
exclude_lines = ["pragma: no cover", "if TYPE_CHECKING:", "raise NotImplementedError"]

[tool.vulture]
paths = ["src", "tests", "vulture_whitelist.py"]
ignore_decorators = ["@pytest.fixture"]
min_confidence = 60

[tool.mutmut]
source_paths = ["src/"]
```

### Architectural boundary contracts (`import-linter`)

Define exhaustive layer and independence contracts with plain-English `name` strings so violations read like broken architectural rules:

```toml
[tool.importlinter]
root_package = "<pkg>"

[[tool.importlinter.contracts]]
name = "The entry point sits above domain and leaf modules"
type = "layers"
containers = ["<pkg>"]
exhaustive = true
layers = ["__main__", "logger", "exceptions"]

[[tool.importlinter.contracts]]
name = "Leaf modules are independent of each other"
type = "independence"
modules = ["<pkg>.logger", "<pkg>.exceptions"]
```

## 3. Custom `.semgrep/` rules

Copy `../assets/python/.semgrepignore` and `../assets/python/.semgrep/` into the repo. Run with `uv run semgrep --config .semgrep --error --quiet --disable-nosem` (so `# nosemgrep` cannot silence findings).

* **Drop-in universal rules (9):** `no-noqa`, `no-type-ignore`, `no-skipped-tests`, `no-assertless-tests`, `no-wall-clock-upper-bound`, `no-suppress-in-tests`, `no-assert-in-fake`, `frozen-dataclass-mutable-field`, `logger-name-from-dunder-name`.
* **Project-convention rules (4 — substitute `<package>` and `<ProjectError>`, or omit on brownfield repos that don't centralize exceptions/logging):** `raise-project-error`, `errors-live-in-exceptions`, `no-broad-except-rewrap`, `no-logging-reconfiguration`.
* Test any rule pair with `uv run semgrep --test --config .semgrep/<rule>.yml .semgrep/<rule>.py`.

## 4. Optional fast post-edit check

`hooks/post_edit_check.py` auto-detects `ruff` for `*.py` (ignoring `F401` mid-edit so a new import isn't deleted before its first use) and `uv lock --check` for `pyproject.toml`. To customize single-file post-edit checks, drop an executable `./.post-edit` at the repo root:

```bash
#!/usr/bin/env bash
set -euo pipefail
file=$1
case "$file" in
  *.py)
    R=.venv/bin/ruff; [ -x "$R" ] || R="uv run ruff"
    $R check --fix --ignore F401 --force-exclude "$file" >/dev/null 2>&1 || true
    $R format --force-exclude "$file" >/dev/null 2>&1 || true
    $R check --ignore F401 --force-exclude "$file"
    ;;
  *pyproject.toml) uv lock --check ;;
esac
```

## 5. Pre-commit and CI

* **`.pre-commit-config.yaml`** (`default_install_hook_types: [pre-commit, pre-push]`):
  * `pre-commit` stage (fast): whitespace/YAML/TOML/merge-conflict checks, `uv-lock`, `gitleaks`, `typos`, `ruff --fix`, `ruff-format`, `lint-imports`.
  * `pre-push` stage (heavier): `vulture`, `mypy`, `semgrep --disable-nosem`, `pytest -x`.
* **CI workflow:** run one job for each check (`ruff format --check`, `ruff check`, `mypy`, `lint-imports`, `semgrep`, `vulture`, `deptry`, `zizmor`, non-blocking `pip-audit`) and a Python version matrix (`pytest --cov` with `HYPOTHESIS_PROFILE=ci`).

## 6. Brownfield adoption

On an existing Python repo:
1. Start with `./check` running `ruff`, `mypy`, `pytest` (plus `conftest.py` time budget / Hypothesis profiles), and `deptry`, setting `fail_under` 1 point below current coverage (ratchet up, never down).
2. Add the 9 universal `.semgrep/` rules, fixing existing violations or scoping `include:` to new/clean packages first.
3. Add `import-linter`, `vulture` (`uv run vulture --make-whitelist > vulture_whitelist.py`), and `mutmut` once the core loop is green.
4. On macOS, if `mutmut` reports segfaults in code using `httpx`/`requests`/`urllib`, add an autouse fixture setting `monkeypatch.setenv("no_proxy", "*")` to skip macOS fork-unsafe proxy lookups.
