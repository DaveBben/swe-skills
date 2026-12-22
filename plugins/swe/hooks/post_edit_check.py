#!/usr/bin/env python3
"""Claude Code PostToolUse hook for fast mechanical backpressure after edits.

Runs ONLY for files inside the repository root when `.swe.json` (or `## swe` in
`CLAUDE.md`) defines `post_edit` pattern rules and/or `post_edit_cmd`. Defers
automatically when the repository defines a repo-local `PostToolUse` hook.

Pattern rules in `.swe.json`:
  "post_edit": {
    "*.py": "ruff check --fix --ignore F401 {file} && ruff format {file} && ruff check --ignore F401 {file}",
    "pyproject.toml": "uv lock --check"
  }

Substitutes `{file}` (shell-quoted) when present and always exports `SWE_EDITED_FILE`.
On non-zero exit, returns trimmed diagnostics via `hookSpecificOutput.additionalContext`.

Run with `--self-test` to verify.
"""
import fnmatch
import json
import os
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adr_index import has_repo_hook, load_config, repo_root  # noqa: E402

TIMEOUT_SECONDS = 25
MAX_OUTPUT_CHARS = 2500


def _in_repo(top, file_path):
    top_real = os.path.realpath(top)
    file_real = os.path.realpath(file_path) if os.path.exists(file_path) else os.path.abspath(file_path)
    return file_real == top_real or file_real.startswith(top_real + os.sep)


def _matching_commands(top, cfg, file_path):
    rel = os.path.relpath(os.path.realpath(file_path), os.path.realpath(top))
    base = os.path.basename(rel)
    cmds = []
    pe_map = cfg.get("post_edit")
    if isinstance(pe_map, dict):
        for pattern, cmd_tpl in pe_map.items():
            if fnmatch.fnmatch(rel, pattern) or fnmatch.fnmatch(base, pattern):
                cmds.append(cmd_tpl)
    legacy = cfg.get("post_edit_cmd")
    if legacy:
        cmds.append(legacy)
    return cmds


def _run_one(top, cmd_tpl, file_path):
    cmd = cmd_tpl.replace("{file}", shlex.quote(file_path)) if "{file}" in cmd_tpl else cmd_tpl
    env = os.environ.copy()
    env["SWE_EDITED_FILE"] = file_path
    try:
        proc = subprocess.run(
            cmd,
            shell=True,
            cwd=top,
            env=env,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return f"Post-edit check timed out after {TIMEOUT_SECONDS}s: `{cmd}`"
    except OSError as exc:
        return f"Post-edit check failed to run (`{cmd}`): {exc}"

    if proc.returncode == 0:
        return None
    combined = (proc.stdout + "\n" + proc.stderr).strip()
    if len(combined) > MAX_OUTPUT_CHARS:
        combined = combined[:MAX_OUTPUT_CHARS] + "\n... (truncated)"
    return f"Post-edit check failed (`{cmd}`, exit {proc.returncode}):\n{combined}"


def run_check(cwd, file_path):
    top = repo_root(cwd)
    if has_repo_hook(top, "PostToolUse"):
        return None
    if not file_path or not os.path.isfile(file_path) or not _in_repo(top, file_path):
        return None
    cfg = load_config(top)
    cmds = _matching_commands(top, cfg, file_path)
    if not cmds:
        return None
    failures = []
    for cmd_tpl in cmds:
        err = _run_one(top, cmd_tpl, file_path)
        if err:
            failures.append(err)
    return "\n\n".join(failures) if failures else None


def main():
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            return
    except ValueError:
        return
    if payload.get("tool_name") not in ("Edit", "Write", "MultiEdit"):
        return
    file_path = (payload.get("tool_input") or {}).get("file_path") or ""
    cwd = payload.get("cwd") or os.getcwd()
    if not file_path:
        return
    msg = run_check(cwd, file_path)
    if msg:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": msg,
            }
        }))


def self_test():
    import tempfile

    with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as outside:
        f = os.path.join(t, "sample.py")
        txt = os.path.join(t, "notes.txt")
        ext = os.path.join(outside, "other.py")
        open(f, "w").write("x = 1\n")
        open(txt, "w").write("hello\n")
        open(ext, "w").write("def broken(:\n")

        assert run_check(t, f) is None, "unconfigured repo exits quietly"

        # Pattern-matched post_edit map
        open(os.path.join(t, ".swe.json"), "w").write(json.dumps({
            "post_edit": {"*.py": "python3 -m py_compile {file}"}
        }))
        assert run_check(t, f) is None, "valid python passes"
        assert run_check(t, txt) is None, "non-matching file skipped"
        assert run_check(t, ext) is None, "file outside repo skipped"

        open(f, "w").write("def broken(:\n")
        err = run_check(t, f)
        assert err and "Post-edit check failed" in err and "SyntaxError" in err, err

        # Legacy post_edit_cmd still works
        open(os.path.join(t, ".swe.json"), "w").write(json.dumps({
            "post_edit_cmd": "python3 -m py_compile {file}"
        }))
        err = run_check(t, f)
        assert err and "SyntaxError" in err, err

        # Defers when repo defines a repo-local PostToolUse hook
        os.makedirs(os.path.join(t, ".claude"), exist_ok=True)
        open(os.path.join(t, ".claude", "settings.json"), "w").write(json.dumps({
            "hooks": {"PostToolUse": [{"matcher": "Edit|Write", "hooks": [{"type": "command", "command": "true"}]}]}
        }))
        assert run_check(t, f) is None, "defers to repo-local PostToolUse hook"
    print("post_edit_check self-test passed")


if __name__ == "__main__":
    self_test() if sys.argv[1:] == ["--self-test"] else main()
