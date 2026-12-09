#!/usr/bin/env python3
"""Build data/pro.json, the task table exp.py reads, from the SWE-bench Pro public set.

Run: uv run --with pyarrow --with pandas python prepare_data.py [root, default /tmp/swe-exp]
It keeps the Python repositories, shuffles them with seed 7 and names each task <repo prefix>-<first 8 of its commit>.
The shuffled order is the order candidates are tried in."""
import json, os, random, re, sys, urllib.request
import pandas as pd

ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/swe-exp"
URL = "https://huggingface.co/api/datasets/ScaleAI/SWE-bench_Pro/parquet/default/test/0.parquet"
SHORT = {"ansible/ansible": "ans", "internetarchive/openlibrary": "ol", "qutebrowser/qutebrowser": "qute"}

os.makedirs(ROOT + "/data", exist_ok=True)
src = ROOT + "/data/pro-default.parquet"
if not os.path.exists(src):
    urllib.request.urlretrieve(URL, src)
d = pd.read_parquet(src)
rows = d[d.repo_language == "python"].to_dict("records")
random.Random(7).shuffle(rows)
out = {}
for r in rows:
    key = f"{SHORT[r['repo']]}-{re.search(r'-([0-9a-f]{40})', r['instance_id']).group(1)[:8]}"
    assert key not in out
    for f in ("fail_to_pass", "pass_to_pass", "selected_test_files_to_run"):     # stored as JSON or as a Python literal
        r[f] = json.loads(r[f]) if r[f].strip().startswith("[") and '"' in r[f] else eval(r[f])
    r["hard"] = bool(r["hard"])
    out[key] = r
json.dump(out, open(ROOT + "/data/pro.json", "w"), indent=1)
print(len(out), "tasks; first candidates:", " ".join(list(out)[:5]))
