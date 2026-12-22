#!/usr/bin/env python3
"""Tool-agnostic PostToolUse hook for fast (~1-2 s) mechanical backpressure after edits.

Zero JSON config required. Supports:
  - Claude Code hooks (stdin JSON with `tool_name`/`tool_input`; emits `additionalContext`)
  - Antigravity hooks (stdin JSON with `toolCall`; emits `{}` or `overwriteResult` on failure)
  - Standalone CLI (`--file <path> [--cwd <dir>]`, exit 1 + stderr on failure)

Resolution order for files inside the repository root:
  1. If `POST_EDIT_CHECK=off` (or `0`/`false`), exit quietly.
  2. If an executable `./.post-edit` exists at the repo root, run `./.post-edit <file>`.
  3. Otherwise, auto-detect fast single-file tools present in the repo:
     - `*.py`           -> local `.venv/bin/ruff` (or `ruff` on PATH when pyproject/ruff.toml exists)
     - `pyproject.toml` -> `uv lock --check` (when `uv.lock` exists)
     - `*.ts|tsx|js|jsx`-> local `node_modules/.bin/biome`
     - `*.rs`           -> `rustfmt` (when `Cargo.toml` exists)
     - `*.go`           -> `gofmt -w` (when `go.mod` exists)

Run with `--self-test` to verify.
"""
import argparse
import json
import os
import shlex
import shutil
import stat
import subprocess
import sys

TIMEOUT_SECONDS = 25
MAX_OUTPUT_CHARS = 2500


def repo_root(cwd):
    cur = os.path.abspath(cwd or os.getcwd())
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.path.abspath(cwd or os.getcwd())
        cur = parent


def _in_repo(top, file_path):
    top_real = os.path.realpath(top)
    file_real = os.path.realpath(file_path) if os.path.exists(file_path) else os.path.abspath(file_path)
    return file_real == top_real or file_real.startswith(top_real + os.sep)


def _is_executable(path):
    return os.path.isfile(path) and os.access(path, os.X_OK)


def _auto_command(top, file_path):
    q = shlex.quote(file_path)
    base = os.path.basename(file_path)
    ext = os.path.splitext(base)[1].lower()

    if ext == ".py":
        venv_ruff = os.path.join(top, ".venv", "bin", "ruff")
        ruff = venv_ruff if _is_executable(venv_ruff) else (
            shutil.which("ruff")
            if any(os.path.isfile(os.path.join(top, f)) for f in ("pyproject.toml", "ruff.toml", ".ruff.toml"))
            else None
        )
        if ruff:
            r = shlex.quote(ruff)
            return (
                f"{r} check --fix --ignore F401 --force-exclude {q} >/dev/null 2>&1 || true; "
                f"{r} format --force-exclude {q} >/dev/null 2>&1 || true; "
                f"{r} check --ignore F401 --force-exclude {q}"
            )

    if base == "pyproject.toml" and os.path.isfile(os.path.join(top, "uv.lock")) and shutil.which("uv"):
        return "uv lock --check"

    if ext in (".ts", ".tsx", ".js", ".jsx"):
        biome = os.path.join(top, "node_modules", ".bin", "biome")
        if _is_executable(biome):
            b = shlex.quote(biome)
            return f"{b} check --write {q} && {b} check {q}"

    if ext == ".rs" and os.path.isfile(os.path.join(top, "Cargo.toml")) and shutil.which("rustfmt"):
        return f"rustfmt {q}"

    if ext == ".go" and os.path.isfile(os.path.join(top, "go.mod")) and shutil.which("gofmt"):
        return f"gofmt -w {q}"

    return None


