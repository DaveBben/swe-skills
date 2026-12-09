#!/usr/bin/env python3
"""Prepare the second judge's blind inputs for experiment 2, from the main workflow's saved return value.

Run: python3 blind_findings.py <workflow output json>
Per seeded branch it writes keys/<task>/seed/blind-P.txt and blind-Q.txt: each arm's finding lines, with the arm's
name, the reviewers' ids and the report order removed. blind.map.json says which letter is which arm."""
import hashlib, json, sys

K = "/tmp/swe-exp/keys"
res = json.load(open(sys.argv[1]))
res = res.get("result", res) if isinstance(res, dict) else res
skip = ("findings:", "dropped", "not judged", "tests:")
lines = lambda txt: [l.strip() for l in txt.splitlines() if l.count("|") >= 5 and not l.lower().startswith(skip)]
n = 0
for r in res:
    e = r.get("exp2")
    if not e or not e.get("seeded") or not e.get("cr"):
        continue
    iid = r["iid"]
    arms = {"sep": lines(e["cr"]) + lines(e["tr"]), "cb": lines(e["cb"])}
    flip = int(hashlib.sha256(("j2" + iid).encode()).hexdigest(), 16) % 2
    names = {"sep": "PQ"[flip], "cb": "PQ"[1 - flip]}
    for arm, ls in arms.items():
        ls = sorted(ls, key=lambda l: hashlib.sha256(l.encode()).hexdigest())       # a fixed order that hides the reviewer
        open(f"{K}/{iid}/seed/blind-{names[arm]}.txt", "w").write(
            "\n".join(f"R{i + 1}|" + l.split("|", 1)[1] for i, l in enumerate(ls)) + "\n")
    json.dump(names, open(f"{K}/{iid}/seed/blind.map.json", "w"))
    for arm in ("cr", "tr", "cb"):
        open(f"{K}/{iid}/seed/review-{arm}.txt", "w").write(e[arm])
    n += 1
print(n, "branches prepared")
