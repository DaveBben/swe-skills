#!/usr/bin/env python3
"""Tool-agnostic PreToolUse safety and read-only guard hook.

Supports:
  - Claude Code hooks (stdin JSON with `tool_name`/`tool_input`; exit 2 + stderr on block)
  - Antigravity hooks (stdin JSON with `toolCall`; exit 0 + `{"decision":"deny","reason":...}` on block)
  - Standalone CLI (`--check-cmd "..."` or `--check-path "..."`, exit 2 + stderr on block)

Enforces deterministic safety guardrails (POSIX shlex parsing + wrapper unwrapping
through env, timeout, bash -c, eval, xargs, find -exec, uv run, uvx, python -m):
  - Read-only `test-reviewer`: blocks edits outside TMPDIR and mutating git commands.
  - Force-pushing to main/master.
  - Blanket `git add -A`, `--all`, `.`, `./`, `:/`, or `*`.
  - Git/pre-commit hook bypasses (`--no-verify`, `git commit -n`, `SKIP=`, `core.hooksPath`).
  - Destructive infrastructure/DB commands (`terraform apply/destroy`, `kubectl apply/delete/patch/replace`,
    `helm install/upgrade/uninstall`, `DROP DATABASE`) without `--dry-run`/`plan`.
  - Secret file protection (SSH keys, `.pem`, `.env.prod*`; plus any real `.env` in subagents,
    allowing `.env.example`, `.env.sample`, `.env.template`, `.env.test`, `.env.ci`, `.env.dist`).
  - `uv pip install` always, and `pip install` / `python -m pip install` inside uv repos (`uv.lock`).
  - `uv add <pkg>` PyPI slopsquatting guard (missing or <30-day-old packages; fails open offline).

Run with `--self-test` to verify all rules.
"""
import argparse
import json
import os
import re
import shlex
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import UTC, datetime
from http import HTTPStatus
from pathlib import Path

REVIEWER_READONLY = {"test-reviewer"}
NEW_PACKAGE_DAYS = 30

PIP_MSG = (
    "Blocked: do not install with pip in a uv repo (it bypasses uv.lock). "
    "Use `uv add <pkg>` and `uv sync` instead."
)
GIT_ADD_MSG = (
    "Blocked: do not stage with `git add -A`, `--all`, `.`, or `*`—a blanket add sweeps "
    "in scratch files and secrets. Stage explicit paths: `git add path/one path/two`."
)
NO_VERIFY_MSG = (
    "Blocked: do not skip git or pre-commit hooks (--no-verify, git commit -n, SKIP=, "
    "core.hooksPath). Fix what the hooks report, then commit normally."
)
MISSING_PKG_MSG = (
    "Blocked: `uv add {name}` — PyPI has no package named {name}. Confirm the exact "
    "name with the person before adding it (guards against slopsquatting)."
)
TOO_NEW_PKG_MSG = (
    "Blocked: `uv add {name}` — {name} was first published {days} days ago. A package "
    "that new is a slopsquatting risk; ask the person to confirm and add it."
)

HEREDOC = re.compile(r"""<<-?\s*['"]?(\w+)['"]?[^\n]*\n.*?\n\1\b""", re.DOTALL)
OPERATOR_CHARS = ";&|()\n"
REDIRECT_CHARS = "<>&"
PLAIN_WRAPPERS = {"env", "nohup", "time", "exec", "command", "nice", "sudo", "caffeinate"}
SHELLS = {"bash", "sh", "zsh", "dash"}
PYTHON_RE = re.compile(r"python[\d.]*$")
PIP_RE = re.compile(r"pip3?(\.\d+)?$")

