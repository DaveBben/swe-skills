#!/usr/bin/env python3
"""Claude Code SubagentStop verification hook for swe.

Guards against infinite loops via `stop_hook_active`. Runs lightweight, deterministic
stop checks scoped by subagent role:
1. `code-reviewer` / `test-reviewer`: ensures no dangling temporary probe worktrees
   under TMPDIR or /tmp were left behind.
2. `code-writer`: unless it stopped early to ask a question or report a blocker,
   verifies its isolated worktree has no uncommitted changes and (when `.swe.json`
   configures `fast_check_cmd`) runs the fast check before handing back.

Run with `--self-test` to verify.
"""
import json, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adr_index import has_repo_hook, load_config, repo_root  # noqa: E402

TIMEOUT_SECONDS = 60
STOPPED_FOR_QUESTION_RE = re.compile(
    r"(?:Questions for the person:\s*(?!none\b)\S|cannot finish|blocked:|missing required)",
    re.I,
)


def role_name(agent_type):
    return (agent_type or "").split(":")[-1].strip().lower()


def git_out(cwd, *args):
    try:
        proc = subprocess.run(
            ["git", "-C", cwd, *args],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return proc.returncode, proc.stdout
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def dangling_temp_worktrees(cwd):
    rc, out = git_out(cwd, "worktree", "list", "--porcelain")
    if rc != 0:
        return []
    tmp_roots = {
        os.path.realpath("/tmp"),
        os.path.realpath(tempfile.gettempdir()),
        "/tmp",
    }
    found = []
    first = True
    for line in out.splitlines():
        if line.startswith("worktree "):
            wt = line[len("worktree "):].strip()
            if first:
                # The first entry in `git worktree list --porcelain` is always the main worktree.
                first = False
                continue
            real = os.path.realpath(wt) if os.path.exists(wt) else wt
            if any(real.startswith(r + os.sep) for r in tmp_roots):
                found.append(wt)
    return found


def is_isolated_worktree(cwd):
    rc, common = git_out(cwd, "rev-parse", "--git-common-dir")
    rc2, gdir = git_out(cwd, "rev-parse", "--git-dir")
    if rc != 0 or rc2 != 0:
        return False
    c_real = os.path.realpath(os.path.join(cwd, common.strip()))
    g_real = os.path.realpath(os.path.join(cwd, gdir.strip()))
    return c_real != g_real


def check(payload):
    if payload.get("stop_hook_active"):
        return None
    role = role_name(payload.get("agent_type", ""))
    cwd = payload.get("cwd") or os.getcwd()
    last_msg = payload.get("last_assistant_message") or ""

    if role in ("code-reviewer", "test-reviewer"):
        dangling = dangling_temp_worktrees(cwd)
        if dangling:
            return (
                "Remove temporary probe worktrees before finishing (`git worktree remove --force`): "
                + ", ".join(dangling)
            )
        return None

    if role == "code-writer":
        if STOPPED_FOR_QUESTION_RE.search(last_msg):
            return None
        if not is_isolated_worktree(cwd):
            return None
        rc, status = git_out(cwd, "status", "--porcelain")
        if rc == 0 and status.strip():
            return (
                "Your worktree still has uncommitted changes. Commit them or remove temporary files "
                "before handing back:\n" + status.strip()[:800]
            )
        top = repo_root(cwd)
        if has_repo_hook(top, "SubagentStop"):
            return None
        cfg = load_config(top)
        fast_cmd = cfg.get("fast_check_cmd")
        if fast_cmd:
            try:
                proc = subprocess.run(
                    fast_cmd,
                    shell=True,
                    cwd=top,
                    capture_output=True,
                    text=True,
                    timeout=TIMEOUT_SECONDS,
                )
            except subprocess.TimeoutExpired:
                return f"Fast check timed out after {TIMEOUT_SECONDS}s before handoff: `{fast_cmd}`"
            except OSError:
                return None
            if proc.returncode != 0:
                tail = (proc.stdout + "\n" + proc.stderr).strip()[-1500:]
                return f"Fast check failed before handoff (`{fast_cmd}`, exit {proc.returncode}):\n{tail}"
        return None

    return None


def main():
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            return
    except ValueError:
        return
    reason = check(payload)
    if reason:
        print(reason, file=sys.stderr)
        sys.exit(2)


def self_test():
    import tempfile

    # Never blocks when stop_hook_active is True
    assert check({"stop_hook_active": True, "agent_type": "swe:code-writer", "cwd": "/tmp"}) is None

    with tempfile.TemporaryDirectory() as t:
        repo = os.path.join(t, "repo")
        os.makedirs(repo)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.email", "t@local"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.name", "t"], cwd=repo, check=True)
        open(os.path.join(repo, "a.txt"), "w").write("hi\n")
        subprocess.run(["git", "add", "a.txt"], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)

        wt = os.path.join(t, "wt-probe")
        subprocess.run(["git", "worktree", "add", "-q", "-b", "feat", wt], cwd=repo, check=True)

        # Reviewer flags dangling temp worktree
        err = check({"agent_type": "swe:test-reviewer", "cwd": repo, "last_assistant_message": "done"})
        assert err and "worktree remove" in err, err

        # code-writer flags dirty worktree
        open(os.path.join(wt, "dirty.txt"), "w").write("uncommitted\n")
        err = check({"agent_type": "swe:code-writer", "cwd": wt, "last_assistant_message": "Questions for the person: none"})
        assert err and "uncommitted changes" in err, err

        # code-writer allows stopping when asking a question
        assert check({"agent_type": "swe:code-writer", "cwd": wt, "last_assistant_message": "Questions for the person: pick A or B"}) is None

        # Clean worktree with failing fast_check_cmd blocks; passing passes
        os.remove(os.path.join(wt, "dirty.txt"))
        open(os.path.join(wt, ".swe.json"), "w").write(json.dumps({"fast_check_cmd": "python3 -c 'import sys; sys.exit(1)'"}))
        subprocess.run(["git", "add", ".swe.json"], cwd=wt, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "cfg"], cwd=wt, check=True)
        err = check({"agent_type": "swe:code-writer", "cwd": wt, "last_assistant_message": "Questions for the person: none"})
        assert err and "Fast check failed" in err, err

        # Defers fast_check_cmd when repo already defines a repo-local SubagentStop hook
        os.makedirs(os.path.join(wt, ".claude"), exist_ok=True)
        open(os.path.join(wt, ".claude", "settings.json"), "w").write(json.dumps({
            "hooks": {"SubagentStop": [{"hooks": [{"type": "command", "command": "true"}]}]}
        }))
        subprocess.run(["git", "add", ".claude/settings.json"], cwd=wt, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "repo stop hook"], cwd=wt, check=True)
        assert check({"agent_type": "swe:code-writer", "cwd": wt, "last_assistant_message": "Questions for the person: none"}) is None
        os.remove(os.path.join(wt, ".claude", "settings.json"))
        subprocess.run(["git", "add", "-u"], cwd=wt, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "rm repo stop hook"], cwd=wt, check=True)

        open(os.path.join(wt, ".swe.json"), "w").write(json.dumps({"fast_check_cmd": "python3 -c 'print(1)'"}))
        subprocess.run(["git", "add", ".swe.json"], cwd=wt, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "cfg pass"], cwd=wt, check=True)
        assert check({"agent_type": "swe:code-writer", "cwd": wt, "last_assistant_message": "Questions for the person: none"}) is None

        subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=repo, check=True)
        assert check({"agent_type": "swe:test-reviewer", "cwd": repo, "last_assistant_message": "done"}) is None

    print("subagent_stop self-test passed")


if __name__ == "__main__":
    self_test() if sys.argv[1:] == ["--self-test"] else main()
