#!/usr/bin/env python3
"""Claude Code PreToolUse safety and read-only guard hook for swe.

Enforces three deterministic guardrails via exit code 2 + stderr feedback:
1. Strict read-only agents (`explorer`, `story-reviewer`): blocks Edit/Write/NotebookEdit
   and mutating Bash commands.
2. Read-only reviewers (`code-reviewer`, `test-reviewer`): blocks Edit/Write/NotebookEdit
   outside temp directories and blocks mutating git/repo commands in the main checkout
   (while permitting temporary git worktrees under TMPDIR or /tmp for probing).
3. Secret, hook-integrity & destructive-prod safety across all sessions/agents:
   blocks force-pushes to default branches, git hook bypasses (`--no-verify`,
   `git commit -n`, `SKIP=`, `core.hooksPath`), destructive infra apply/delete
   commands, and subagent edits or reads targeting real `.env` secret files
   (allowing `.env.example`, `.env.test`, `.env.sample`).

Run with `--self-test` to verify all rules.
"""
import json, os, re, shlex, sys, tempfile

STRICT_READONLY = {"explorer", "story-reviewer"}
REVIEWER_READONLY = {"code-reviewer", "test-reviewer"}
COMMIT_VALUE_LETTERS = re.compile(r"[mFCct]")

SECRET_FILE_RE = re.compile(
    r"(?:^|[/\\])(?:\.env(?:\.(?!example$|sample$|template$|test$|ci$|dist$)[^/\\]+)?|id_rsa|id_ed25519|.*\.pem)$",
    re.I,
)
FORCE_MAIN_RE = re.compile(
    r"\bgit\b[^;\n|&]*\bpush\b[^;\n|&]*(?:--force|-f\b)[^;\n|&]*\b(?:main|master)\b"
    r"|\bgit\b[^;\n|&]*\bpush\b[^;\n|&]*\b(?:main|master)\b[^;\n|&]*(?:--force|-f\b)",
    re.I,
)
PROD_DANGER_RE = re.compile(
    r"\b(?:terraform\s+(?:apply|destroy)|kubectl\s+(?:apply|delete|patch|replace)|helm\s+(?:install|upgrade|uninstall)|drop\s+database)\b",
    re.I,
)
STRICT_BASH_WRITE_RE = re.compile(
    r"(?:^|[;&|]\s*)(?:rm|mv|cp|mkdir|rmdir|touch|chmod|chown|install|tee|truncate)\b"
    r"|\bgit\s+(?:add|commit|push|pull|merge|rebase|reset|checkout|switch|clean|apply|cherry-pick|revert|stash|worktree\s+add)\b"
    r"|\bsed\s+-[^\s]*i\b"
    r"|\b(?:npm|pnpm|yarn|pip|pip3|uv|cargo|go|brew)\s+(?:install|add|remove|uninstall|publish)\b"
    r"|(?:^|[^0-9>&])>{1,2}\s*(?!/dev/null\b)",
    re.I,
)
REVIEWER_DANGEROUS_GIT_RE = re.compile(
    r"\bgit\s+(?:push|commit|merge|rebase|reset\s+--hard|clean\s+-[a-z]*f)\b",
    re.I,
)


def role_name(agent_type):
    return (agent_type or "").split(":")[-1].strip().lower()


def is_temp_path(path):
    if not path:
        return False
    norm = os.path.realpath(path) if os.path.exists(path) else os.path.abspath(path)
    tmp_roots = {
        os.path.realpath("/tmp"),
        os.path.realpath(tempfile.gettempdir()),
        "/tmp",
    }
    return any(norm == r or norm.startswith(r + os.sep) for r in tmp_roots)


def strip_heredocs_and_quotes_for_redirect_check(cmd):
    # Remove single/double-quoted literals so `grep "foo > bar"` isn't mistaken for redirection.
    return re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", '""', cmd)


def hook_bypass_reason(cmd):
    """Block language-agnostic git/pre-commit hook bypasses without matching quoted text."""
    try:
        lexer = shlex.shlex(cmd, posix=True, punctuation_chars=";&|()\n")
        lexer.whitespace = " \t\r"
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        tokens = cmd.split()

    segments, cur = [], []
    for tok in tokens:
        if tok and set(tok) <= set(";&|()\n"):
            if cur:
                segments.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        segments.append(cur)

    for seg in segments:
        i = 0
        # Leading env vars or `env`/`export` setting SKIP=...
        if seg and seg[0] == "export":
            if any(w.startswith("SKIP=") for w in seg[1:]):
                return "Blocked: do not bypass pre-commit hooks with SKIP=."
            continue
        while i < len(seg) and (seg[i] == "env" or re.fullmatch(r"\w+=.*", seg[i])):
            if seg[i].startswith("SKIP="):
                return "Blocked: do not bypass pre-commit hooks with SKIP=."
            i += 1
        if i >= len(seg) or os.path.basename(seg[i]) != "git":
            continue
        args = seg[i + 1 :]
        j = 0
        while j < len(args) and args[j].startswith("-"):
            if args[j] == "-c" and j + 1 < len(args) and args[j + 1].lower().startswith("core.hookspath"):
                return "Blocked: do not override git core.hooksPath to skip hooks."
            j += 2 if args[j] in ("-C", "-c") else 1
        if j >= len(args):
            continue
        sub, rest = args[j], args[j + 1 :]
        if sub == "config" and any(a.lower() == "core.hookspath" for a in rest):
            return "Blocked: do not override git core.hooksPath to skip hooks."
        if sub in ("commit", "push") and "--no-verify" in rest:
            return "Blocked: do not skip hooks with --no-verify; fix what they report."
        if sub == "commit":
            k = 0
            while k < len(rest):
                a = rest[k]
                if a in ("-m", "-F", "-C", "-c", "-t"):
                    k += 2
                    continue
                if re.fullmatch(r"-[a-zA-Z]+", a) and "n" in COMMIT_VALUE_LETTERS.split(a[1:])[0]:
                    return "Blocked: do not skip hooks with git commit -n; fix what they report."
                k += 1
    return None


