#!/usr/bin/env python3
"""Context for the swe plugin's sessions.

    context.py prd          print the project's PRD (a SessionStart hook)
    context.py story        print the story of the current story/<issue>-<slug> branch (a SessionStart hook)
    context.py fetch <n>    fetch issue <n> into the cache and summarise it (the start skill)

The PRD is $SWE_PRD, or else the one file in docs/prd/. The story comes from the cache in
.swe/stories/<n>.md, fetched with `gh issue view` when there is none. Claude Code shows a hook's output
only up to 10,000 characters, and past that shows a path Claude is never told to read, so each text is cut
at 9,500 characters with a line saying where the rest is.
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys

LIMIT = 9500
ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
CACHE = os.path.join(ROOT, ".swe", "stories")


def cut(text, path):
    if len(text) <= LIMIT:
        return text
    return text[:LIMIT] + f"\n\n[Truncated: read `{path}` in full before you start.]"


def prd_path():
    if os.environ.get("SWE_PRD"):
        p = os.path.join(ROOT, os.environ["SWE_PRD"])
        return [p] if os.path.isfile(p) else []
    return sorted(glob.glob(os.path.join(ROOT, "docs", "prd", "*.md")))


def title(text):
    m = re.search(r"^# (.+)$", text, re.M)
    return m.group(1).strip() if m else "untitled"


def prd():
    paths = prd_path()
    if len(paths) > 1:
        rel = ", ".join(os.path.relpath(p, ROOT) for p in paths)
        print(f"This project has several PRDs: {rel}. Read the one the current story covers before you start.")
    elif paths:
        text = open(paths[0], encoding="utf-8").read()
        rel = os.path.relpath(paths[0], ROOT)
        print(f"The project's PRD, from `{rel}`. Its constraints (C-n) hold for every story.\n\n" + cut(text, rel))


def git(*args):
    p = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def exclude_cache():
    """Keep the cache out of git without touching the project's .gitignore."""
    info = git("rev-parse", "--git-path", "info/exclude")
    if not info:
        return
    path = info if os.path.isabs(info) else os.path.join(ROOT, info)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    have = open(path).read() if os.path.exists(path) else ""
    if ".swe/" not in have.split():
        with open(path, "a") as f:
            f.write(("" if have.endswith("\n") or not have else "\n") + ".swe/\n")


def fetch(n):
    """Fetch issue n into the cache. Returns its path, or raises RuntimeError."""
    try:
        p = subprocess.run(["gh", "issue", "view", str(n), "--json", "number,title,body,url"],
                           cwd=ROOT, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise RuntimeError(f"gh failed: {e}")
    if p.returncode != 0:
        raise RuntimeError((p.stderr or p.stdout).strip()[-300:] or "gh failed")
    issue = json.loads(p.stdout)
    os.makedirs(CACHE, exist_ok=True)
    exclude_cache()
    path = os.path.join(CACHE, f"{n}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# #{issue['number']} {issue['title']}\n\n{issue['url']}\n\n{issue['body']}\n")
    return path


def criteria(text):
    return re.findall(r"^#{2,4}\s+(AC-\d+)", text, re.M)


def story():
    m = re.match(r"story/(\d+)-", git("rev-parse", "--abbrev-ref", "HEAD"))
    if not m:
        return
    n = m.group(1)
    path = os.path.join(CACHE, f"{n}.md")
    if not os.path.exists(path):
        try:
            path = fetch(n)
        except RuntimeError as e:
            print(f"This branch is for story #{n}, but it could not be fetched ({e}). Run /swe:start {n}.")
            return
    text = open(path, encoding="utf-8").read()
    when = datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M")
    rel = os.path.relpath(path, ROOT)
    print(f"The story this branch builds, cached {when} (run /swe:start {n} to refresh it). "
          f"Its acceptance criteria are what this work must make true.\n\n" + cut(text, rel))


def start(n):
    try:
        path = fetch(n)
    except RuntimeError as e:
        print(f"Could not fetch issue #{n}: {e}")
        return 1
    text = open(path, encoding="utf-8").read()
    acs = criteria(text)
    words = re.sub(r"[^a-z0-9]+", " ", title(text).split(" ", 1)[-1].lower()).split()
    if words[:1] == ["draft"]:
        words = words[1:]
    slug = ""
    for w in words:  # whole words, up to 40 characters
        if len(slug) + len(w) + 1 > 41:
            break
        slug = f"{slug}-{w}" if slug else w
    paths = prd_path()
    print(f"Story: {title(text)}")
    print(f"Criteria: {len(acs)}" + (f" ({', '.join(acs)})" if acs else ""))
    print(f"Branch: story/{n}-{slug}")
    print("PRD: " + (", ".join(f"{title(open(p, encoding='utf-8').read())} ({os.path.relpath(p, ROOT)})"
                                for p in paths) or "none"))
    print(f"Cached: {os.path.relpath(path, ROOT)}, {len(text)} characters")
    return 0


def main(argv):
    if argv[:1] == ["prd"]:
        prd()
    elif argv[:1] == ["story"]:
        story()
    elif argv[:1] == ["fetch"] and len(argv) == 2 and argv[1].lstrip("#").isdigit():
        return start(argv[1].lstrip("#"))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