UV_VALUE_FLAGS = {
    "--env-file", "--with", "--with-editable", "--with-requirements", "--project",
    "--directory", "--python", "-p", "--package", "--extra", "--group", "--only-group",
    "--no-group", "--index", "--default-index", "--index-url", "--extra-index-url",
    "--find-links", "-f", "--config-file", "--cache-dir", "--config-setting", "-C",
    "--from", "--color", "--allow-insecure-host", "--resolution", "--prerelease",
    "--link-mode", "--exclude-newer", "--python-platform", "--refresh-package",
    "--reinstall-package", "--upgrade-package", "-P", "--keyring-provider",
    "--index-strategy",
}
UV_ADD_VALUE_FLAGS = UV_VALUE_FLAGS | {
    "--optional", "-r", "--requirements", "-c", "--constraints", "-m", "--marker",
    "--tag", "--branch", "--rev", "--script", "--bounds",
}
INDEX_FLAGS = {"--index", "--default-index", "--index-url", "--extra-index-url", "--find-links", "-f"}
XARGS_VALUE_FLAGS = {
    "-I", "-i", "--replace", "-n", "--max-args", "-L", "--max-lines",
    "-P", "--max-procs", "-s", "--max-chars", "-E", "-e", "--eof",
    "-d", "--delimiter", "-a", "--arg-file",
}
WHOLE_TREE = {".", ":", "*", ":/*"}
COMMIT_VALUE_LETTERS = re.compile(r"[mFCct]")
REQUIREMENT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")

HARD_SECRET_FILE_RE = re.compile(
    r"(?:^|[/\\])(?:\.env\.prod(?:uction)?|id_rsa|id_ed25519|.*\.pem)$",
    re.I,
)
SECRET_FILE_RE = re.compile(
    r"(?:^|[/\\])(?:\.env(?:\.(?!example$|sample$|template$|test$|ci$|dist$)[^/\\]+)?|id_rsa|id_ed25519|.*\.pem)$",
    re.I,
)
SECRET_BASH_RE = re.compile(
    r"(?:^|\s|[/\\])\.env(?:\.(?!example|sample|template|test|ci|dist)[a-z0-9_-]+)?(?:\s|$|[;&|])",
    re.I,
)
PROD_DANGER_SUBCMDS = {
    "terraform": {"apply", "destroy"},
    "kubectl": {"apply", "delete", "patch", "replace"},
    "helm": {"install", "upgrade", "uninstall"},
}
DROP_DB_RE = re.compile(r"\bdrop\s+database\b", re.I)
REVIEWER_DANGEROUS_GIT = {"push", "commit", "merge", "rebase"}


def repo_root(cwd):
    cur = os.path.abspath(cwd or os.getcwd())
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.path.abspath(cwd or os.getcwd())
        cur = parent


def role_name(agent_type):
    return (agent_type or "").split(":")[-1].strip().lower()


def is_temp_path(path):
    if not path:
        return False
    norm = os.path.realpath(path) if os.path.exists(path) else os.path.abspath(path)
    tmp_roots = {os.path.realpath("/tmp"), os.path.realpath(tempfile.gettempdir()), "/tmp"}
    return any(norm == r or norm.startswith(r + os.sep) for r in tmp_roots)


def pypi_first_upload(name):
    url = f"https://pypi.org/pypi/{name}/json"
    try:
        with urllib.request.urlopen(url, timeout=8) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == HTTPStatus.NOT_FOUND:
            return None
        raise
    uploads = [
        f["upload_time_iso_8601"]
        for files in (data.get("releases") or {}).values()
        for f in files
        if "upload_time_iso_8601" in f
    ]
    if not uploads:
        return None
    return min(datetime.fromisoformat(u) for u in uploads)


def parse_commands(command):
    """Yield word lists for each simple command in `command`."""
    lexer = shlex.shlex(
        HEREDOC.sub("", command),
        posix=True,
        punctuation_chars=OPERATOR_CHARS + "<>",
    )
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        tokens = command.split()

    words = []
    expect_target = False
    for token in tokens:
        if expect_target:
            expect_target = False
            continue
        if set(token) & set("<>") and set(token) <= set(REDIRECT_CHARS):
            if words and words[-1].isdigit():
                words.pop()
            expect_target = True
        elif token and set(token) <= set(OPERATOR_CHARS + "<>"):
            if words:
                yield words
            words = []
        else:
            words.append(token)
    if words:
        yield words


