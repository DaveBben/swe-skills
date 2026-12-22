#!/usr/bin/env python3
"""Claude Code PostToolUse hook for fast mechanical backpressure after Edit/Write.

Runs ONLY when the repository defines `post_edit_cmd` in `.swe.json` (or `## swe`
in `CLAUDE.md`). Exits silently in a few milliseconds when unconfigured.

Substitutes `{file}` (shell-quoted) when present in `post_edit_cmd`, and always
exports `SWE_EDITED_FILE`. On non-zero exit, returns trimmed diagnostics via
`hookSpecificOutput.additionalContext` so the agent fixes errors immediately.

Run with `--self-test` to verify.
"""
import json, os, shlex, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adr_index import has_repo_hook, load_config, repo_root  # noqa: E402

TIMEOUT_SECONDS = 15
MAX_OUTPUT_CHARS = 2500


def run_check(cwd, file_path):
    top = repo_root(cwd)
    if has_repo_hook(top, "PostToolUse"):
        return None
    cfg = load_config(top)
    cmd_tpl = cfg.get("post_edit_cmd")
    if not cmd_tpl:
        return None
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
        return f"Post-edit check timed out after {TIMEOUT_SECONDS}s: {cmd}"
    except OSError as exc:
        return f"Post-edit check failed to run ({cmd}): {exc}"

    if proc.returncode == 0:
        return None
    combined = (proc.stdout + "\n" + proc.stderr).strip()
    if len(combined) > MAX_OUTPUT_CHARS:
        combined = combined[:MAX_OUTPUT_CHARS] + "\n... (truncated)"
    return f"Post-edit check failed (`{cmd}`, exit {proc.returncode}):\n{combined}"


def main():
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            return
    except ValueError:
        return
    if payload.get("tool_name") not in ("Edit", "Write"):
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

    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "sample.py")
        open(f, "w").write("x = 1\n")
        assert run_check(t, f) is None, "unconfigured repo exits quietly"

        open(os.path.join(t, ".swe.json"), "w").write(json.dumps({
            "post_edit_cmd": "python3 -m py_compile {file}"
        }))
        assert run_check(t, f) is None, "valid syntax passes"

        open(f, "w").write("def broken(:\n")
        err = run_check(t, f)
        assert err and "Post-edit check failed" in err and "SyntaxError" in err, err

        # Defers when repo already defines a repo-local PostToolUse hook
        os.makedirs(os.path.join(t, ".claude"), exist_ok=True)
        open(os.path.join(t, ".claude", "settings.json"), "w").write(json.dumps({
            "hooks": {"PostToolUse": [{"matcher": "Edit|Write", "hooks": [{"type": "command", "command": "true"}]}]}
        }))
        assert run_check(t, f) is None, "defers to repo-local PostToolUse hook"
    print("post_edit_check self-test passed")


if __name__ == "__main__":
    self_test() if sys.argv[1:] == ["--self-test"] else main()