def _run_cmd(top, cmd, file_path, shell=True):
    env = os.environ.copy()
    env["POST_EDIT_FILE"] = file_path
    display = cmd if isinstance(cmd, str) else " ".join(shlex.quote(c) for c in cmd)
    try:
        proc = subprocess.run(
            cmd,
            shell=shell,
            cwd=top,
            env=env,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return f"Post-edit check timed out after {TIMEOUT_SECONDS}s: `{display}`"
    except OSError as exc:
        return f"Post-edit check failed to run (`{display}`): {exc}"

    if proc.returncode == 0:
        return None
    combined = (proc.stdout + "\n" + proc.stderr).strip()
    if len(combined) > MAX_OUTPUT_CHARS:
        combined = combined[:MAX_OUTPUT_CHARS] + "\n... (truncated)"
    return f"Post-edit check failed (`{display}`, exit {proc.returncode}):\n{combined}"


def run_check(cwd, file_path):
    if os.environ.get("POST_EDIT_CHECK", "").strip().lower() in ("off", "0", "false"):
        return None
    top = repo_root(cwd)
    if not file_path or not os.path.isfile(file_path) or not _in_repo(top, file_path):
        return None

    custom = os.path.join(top, ".post-edit")
    if _is_executable(custom):
        return _run_cmd(top, [custom, file_path], file_path, shell=False)

    cmd = _auto_command(top, file_path)
    if not cmd:
        return None
    return _run_cmd(top, cmd, file_path, shell=True)


def normalize_payload(payload):
    if "toolCall" in payload and isinstance(payload["toolCall"], dict):
        tc = payload["toolCall"]
        name = (tc.get("name") or "").lower()
        args = tc.get("args") or {}
        if name not in ("edit_file", "write_file", "multi_edit"):
            return "antigravity", "", ""
        path = args.get("Path") or args.get("file_path") or args.get("path") or ""
        return "antigravity", payload.get("cwd") or os.getcwd(), path

    if payload.get("tool_name") not in ("Edit", "Write", "MultiEdit"):
        return "claude", "", ""
    path = (payload.get("tool_input") or {}).get("file_path") or ""
    return "claude", payload.get("cwd") or os.getcwd(), path


def main():
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description="Tool-agnostic post-edit check hook.")
        parser.add_argument("--self-test", action="store_true")
        parser.add_argument("--file", help="Run post-edit check on a single file")
        parser.add_argument("--cwd", default=os.getcwd())
        args = parser.parse_args()
        if args.self_test:
            self_test()
            return
        if args.file:
            err = run_check(args.cwd, args.file)
            if err:
                print(err, file=sys.stderr)
                sys.exit(1)
        return

    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            return
    except ValueError:
        return

    dialect, cwd, file_path = normalize_payload(payload)
    err = run_check(cwd, file_path) if file_path else None

    if dialect == "antigravity":
        if err:
            print(json.dumps({"overwriteResult": f"Edit applied to {file_path}.\n\n{err}"}))
        else:
            print("{}")
        return

    if err:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": err,
            }
        }))


def self_test():
    import tempfile

    with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as outside:
        os.makedirs(os.path.join(t, ".git"))
        f = os.path.join(t, "sample.py")
        txt = os.path.join(t, "notes.txt")
        ext = os.path.join(outside, "other.py")
        open(f, "w").write("x = 1\n")
        open(txt, "w").write("hello\n")
        open(ext, "w").write("def broken(:\n")

        # Unconfigured repo with no tool files exits quietly
        assert run_check(t, txt) is None
        assert run_check(t, ext) is None

        # Custom executable ./.post-edit script
        hook_script = os.path.join(t, ".post-edit")
        open(hook_script, "w").write(
            "#!/usr/bin/env bash\n"
            "case \"$1\" in *.py) python3 -m py_compile \"$1\" ;; esac\n"
        )
        os.chmod(hook_script, os.stat(hook_script).st_mode | stat.S_IXUSR)

        assert run_check(t, f) is None, "valid python passes"
        assert run_check(t, txt) is None, "non-matching file passes"
        assert run_check(t, ext) is None, "outside-repo file skipped"

        open(f, "w").write("def broken(:\n")
        err = run_check(t, f)
        assert err and "Post-edit check failed" in err and "SyntaxError" in err, err

        # Payload normalization for both Claude Code and Antigravity
        assert normalize_payload({
            "toolCall": {"name": "edit_file", "args": {"Path": f}},
            "cwd": t,
        }) == ("antigravity", t, f)
        assert normalize_payload({
            "tool_name": "Edit",
            "tool_input": {"file_path": f},
            "cwd": t,
        }) == ("claude", t, f)

        # POST_EDIT_CHECK=off disables checks cleanly
        os.environ["POST_EDIT_CHECK"] = "off"
        try:
            assert run_check(t, f) is None
        finally:
            os.environ.pop("POST_EDIT_CHECK", None)

    print("post_edit_check self-test passed")


if __name__ == "__main__":
    main()
