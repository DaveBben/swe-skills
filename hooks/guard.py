#!/usr/bin/env python3
"""Tool-agnostic PreToolUse workflow safety rail (stdlib-only).

Supports:
  - Claude Code / Codex / DeepSeek Harness (`tool_name`/`tool_input`; exit 2 + stderr on block)
  - Antigravity hooks (`toolCall`; exit 0 + `{"decision":"deny","reason":...}` on block)
  - Standalone CLI (`--check-cmd "..."` or `--check-path "..."`, exit 2 + stderr on block;
    also used by the thin `hooks/pi-guard.ts` and `hooks/opencode-guard.ts` shims)

This is a convenience workflow rail, not a security boundary—pair it with OS
sandboxing and native tool permissions for real blast-radius isolation.

Blocks (with POSIX shlex parsing + wrapper unwrapping through env, timeout,
bash -c, eval, xargs, find -exec):
  - Force-pushing to main/master.
  - Blanket `git add -A`, `--all`, `.`, `./`, `:/`, or `*`.
  - Git/pre-commit hook bypasses (`--no-verify`, `git commit -n`, `SKIP=`, `core.hooksPath`).
  - Destructive live-infra commands (`terraform apply/destroy`, `kubectl apply/delete/patch/replace`,
    `helm install/upgrade/uninstall`, `DROP DATABASE`) without `--dry-run`/`plan`.
  - Secret file edits (`.env.prod*`, `id_rsa`, `id_ed25519`, `*.pem`; plus any real `.env` in
    subagents when `agent_type` is present, allowing `.env.example`/`.sample`/`.template`/`.test`/`.ci`/`.dist`).
  - Read-only `code-reviewer` and `test-reviewer` (Claude Code / CLI `--role`; Antigravity does not
    pass `agent_type`): blocks repo edits outside TMPDIR and mutating git commands.

Run with `--self-test` to verify all rules.
"""
import argparse
import json
import os
import re
import shlex
import sys
import tempfile
from pathlib import Path

REVIEWER_READONLY = {"code-reviewer", "test-reviewer"}

GIT_ADD_MSG = (
    "Blocked: do not stage with `git add -A`, `--all`, `.`, or `*`—a blanket add sweeps "
    "in scratch files and secrets. Stage explicit paths: `git add path/one path/two`."
)
NO_VERIFY_MSG = (
    "Blocked: do not skip git or pre-commit hooks (--no-verify, git commit -n, SKIP=, "
    "core.hooksPath). Fix what the hooks report, then commit normally."
)
INFRA_MSG = (
    "Blocked: destructive or live-infrastructure command requires manual execution outside agent guard."
)

HEREDOC = re.compile(r"""<<-?\s*['"]?(\w+)['"]?[^\n]*\n.*?\n\1\b""", re.DOTALL)
OPERATOR_CHARS = ";&|()\n"
REDIRECT_CHARS = "<>&"
PLAIN_WRAPPERS = {"env", "nohup", "time", "exec", "command", "nice", "sudo", "caffeinate"}
SHELLS = {"bash", "sh", "zsh", "dash"}
XARGS_VALUE_FLAGS = {
    "-I", "-i", "--replace", "-n", "--max-args", "-L", "--max-lines",
    "-P", "--max-procs", "-s", "--max-chars", "-E", "-e", "--eof",
    "-d", "--delimiter", "-a", "--arg-file",
}
WHOLE_TREE = {".", ":", "*", ":/*"}
COMMIT_VALUE_LETTERS = re.compile(r"[mFCct]")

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


def role_name(agent_type):
    return (agent_type or "").split(":")[-1].strip().lower()


def is_temp_path(path):
    if not path:
        return False
    norm = os.path.realpath(path) if os.path.exists(path) else os.path.abspath(path)
    tmp_roots = {os.path.realpath("/tmp"), os.path.realpath(tempfile.gettempdir()), "/tmp"}
    return any(norm == r or norm.startswith(r + os.sep) for r in tmp_roots)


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
    def __init__(self, role=""):
        self.role = role

    def check(self, command):
        cmds = list(parse_commands(command))
        if DROP_DB_RE.search(command) and "--dry-run" not in command:
            programs = {Path(after_options(w)[0]).name for w in cmds if after_options(w)}
            if programs - {"git"}:
                return INFRA_MSG
        for words in cmds:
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
        if program == "git":
            return self.git_reason(args)
        if program in PROD_DANGER_SUBCMDS:
            sub = next((a for a in args if not a.startswith("-")), "")
            dry = any(a == "--dry-run" or a.startswith("--dry-run=") or a == "plan" for a in args)
            if sub in PROD_DANGER_SUBCMDS[program] and not dry:
                return INFRA_MSG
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
    """Normalize Claude Code, Codex, and Antigravity hook payloads to (dialect, kind, value, role)."""
    role = role_name(payload.get("agent_type", ""))
    if "toolCall" in payload and isinstance(payload["toolCall"], dict):
        tc = payload["toolCall"]
        name = (tc.get("name") or "").lower()
        args = tc.get("args") or {}
        if name in ("run_command", "bash", "shell", "shell_command", "local_shell"):
            return "antigravity", "shell", args.get("CommandLine") or args.get("command") or args.get("cmd") or "", role
        if name in ("edit_file", "write_file", "multi_edit", "notebook_edit", "edit", "write"):
            return "antigravity", "write", args.get("Path") or args.get("file_path") or args.get("filePath") or args.get("path") or "", role
        return "antigravity", "other", "", role

    tool = (payload.get("tool_name") or "").lower()
    inp = payload.get("tool_input") or {}
    if tool in ("edit", "write", "multiedit", "multi_edit", "notebookedit", "notebook_edit", "edit_file", "write_file"):
        return "claude", "write", inp.get("file_path") or inp.get("filePath") or inp.get("notebook_path") or inp.get("path") or "", role
    if tool in ("bash", "shell", "shell_command", "local_shell", "run_command"):
        return "claude", "shell", inp.get("command") or inp.get("cmd") or "", role
    return "claude", "other", "", role