def after_options(words, value_flags=frozenset()):
    i = 0
    while i < len(words) and (words[i].startswith("-") or re.fullmatch(r"\w+=.*", words[i])):
        i += 2 if words[i] in value_flags else 1
    return words[i:]


def _skip_env_reason(words):
    for w in words:
        if w.startswith("SKIP="):
            return NO_VERIFY_MSG
        if not re.fullmatch(r"\w+=.*|-\w*", w):
            return None
    return None


class CommandGuard:
    def __init__(self, role="", uv_repo=False, lookup=pypi_first_upload, now=None):
        self.role = role
        self.uv_repo = uv_repo
        self.lookup = lookup
        self.now = now or datetime.now(UTC)

    def check(self, command):
        if DROP_DB_RE.search(command) and "--dry-run" not in command:
            return "Blocked: destructive or live-infrastructure command requires manual execution outside agent guard."
        for words in parse_commands(command):
            reason = self.reason_for(words)
            if reason:
                return reason
        return None

    def reason_for(self, words):
        if _skip_env_reason(words):
            return NO_VERIFY_MSG
        words = after_options(words)
        if not words:
            return None
        program, args = Path(words[0]).name, words[1:]

        if program in PLAIN_WRAPPERS:
            return self.reason_for(args)
        if program in SHELLS:
            return self.shell_reason(args)
        if program == "timeout":
            return self.reason_for(after_options(args)[1:])
        if program == "eval":
            return self.check(" ".join(args))
        if program == "export":
            return _skip_env_reason(args)
        if program == "xargs":
            return self.reason_for(after_options(args, XARGS_VALUE_FLAGS))
        if program == "find":
            return self.find_reason(args)
        if program == "uvx":
            return self.run_args(after_options(args, UV_VALUE_FLAGS), UV_VALUE_FLAGS)
        if program == "uv":
            return self.uv_reason(args)
        if PIP_RE.fullmatch(program):
            return PIP_MSG if self.uv_repo and "install" in args else None
        if PYTHON_RE.fullmatch(program):
            return self.run_args(args, set())
        if program == "git":
            return self.git_reason(args)
        if program in PROD_DANGER_SUBCMDS:
            sub = next((a for a in args if not a.startswith("-")), "")
            dry = any(a == "--dry-run" or a.startswith("--dry-run=") or a == "plan" for a in args)
            if sub in PROD_DANGER_SUBCMDS[program] and not dry:
                return "Blocked: destructive or live-infrastructure command requires manual execution outside agent guard."
        return None

    def shell_reason(self, args):
        for i, arg in enumerate(args[:-1]):
            if re.fullmatch(r"-[a-z]*c", arg):
                return self.check(args[i + 1])
        return None

    def find_reason(self, args):
        for i, arg in enumerate(args):
            if arg in ("-exec", "-execdir", "-ok", "-okdir"):
                run = args[i + 1 :]
                end = next((j for j, a in enumerate(run) if a in (";", "+")), len(run))
                reason = self.reason_for(run[:end])
                if reason:
                    return reason
        return None

    def run_args(self, args, value_flags):
        i = 0
        while i < len(args) and args[i].startswith("-"):
            arg = args[i]
            module = None
            if arg in ("-m", "--module"):
                module = args[i + 1] if i + 1 < len(args) else ""
            elif arg.startswith("-m") and not arg.startswith("--"):
                module = arg[2:]
            if module is not None:
                if module == "pip" and "install" in args[i + 2 :]:
                    return PIP_MSG if self.uv_repo else None
                return None
            if arg == "-c":
                return None
            i += 2 if arg in value_flags else 1
        return self.reason_for(args[i:])

    def uv_reason(self, args):
        rest = after_options(args, UV_VALUE_FLAGS)
        if rest[:2] == ["pip", "install"]:
            return PIP_MSG
        if rest[:2] == ["tool", "run"]:
            return self.run_args(rest[2:], UV_VALUE_FLAGS)
        if rest[:1] == ["run"]:
            return self.run_args(rest[1:], UV_VALUE_FLAGS)
        if rest[:1] == ["add"]:
            return self.add_reason(rest[1:])
        return None

    def add_reason(self, args):
        if any(a.split("=")[0] in INDEX_FLAGS for a in args):
            return None
        names = []
        i = 0
        while i < len(args):
            arg = args[i]
            if arg.startswith("-"):
                i += 2 if arg in UV_ADD_VALUE_FLAGS else 1
                continue
            i += 1
            if "/" in arg or ":" in arg or arg.startswith("."):
                continue
            match = REQUIREMENT_NAME.match(arg)
            if match:
                names.append(re.sub(r"[-_.]+", "-", match.group()).lower())
        for name in names:
            try:
                first = self.lookup(name)
            except (OSError, ValueError, KeyError):
                continue
            if first is None:
                return MISSING_PKG_MSG.format(name=name)
            days = (self.now - first).days
            if days < NEW_PACKAGE_DAYS:
                return TOO_NEW_PKG_MSG.format(name=name, days=days)
        return None

    def git_reason(self, args):
        i = 0
        while i < len(args) and args[i].startswith("-"):
            if args[i] == "-c" and i + 1 < len(args) and args[i + 1].lower().startswith("core.hookspath"):
                return NO_VERIFY_MSG
            i += 2 if args[i] in ("-C", "-c") else 1
        if i >= len(args):
            return None
        sub, rest = args[i], args[i + 1 :]

        if sub == "config" and any(a.lower() == "core.hookspath" for a in rest):
            return NO_VERIFY_MSG
        if sub == "add" and any(
            a == "--all" or re.fullmatch(r"-[a-zA-Z]*A[a-zA-Z]*", a) or a.rstrip("/") in WHOLE_TREE
            for a in rest
        ):
            return GIT_ADD_MSG
        if sub in ("commit", "push") and "--no-verify" in rest:
            return NO_VERIFY_MSG
        if sub == "commit":
            k = 0
            while k < len(rest):
                a = rest[k]
                if a in ("-m", "-F", "-C", "-c", "-t"):
                    k += 2
                    continue
                if re.fullmatch(r"-[a-zA-Z]+", a) and "n" in COMMIT_VALUE_LETTERS.split(a[1:])[0]:
                    return NO_VERIFY_MSG
                k += 1
        if sub == "push":
            has_force = any(
                a == "--force" or a.startswith("--force-with-lease") or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", a)
                for a in rest
            )
            targets_main = any(a in ("main", "master") or a.endswith(":main") or a.endswith(":master") for a in rest)
            if has_force and targets_main:
                return "Blocked: force-pushing to main/master is disallowed."

        if self.role in REVIEWER_READONLY:
            if sub in REVIEWER_DANGEROUS_GIT:
                return f"Blocked: {self.role} may not commit, push, merge, or rebase."
            if sub == "reset" and "--hard" in rest:
                return f"Blocked: {self.role} may not hard-reset."
            if sub == "clean" and any(re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", a) or a == "--force" for a in rest):
                return f"Blocked: {self.role} may not force-clean."
        return None


def normalize_payload(payload):
    """Normalize Claude Code and Antigravity hook payloads to (dialect, kind, value, cwd, role, uv_override)."""
    if "toolCall" in payload and isinstance(payload["toolCall"], dict):
        tc = payload["toolCall"]
        name = (tc.get("name") or "").lower()
        args = tc.get("args") or {}
        cwd = payload.get("cwd") or ""
        role = role_name(payload.get("agent_type", ""))
        if name in ("run_command", "bash", "shell"):
            cmd = args.get("CommandLine") or args.get("command") or ""
            return "antigravity", "shell", cmd, cwd, role, payload.get("_uv_repo")
        if name in ("edit_file", "write_file", "multi_edit", "notebook_edit"):
            path = args.get("Path") or args.get("file_path") or args.get("path") or ""
            return "antigravity", "write", path, cwd, role, payload.get("_uv_repo")
        return "antigravity", "other", "", cwd, role, payload.get("_uv_repo")

    tool = payload.get("tool_name", "")
    inp = payload.get("tool_input") or {}
    cwd = payload.get("cwd") or ""
    role = role_name(payload.get("agent_type", ""))
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = inp.get("file_path") or inp.get("notebook_path") or ""
        return "claude", "write", path, cwd, role, payload.get("_uv_repo")
    if tool == "Bash":
        cmd = inp.get("command") or ""
        return "claude", "shell", cmd, cwd, role, payload.get("_uv_repo")
    return "claude", "other", "", cwd, role, payload.get("_uv_repo")


def check(payload, lookup=pypi_first_upload, now=None):
    _, kind, value, cwd, role, uv_override = normalize_payload(payload)
    in_subagent = bool(role and role != "main")

    if kind == "write":
        if role in REVIEWER_READONLY and not is_temp_path(value):
            return f"Blocked: {role} is read-only outside temporary worktrees under TMPDIR ({value})."
        if HARD_SECRET_FILE_RE.search(value):
            return f"Blocked: modifying production secret or private key file ({value}) is disallowed."
        if in_subagent and SECRET_FILE_RE.search(value):
            return f"Blocked: subagent may not modify secret/env file ({value})."
        return None

    if kind == "shell":
        if in_subagent and SECRET_BASH_RE.search(value):
            return "Blocked: subagent command references a real .env secret file."
        uv_repo = bool(cwd and os.path.isfile(os.path.join(repo_root(cwd), "uv.lock")))
        if uv_override is not None:
            uv_repo = bool(uv_override)
        return CommandGuard(role=role, uv_repo=uv_repo, lookup=lookup, now=now).check(value)

    return None


def main():
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description="Tool-agnostic agent safety guard.")
        parser.add_argument("--self-test", action="store_true")
        parser.add_argument("--check-cmd", help="Validate a shell command directly")
        parser.add_argument("--check-path", help="Validate a file write path directly")
        parser.add_argument("--cwd", default=os.getcwd())
        parser.add_argument("--role", default="")
        args = parser.parse_args()
        if args.self_test:
            self_test()
            return
        if args.check_cmd is not None:
            reason = check({"tool_name": "Bash", "tool_input": {"command": args.check_cmd}, "cwd": args.cwd, "agent_type": args.role})
        elif args.check_path is not None:
            reason = check({"tool_name": "Edit", "tool_input": {"file_path": args.check_path}, "cwd": args.cwd, "agent_type": args.role})
        else:
            return
        if reason:
            print(reason, file=sys.stderr)
            sys.exit(2)
        return

    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            return
    except ValueError:
        return

    dialect, *_ = normalize_payload(payload)
    reason = check(payload)
    if dialect == "antigravity":
        if reason:
            print(json.dumps({"decision": "deny", "reason": reason}))
        else:
            print("{}")
        return

    if reason:
        print(reason, file=sys.stderr)
        sys.exit(2)


