#!/usr/bin/env python3
"""Claude Code SessionStart and SubagentStart hook for swe.

Loads optional repository settings (`.swe.json` or a `## swe` block in `CLAUDE.md`)
and indexes active ADRs across standard ADR directories (`docs/adr`, `doc/adr`,
`docs/decisions`, `doc/architecture/decisions`, `adr`, or a configured `adr_dir`).

In default mode (SessionStart), prints plain text to stdout.
With `--subagent` (SubagentStart), emits JSON `hookSpecificOutput.additionalContext`
so subagents receive repo settings, active ADRs, and exact paths to shared plugin
references without duplicating prose in agent prompts.

Run with `--self-test` to verify all behaviors.
"""
import json
import os
import re
import subprocess
import sys

MAX = 40
SUPERSEDED = re.compile(r"^\W*(status\W*)?superseded\b", re.M | re.I)
NOT_ADR = re.compile(r"^(readme|index)\.md$|template", re.I)
DEFAULT_ADR_DIRS = (
    os.path.join("docs", "adr"),
    os.path.join("doc", "adr"),
    os.path.join("docs", "decisions"),
    os.path.join("doc", "architecture", "decisions"),
    "adr",
)
STRING_KEYS = (
    "mode",
    "ownership",
    "adr_dir",
    "fast_check_cmd",
    "post_edit_cmd",
    "ci_check_cmd",
    "mutation_cmd",
    "second_review",
)
BOOL_KEYS = ("stop_check",)
INT_KEYS = ("pr_diff_cap",)
ALL_SCALAR_KEYS = STRING_KEYS + BOOL_KEYS + INT_KEYS
PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def repo_root(cwd):
    try:
        out = subprocess.run(
            ["git", "-C", cwd, "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return out.stdout.strip() or cwd
    except (OSError, subprocess.SubprocessError):
        return cwd


def _parse_bool(val):
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        low = val.strip().lower()
        if low in ("true", "yes", "on", "1"):
            return True
        if low in ("false", "no", "off", "0"):
            return False
    return None


def _parse_int(val):
    if isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    if isinstance(val, str) and val.strip().isdigit():
        return int(val.strip())
    return None


def _check_supports_full(check_script):
    try:
        return "--full" in open(check_script, encoding="utf-8", errors="replace").read()
    except OSError:
        return False


def load_config(top):
    cfg = {}
    swe_json = os.path.join(top, ".swe.json")
    if os.path.isfile(swe_json):
        try:
            data = json.load(open(swe_json, encoding="utf-8"))
            if isinstance(data, dict):
                for k in STRING_KEYS:
                    v = data.get(k)
                    if isinstance(v, str) and v.strip():
                        cfg[k] = v.strip()
                for k in BOOL_KEYS:
                    b = _parse_bool(data.get(k))
                    if b is not None:
                        cfg[k] = b
                for k in INT_KEYS:
                    n = _parse_int(data.get(k))
                    if n is not None and n >= 0:
                        cfg[k] = n
                pe = data.get("post_edit")
                if isinstance(pe, dict):
                    cleaned = {
                        str(pat).strip(): str(cmd).strip()
                        for pat, cmd in pe.items()
                        if isinstance(pat, str) and isinstance(cmd, str) and pat.strip() and cmd.strip()
                    }
                    if cleaned:
                        cfg["post_edit"] = cleaned
        except (OSError, ValueError):
            pass

    if not cfg:
        claude_md = os.path.join(top, "CLAUDE.md")
        if os.path.isfile(claude_md):
            try:
                text = open(claude_md, encoding="utf-8", errors="replace").read()
            except OSError:
                text = ""
            m = re.search(r"^##\s+swe\s*$([\s\S]*?)(?:^##\s|\Z)", text, re.M | re.I)
            if m:
                for line in m.group(1).splitlines():
                    kv = re.match(r"^\s*[-*]?\s*([a-z_]+)\s*:\s*`?([^`\n]+?)`?\s*$", line, re.I)
                    if not kv:
                        continue
                    key, val = kv.group(1).lower(), kv.group(2).strip()
                    if key in STRING_KEYS and val:
                        cfg[key] = val
                    elif key in BOOL_KEYS:
                        b = _parse_bool(val)
                        if b is not None:
                            cfg[key] = b
                    elif key in INT_KEYS:
                        n = _parse_int(val)
                        if n is not None and n >= 0:
                            cfg[key] = n

    check_script = os.path.join(top, "check")
    if os.path.isfile(check_script) and os.access(check_script, os.X_OK):
        if "fast_check_cmd" not in cfg:
            cfg["fast_check_cmd"] = "./check"
        if "ci_check_cmd" not in cfg:
            cfg["ci_check_cmd"] = "./check --full" if _check_supports_full(check_script) else "./check"
    return cfg


def has_repo_hook(top, event_name, command_pattern=None):
    """Return True if the repository defines a repo-local Claude hook for event_name.

    When command_pattern is provided, matches only if at least one hook command or
    matcher under event_name matches the regex pattern.
    """
    for name in ("settings.json", "settings.local.json"):
        path = os.path.join(top, ".claude", name)
        if not os.path.isfile(path):
            continue
        try:
            data = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        hooks = data.get("hooks") if isinstance(data, dict) else None
        entries = hooks.get(event_name) if isinstance(hooks, dict) else None
        if not entries:
            continue
        if command_pattern is None:
            return True
        rx = re.compile(command_pattern, re.I)
        for entry in entries if isinstance(entries, list) else []:
            if not isinstance(entry, dict):
                continue
            if rx.search(str(entry.get("matcher") or "")):
                return True
            for h in entry.get("hooks") or []:
                if isinstance(h, dict) and rx.search(str(h.get("command") or "")):
                    return True
    return False


def heading(text):
    fenced = False
    for line in text.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("# "):
            return line[2:].strip()
    return ""


def find_adr_dirs(top, cfg):
    configured = cfg.get("adr_dir")
    candidates = [configured] if configured else list(DEFAULT_ADR_DIRS)
    found = []
    for rel in candidates:
        full = os.path.join(top, rel)
        if os.path.isdir(full):
            found.append((rel, full))
            if not configured:
                break
    return found


def index(top, cfg=None):
    cfg = cfg if cfg is not None else load_config(top)
    rows = []
    dirs = find_adr_dirs(top, cfg)
    for _, base in dirs:
        for d, _, files in os.walk(base):
            for f in sorted(files):
                if not f.endswith(".md") or NOT_ADR.search(f):
                    continue
                path = os.path.join(d, f)
                try:
                    text = open(path, encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
                if SUPERSEDED.search(text):
                    continue
                title = heading(text) or f[:-3]
                rows.append(f"- {title}: {os.path.relpath(path, top)}")
    rel_dir = dirs[0][0] if dirs else (cfg.get("adr_dir") or "docs/adr")
    return sorted(rows, key=lambda r: r.rsplit(": ", 1)[1]), rel_dir


def render_config(cfg):
    if not cfg:
        return ""
    parts = []
    for k in ALL_SCALAR_KEYS:
        if k in cfg:
            v = str(cfg[k]).lower() if isinstance(cfg[k], bool) else str(cfg[k])
            parts.append(f"{k}={v}")
    if "post_edit" in cfg:
        parts.append(f"post_edit={len(cfg['post_edit'])} pattern(s)")
    return "Repo swe config: " + " · ".join(parts) if parts else ""


def render_adrs(rows, rel_dir):
    if not rows:
        return ""
    lines = [
        f"Decisions in force ({rel_dir}/). Read the one that applies before choosing "
        "a library, a data shape or a boundary:"
    ] + rows[:MAX]
    if len(rows) > MAX:
        lines.append(f"- and {len(rows) - MAX} more under {rel_dir}/")
    return "\n".join(lines)


def render_subagent_refs(agent_type):
    role = (agent_type or "").split(":")[-1]
    refs = []
    if role in ("code-writer", "test-reviewer"):
        ver = os.path.join(PLUGIN_ROOT, "skills", "pair-programming", "references", "verification.md")
        if os.path.isfile(ver):
            refs.append(f"Shared testing & verification standard (read before writing or reviewing tests): {ver}")
    elif role == "spike-runner":
        pb = os.path.join(PLUGIN_ROOT, "skills", "spike", "references", "playbooks.md")
        if os.path.isfile(pb):
            refs.append(f"Domain spike playbooks (read only the section matching your spike kind): {pb}")
    return "\n".join(refs)


def build_context(cwd, agent_type=None):
    top = repo_root(cwd)
    cfg = load_config(top)
    rows, rel_dir = index(top, cfg)
    blocks = [
        render_config(cfg),
        render_adrs(rows, rel_dir),
        render_subagent_refs(agent_type) if agent_type is not None else "",
    ]
    return "\n\n".join(b for b in blocks if b)


def main():
    subagent = "--subagent" in sys.argv[1:]
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            payload = {}
    except ValueError:
        payload = {}
    cwd = payload.get("cwd") or os.getcwd()
    agent_type = payload.get("agent_type", "") if subagent else None
    out = build_context(cwd, agent_type=agent_type)
    if not out:
        return
    if subagent:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "SubagentStart",
                "additionalContext": out,
            }
        }))
    else:
        print(out)


