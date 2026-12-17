#!/usr/bin/env python3
"""Check a diff-review plan against its hunks.

Usage: check_plan.py <review-dir> [--max N]

Reads <review-dir>/hunks.json and <review-dir>/plan.json. Exits non-zero,
listing every problem, unless:
  * every hunk is in exactly one sitting, or in "skim";
  * no id is unknown;
  * no sitting has more than --max changed lines (default 400);
  * every sitting has a title and at least one hunk.
"""
import json
import os
import sys


def main():
    args = sys.argv[1:]
    limit = 400
    if "--max" in args:
        i = args.index("--max")
        limit = int(args[i + 1])
        del args[i : i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    d = args[0]
    hunks = {h["id"]: h for h in json.load(open(os.path.join(d, "hunks.json")))["hunks"]}
    plan = json.load(open(os.path.join(d, "plan.json")))

    problems, seen = [], {}
    sittings = plan.get("sittings") or []
    if not sittings:
        problems.append("plan has no sittings")
    groups = [(f"sitting {i + 1}", s) for i, s in enumerate(sittings)]
    if plan.get("skim"):
        groups.append(("skim", plan["skim"]))
    for name, s in groups:
        if name != "skim" and not str(s.get("title", "")).strip():
            problems.append(f"{name} has no title")
        ids = s.get("hunks") or []
        if not ids:
            problems.append(f"{name} has no hunks")
        size = 0
        for h in ids:
            if h not in hunks:
                problems.append(f"{name}: unknown hunk {h}")
                continue
            if h in seen:
                problems.append(f"{h} is in both {seen[h]} and {name}")
            seen[h] = name
            size += hunks[h]["changed"]
        if name != "skim" and size > limit:
            problems.append(f"{name} ({s.get('title', '')}) has {size} changed lines, over {limit}")
        if name != "skim":
            print(f"{name}: {size:>4} lines  {s.get('title', '')}")
    missing = [h for h in hunks if h not in seen]
    if missing:
        problems.append("not in any sitting: " + ", ".join(missing))
    if plan.get("skim"):
        print(f"skim:      {sum(hunks[h]['changed'] for h in plan['skim'].get('hunks', []) if h in hunks):>4} lines")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(" - " + p)
        sys.exit(1)
    print("plan OK")


if __name__ == "__main__":
    main()