def check(payload):
    _, kind, value, role = normalize_payload(payload)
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
        return CommandGuard(role=role).check(value)

    return None


def main():
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description="Tool-agnostic agent safety guard.")
        parser.add_argument("--self-test", action="store_true")
        parser.add_argument("--check-cmd", help="Validate a shell command directly")
        parser.add_argument("--check-path", help="Validate a file write path directly")
        parser.add_argument("--role", default="")
        args = parser.parse_args()
        if args.self_test:
            self_test()
            return
        if args.check_cmd is not None:
            reason = check({"tool_name": "Bash", "tool_input": {"command": args.check_cmd}, "agent_type": args.role})
        elif args.check_path is not None:
            reason = check({"tool_name": "Edit", "tool_input": {"file_path": args.check_path}, "agent_type": args.role})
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
        print(json.dumps({"decision": "deny", "reason": reason}) if reason else "{}")
        return

    if reason:
        print(reason, file=sys.stderr)
        sys.exit(2)


def self_test():
    # Antigravity payload normalization
    assert check({"toolCall": {"name": "run_command", "args": {"CommandLine": "git add -A"}}}) == GIT_ADD_MSG
    assert check({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push --force origin main"}}})
    assert check({"toolCall": {"name": "run_command", "args": {"CommandLine": "pytest -q"}}}) is None
    assert check({"toolCall": {"name": "edit_file", "args": {"Path": "/repo/.env.production"}}})
    assert check({"toolCall": {"name": "write_file", "args": {"Path": "/repo/.env.example"}}}) is None

    # Codex / generic shell & write payload normalization
    assert check({"tool_name": "shell_command", "tool_input": {"cmd": "git add -A"}}) == GIT_ADD_MSG
    assert check({"tool_name": "write_file", "tool_input": {"path": "/repo/.env.production"}})
    assert check({"tool_name": "edit", "tool_input": {"filePath": "/repo/.env.example"}}) is None

    # Read-only reviewers allow temp-dir probes, block repo edits and mutating git
    assert check({"agent_type": "swe:code-reviewer", "tool_name": "Edit", "tool_input": {"file_path": "/repo/app.py"}})
    assert check({"agent_type": "code-reviewer", "tool_name": "Bash", "tool_input": {"command": "git push origin feature"}})
    assert check({"agent_type": "test-reviewer", "tool_name": "Edit", "tool_input": {"file_path": "/repo/app.py"}})
    assert check({"agent_type": "test-reviewer", "tool_name": "Edit", "tool_input": {"file_path": "/tmp/probe/app.py"}}) is None
    assert check({"agent_type": "test-reviewer", "tool_name": "Bash", "tool_input": {"command": "git worktree add /tmp/probe HEAD"}}) is None
    assert check({"agent_type": "test-reviewer", "tool_name": "Bash", "tool_input": {"command": "git commit -m oops"}})

    # Secret and live-infra safety
    assert check({"agent_type": "worker", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env"}})
    assert check({"agent_type": "", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env.production"}})
    assert check({"agent_type": "", "tool_name": "Edit", "tool_input": {"file_path": "/repo/key.pem"}})
    assert check({"agent_type": "worker", "tool_name": "Edit", "tool_input": {"file_path": "/repo/.env.test"}}) is None
    assert check({"agent_type": "worker", "tool_name": "Bash", "tool_input": {"command": "cat .env"}})
    assert check({"agent_type": "worker", "tool_name": "Bash", "tool_input": {"command": "cat .env.test"}}) is None
    assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "git push --force origin main"}})
    assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "terraform apply -auto-approve"}})
    assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "kubectl apply --dry-run=client -f x.yaml"}}) is None
    assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": "psql -c 'DROP DATABASE prod'"}})

    # Blanket git add, hook bypasses, and wrapper unwrapping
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
    ):
        assert check({"agent_type": "", "tool_name": "Bash", "tool_input": {"command": bad}}), bad

    for ok in (
        "git add src/a.py tests/test_a.py",
        'git commit -m "never use --no-verify, git add ., SKIP=, or DROP DATABASE"',
        "git commit -mnew",
        "git push -n origin main",
        "echo SKIP=x",
        "cat <<EOF\ngit add .\nEOF",
        "find . -name '*.py' -exec ruff check {} +",
        "pytest -q",
    ):
        assert check({"tool_name": "Bash", "tool_input": {"command": ok}}) is None, ok
    print("guard self-test passed")


if __name__ == "__main__":
    main()