def self_test():
    now = datetime(2026, 12, 22, tzinfo=UTC)
    known = {
        "requests": datetime(2011, 2, 14, tzinfo=UTC),
        "fresh-pkg": datetime(2026, 12, 12, tzinfo=UTC),
    }

    def lookup(name):
        if name == "offline":
            raise OSError
        return known.get(name)

    def chk(payload):
        return check(payload, lookup=lookup, now=now)

    # Antigravity payload normalization
    assert chk({"toolCall": {"name": "run_command", "args": {"CommandLine": "git add -A"}}}) == GIT_ADD_MSG
    assert chk({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push --force origin main"}}})
    assert chk({"toolCall": {"name": "run_command", "args": {"CommandLine": "pytest -q"}}}) is None
    assert chk({"toolCall": {"name": "edit_file", "args": {"Path": "/repo/.env.production"}}})
    assert chk({"toolCall": {"name": "write_file", "args": {"Path": "/repo/.env.example"}}}) is None

    # Read-only test-reviewer allows temp-dir probes, blocks repo edits and mutating git
    assert chk({"agent_type": "test-reviewer", "tool_name": "Edit", "tool_input": {"file_path": "/repo/app.py"}})
    assert chk({"agent_type": "test-reviewer", "tool_name": "Edit", "tool_input": {"file_path": "/tmp/probe/app.py"}}) is None
    assert chk({"agent_type": "test-reviewer", "tool_name": "Bash", "tool_input": {"command": "git worktree add /tmp/probe HEAD"}}) is None
    assert chk({"agent_type": "test-reviewer", "tool_name": "Bash", "tool_input": {"command": "git commit -m oops"}})

    # Secret and prod safety
    assert chk({"agent_type": "worker", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env"}})
    assert chk({"agent_type": "", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env.production"}})
    assert chk({"agent_type": "", "tool_name": "Edit", "tool_input": {"file_path": "/repo/key.pem"}})
    assert chk({"agent_type": "worker", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env.test"}}) is None
    assert chk({"agent_type": "worker", "tool_name": "Bash", "tool_input": {"command": "cat .env"}})
    assert chk({"agent_type": "worker", "tool_name": "Bash", "tool_input": {"command": "cat .env.test"}}) is None
    assert chk({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "git push --force origin main"}})
    assert chk({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "terraform apply -auto-approve"}})
    assert chk({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "kubectl apply --dry-run=client -f x.yaml"}}) is None

    # Blanket git add, hook bypasses, wrapper unwrapping, and uv/pip slopsquatting
    for bad in (
        "git add -A",
        "git add .",
        "git add ./",
        "git add :/",
        "git add '*'",
        "cd x && git add --all",
        "xargs -I{} git add -A",
        "find . -execdir git add --all +",
        "git commit --no-verify -m x",
        "git commit -nm x",
        "git commit -anm x",
        "git push --no-verify",
        "SKIP=ruff git commit -m x",
        "env SKIP=gitleaks git push",
        "export SKIP=mypy; git commit -m x",
        "git -c core.hooksPath=/dev/null commit -m x",
        "git config core.hooksPath /dev/null",
        "bash -c 'git commit -n -m x'",
        "eval 'git add -A'",
        "uv pip install x",
        "uv add no-such-pkg",
        "uv add --dev 'Fresh_Pkg>=1.0'",
    ):
        assert chk({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": bad}}), bad

    assert chk({"_uv_repo": True, "tool_name": "Bash", "tool_input": {"command": "pip install requests"}}) == PIP_MSG
    assert chk({"_uv_repo": True, "tool_name": "Bash", "tool_input": {"command": "python3 -m pip install x"}}) == PIP_MSG
    assert chk({"_uv_repo": True, "tool_name": "Bash", "tool_input": {"command": "uv run python -m pip install x"}}) == PIP_MSG
    assert chk({"_uv_repo": False, "tool_name": "Bash", "tool_input": {"command": "pip install requests"}}) is None

    for ok in (
        "git add src/a.py tests/test_a.py",
        'git commit -m "never use --no-verify, git add ., or SKIP="',
        "git commit -mnew",
        "git push -n origin main",
        "echo SKIP=x",
        "uv add requests",
        "uv add 'requests[socks]>=2' --group dev",
        "uv add offline",
        "uv add ./local-pkg git+https://github.com/a/b",
        "uv add --index https://example.com/simple private-pkg",
        "cat <<EOF\npip install x\ngit add .\nEOF",
        "find . -name '*.py' -exec ruff check {} +",
        "pytest -q",
    ):
        assert chk({"_uv_repo": True, "tool_name": "Bash", "tool_input": {"command": ok}}) is None, ok
    print("guard self-test passed")


if __name__ == "__main__":
    main()