def self_test():
    import tempfile

    with tempfile.TemporaryDirectory() as t:
        rows, rel = index(t, {})
        assert render_adrs(rows, rel) == "", "no adr dir prints nothing"

        # Auto-detect non-standard docs/decisions/
        dec = os.path.join(t, "docs", "decisions")
        os.makedirs(dec)
        open(os.path.join(dec, "001-postgres.md"), "w").write("# Use Postgres\n")
        rows, rel = index(t, {})
        assert rel == os.path.join("docs", "decisions"), rel
        assert "- Use Postgres: docs/decisions/001-postgres.md" in render_adrs(rows, rel)

        # Standard docs/adr/ + superseded filtering + MAX cap
        a = os.path.join(t, "docs", "adr", "architecture")
        os.makedirs(a)
        open(os.path.join(a, "use-redis.md"), "w").write("# Use Redis\n\n**Supersedes:** none.\n")
        open(os.path.join(a, "use-memcached.md"), "w").write("# Use Memcached\n\n**Superseded by:** docs/adr/architecture/use-redis.md\n")
        open(os.path.join(a, "notes.txt"), "w").write("# Not an ADR\n")
        open(os.path.join(a, "README.md"), "w").write("# Index\n")
        open(os.path.join(a, "0000-template.md"), "w").write("# Template\n")
        open(os.path.join(a, "0002-nygard.md"), "w").write("# Old\n\n## Status\n\nSuperseded by [3](0003.md)\n")
        open(os.path.join(a, "0003-status.md"), "w").write("# Older\nStatus: superseded by 0004\n")
        open(os.path.join(a, "fenced.md"), "w").write("```text\n# not this\n```\n# Fenced title\n**Supersedes:** none.\n")
        rows, rel = index(t, {})
        out = render_adrs(rows, rel)
        assert "- Use Redis: docs/adr/architecture/use-redis.md" in out, out
        for gone in ("Memcached", "Not an ADR", "Index", "Template", "Old", "not this"):
            assert gone not in out, (gone, out)
        assert "- Fenced title: docs/adr/architecture/fenced.md" in out, out

        # Config loading from .swe.json including booleans, ints, and post_edit map
        open(os.path.join(t, ".swe.json"), "w").write(json.dumps({
            "mode": "solo",
            "ownership": "owned",
            "adr_dir": "docs/decisions",
            "fast_check_cmd": "pytest -q",
            "stop_check": True,
            "pr_diff_cap": 500,
            "second_review": "off",
            "post_edit": {"*.py": "ruff check {file}", "pyproject.toml": "uv lock --check"},
        }))
        cfg = load_config(t)
        assert cfg["mode"] == "solo" and cfg["stop_check"] is True and cfg["pr_diff_cap"] == 500
        assert cfg["second_review"] == "off" and len(cfg["post_edit"]) == 2
        rendered = render_config(cfg)
        assert "stop_check=true" in rendered and "post_edit=2 pattern(s)" in rendered
        rows, rel = index(t, cfg)
        assert rel == "docs/decisions" and len(rows) == 1

        # CLAUDE.md fallback when .swe.json removed
        os.remove(os.path.join(t, ".swe.json"))
        open(os.path.join(t, "CLAUDE.md"), "w").write(
            "# App\n\n## swe\n- mode: team\n- fast_check_cmd: `npm test`\n- stop_check: true\n- pr_diff_cap: 300\n"
        )
        cfg = load_config(t)
        assert cfg["mode"] == "team" and cfg["fast_check_cmd"] == "npm test"
        assert cfg["stop_check"] is True and cfg["pr_diff_cap"] == 300

        # Executable ./check auto-detects fast_check_cmd and ci_check_cmd (--full when supported)
        os.remove(os.path.join(t, "CLAUDE.md"))
        chk = os.path.join(t, "check")
        open(chk, "w").write("#!/bin/sh\n[ \"$1\" = --full ] && exit 0\nexit 0\n")
        os.chmod(chk, 0o755)
        cfg = load_config(t)
        assert cfg["fast_check_cmd"] == "./check" and cfg["ci_check_cmd"] == "./check --full", cfg

        # Repo-local hook detection (plain and pattern-filtered)
        assert not has_repo_hook(t, "PostToolUse")
        os.makedirs(os.path.join(t, ".claude"), exist_ok=True)
        open(os.path.join(t, ".claude", "settings.json"), "w").write(json.dumps({
            "hooks": {
                "PostToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "true"}]}],
                "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "python3 gate.py pr"}]}],
            }
        }))
        assert has_repo_hook(t, "PostToolUse") and not has_repo_hook(t, "SubagentStop")
        assert has_repo_hook(t, "PreToolUse", r"\bgate\.py\s+pr\b")
        assert not has_repo_hook(t, "PreToolUse", r"\bunrelated\b")

        # MAX truncation check
        for i in range(MAX + 2):
            open(os.path.join(a, f"d{i:02}.md"), "w").write(f"# D{i}\n")
        rows, rel = index(t, {})
        out = render_adrs(rows, rel)
        assert out.endswith("- and 4 more under docs/adr/"), out

        # Subagent context builds cleanly
        open(os.path.join(t, "CLAUDE.md"), "w").write("# App\n\n## swe\n- mode: team\n")
        ctx = build_context(t, agent_type="swe:code-writer")
        assert "Repo swe config: mode=team" in ctx
        assert "Decisions in force (docs/adr/)" in ctx
        assert "verification.md" in ctx
    print("adr_index self-test passed")


if __name__ == "__main__":
    self_test() if sys.argv[1:] == ["--self-test"] else main()