def check(payload):
    tool = payload.get("tool_name", "")
    inp = payload.get("tool_input") or {}
    role = role_name(payload.get("agent_type", ""))
    in_subagent = bool(role and role != "main")

    if tool in ("Edit", "Write", "NotebookEdit"):
        path = inp.get("file_path") or inp.get("notebook_path") or ""
        if role in STRICT_READONLY:
            return f"Blocked: {role} is read-only and may not edit or write files ({path})."
        if role in REVIEWER_READONLY and not is_temp_path(path):
            return f"Blocked: {role} is read-only outside temporary worktrees under TMPDIR ({path})."
        if in_subagent and SECRET_FILE_RE.search(path):
            return f"Blocked: subagent may not modify secret/env file ({path})."
        return None

    if tool == "Bash":
        cmd = inp.get("command") or ""
        if FORCE_MAIN_RE.search(cmd):
            return "Blocked: force-pushing to main/master is disallowed."
        bypass = hook_bypass_reason(cmd)
        if bypass:
            return bypass
        if PROD_DANGER_RE.search(cmd) and "--dry-run" not in cmd and "plan" not in cmd:
            return "Blocked: destructive or live-infrastructure command requires manual execution outside agent guard."
        if in_subagent and re.search(r"(?:^|\s|[/\\])\.env(?:\.(?!example|sample|template|test|ci|dist)[a-z0-9_-]+)?(?:\s|$|[;&|])", cmd, re.I):
            return "Blocked: subagent command references a real .env secret file."
        if role in STRICT_READONLY:
            cleaned = strip_heredocs_and_quotes_for_redirect_check(cmd)
            if STRICT_BASH_WRITE_RE.search(cleaned):
                return f"Blocked: {role} is strictly read-only; mutating shell command rejected."
        if role in REVIEWER_READONLY:
            if REVIEWER_DANGEROUS_GIT_RE.search(cmd):
                return f"Blocked: {role} may not commit, push, merge, rebase, or hard-reset."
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
    # Strict read-only blocks writes and mutating bash, allows read-only bash
    assert check({"agent_type": "swe:explorer", "tool_name": "Write", "tool_input": {"file_path": "a.py"}})
    assert check({"agent_type": "swe:story-reviewer", "tool_name": "Edit", "tool_input": {"file_path": "a.py"}})
    assert check({"agent_type": "swe:explorer", "tool_name": "Bash", "tool_input": {"command": "rm foo.txt"}})
    assert check({"agent_type": "swe:explorer", "tool_name": "Bash", "tool_input": {"command": "echo hi > out.txt"}})
    assert check({"agent_type": "swe:explorer", "tool_name": "Bash", "tool_input": {"command": "git log -n 5 --oneline"}}) is None
    assert check({"agent_type": "swe:explorer", "tool_name": "Bash", "tool_input": {"command": "grep 'a > b' file.py 2>/dev/null"}}) is None

    # Reviewers allow temp-dir edits and temp worktree probing, block main checkout edits and git commit/push
    assert check({"agent_type": "swe:test-reviewer", "tool_name": "Edit", "tool_input": {"file_path": "/repo/app.py"}})
    assert check({"agent_type": "swe:test-reviewer", "tool_name": "Edit", "tool_input": {"file_path": "/tmp/probe/app.py"}}) is None
    assert check({"agent_type": "swe:code-reviewer", "tool_name": "Bash", "tool_input": {"command": "git worktree add /tmp/probe HEAD"}}) is None
    assert check({"agent_type": "swe:code-reviewer", "tool_name": "Bash", "tool_input": {"command": "git commit -m oops"}})

    # Secret and prod safety
    assert check({"agent_type": "swe:code-writer", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env"}})
    assert check({"agent_type": "swe:code-writer", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env.production"}})
    assert check({"agent_type": "swe:code-writer", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env.test"}}) is None
    assert check({"agent_type": "swe:code-writer", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env.example"}}) is None
    assert check({"agent_type": "swe:code-writer", "tool_name": "Bash", "tool_input": {"command": "cat .env"}})
    assert check({"agent_type": "swe:code-writer", "tool_name": "Bash", "tool_input": {"command": "cat .env.test"}}) is None
    assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "git push --force origin main"}})
    assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "terraform apply -auto-approve"}})
    assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "kubectl apply --dry-run=client -f x.yaml"}}) is None
    assert check({"agent_type": "swe:code-writer", "tool_name": "Bash", "tool_input": {"command": "pytest -q"}}) is None

    # Language-agnostic git/pre-commit hook bypass blocking (without false positives on messages or push -n)
    for bad in (
        "git commit --no-verify -m x",
        "git commit -nm x",
        "git commit -anm x",
        "git push --no-verify",
        "SKIP=ruff git commit -m x",
        "env SKIP=gitleaks git push",
        "export SKIP=mypy; git commit -m x",
        "git -c core.hooksPath=/dev/null commit -m x",
        "git config core.hooksPath /dev/null",
    ):
        assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": bad}}), bad
    for ok in (
        'git commit -m "never use --no-verify or SKIP="',
        "git commit -mnew",
        "git push -n origin main",
    ):
        assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": ok}}) is None, ok
    print("guard self-test passed")


if __name__ == "__main__":
    self_test() if sys.argv[1:] == ["--self-test"] else main()
