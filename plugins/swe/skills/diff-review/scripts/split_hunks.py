#!/usr/bin/env python3
"""Split a git diff into numbered hunks for diff-review.

Usage: split_hunks.py <repo> <base> <head> <review-dir> [--max-hunk N]

Writes <review-dir>/full.diff and <review-dir>/hunks.json, then prints a
short table of hunks (id, file, changed lines) for planning the sittings.
A hunk with more than --max-hunk changed lines (default 200) is cut into
pieces at blank lines where it can be, so no single hunk fills a sitting.
"""
import json
import os
import re
import subprocess
import sys

HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)$")


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, capture_output=True, text=True
    ).stdout


def parse(diff_text):
    files = []
    cur = None
    hunk = None
    old_no = new_no = 0
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            m = re.match(r"diff --git a/(.*) b/(.*)$", line)
            cur = {
                "old_path": m.group(1) if m else "",
                "path": m.group(2) if m else line[11:],
                "status": "modified",
                "binary": False,
                "hunks": [],
            }
            files.append(cur)
            hunk = None
            continue
        if cur is None:
            continue
        if hunk is None:
            if line.startswith("new file mode"):
                cur["status"] = "added"
            elif line.startswith("deleted file mode"):
                cur["status"] = "deleted"
            elif line.startswith("rename from "):
                cur["status"] = "renamed"
            elif line.startswith("Binary files "):
                cur["binary"] = True
        m = HUNK_RE.match(line)
        if m:
            old_no, new_no = int(m.group(1)), int(m.group(3))
            hunk = {"context": m.group(5).strip(), "lines": []}
            cur["hunks"].append(hunk)
            continue
        if hunk is None:
            continue
        if line.startswith("\\"):
            continue  # "\ No newline at end of file"
        kind = {"+": "add", "-": "del", " ": "ctx"}.get(line[:1])
        if kind is None:
            continue
        entry = {"t": kind, "s": line[1:]}
        if kind in ("del", "ctx"):
            entry["o"] = old_no
            old_no += 1
        if kind in ("add", "ctx"):
            entry["n"] = new_no
            new_no += 1
        hunk["lines"].append(entry)
    return files


def changed(lines):
    return sum(1 for l in lines if l["t"] != "ctx")


def cut(lines, max_changed):
    """Cut one hunk's lines into pieces of at most max_changed changed lines,
    preferring to cut just after a blank line."""
    pieces, start, count, last_blank = [], 0, 0, None
    for i, l in enumerate(lines):
        if l["t"] != "ctx":
            count += 1
        if l["s"].strip() == "":
            last_blank = i
        if count >= max_changed:
            end = last_blank + 1 if last_blank is not None and last_blank > start + 10 else i + 1
            pieces.append(lines[start:end])
            start = end
            count = changed(lines[start : i + 1])
            last_blank = None
    if start < len(lines):
        pieces.append(lines[start:])
    return [p for p in pieces if p]


def main():
    args = sys.argv[1:]
    max_hunk = 200
    if "--max-hunk" in args:
        i = args.index("--max-hunk")
        max_hunk = int(args[i + 1])
        del args[i : i + 2]
    if len(args) != 4:
        sys.exit(__doc__)
    repo, base, head, out = args
    os.makedirs(out, exist_ok=True)
    diff_text = git(repo, "diff", "--no-color", "--no-ext-diff", "-U3", "-M", f"{base}...{head}")
    with open(os.path.join(out, "full.diff"), "w") as f:
        f.write(diff_text)

    hunks = []
    for fi in parse(diff_text):
        if fi["binary"] or not fi["hunks"]:
            hunks.append({
                "id": f"h{len(hunks) + 1}", "path": fi["path"], "old_path": fi["old_path"],
                "status": fi["status"], "binary": fi["binary"], "context": "",
                "part": None, "changed": 0, "lines": [],
            })
            continue
        for h in fi["hunks"]:
            pieces = cut(h["lines"], max_hunk) if changed(h["lines"]) > max_hunk else [h["lines"]]
            for k, piece in enumerate(pieces):
                hunks.append({
                    "id": f"h{len(hunks) + 1}", "path": fi["path"], "old_path": fi["old_path"],
                    "status": fi["status"], "binary": False, "context": h["context"],
                    "part": f"{k + 1}/{len(pieces)}" if len(pieces) > 1 else None,
                    "changed": changed(piece), "lines": piece,
                })

    meta = {
        "repo": os.path.abspath(repo), "base": base, "head": head,
        "base_sha": git(repo, "rev-parse", base).strip(),
        "head_sha": git(repo, "rev-parse", head).strip(),
        "total_changed": sum(h["changed"] for h in hunks),
        "hunks": hunks,
    }
    with open(os.path.join(out, "hunks.json"), "w") as f:
        json.dump(meta, f)

    print(f"{len(hunks)} hunks, {meta['total_changed']} changed lines")
    for h in hunks:
        first = next((l for l in h["lines"] if l["t"] != "ctx"), None)
        where = first.get("n", first.get("o")) if first else "-"
        part = f" part {h['part']}" if h["part"] else ""
        tag = " BINARY" if h["binary"] else (f" {h['status'].upper()}" if h["status"] != "modified" else "")
        print(f"{h['id']}\t{h['changed']}\t{h['path']}:{where}{part}{tag}\t{h['context'][:60]}")


if __name__ == "__main__":
    main()
