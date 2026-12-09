#!/usr/bin/env python3
"""Statistics for the separation experiment. Run: uv run --with scipy --with numpy python analyze.py [task ids to leave out]"""
import json, os, sys
import numpy as np
from scipy import stats

K = "/tmp/swe-exp/keys"
skip = set(sys.argv[1:])
rng = np.random.default_rng(7)


def paired(name, a, b, la="separate", lb="same"):
    """Paired difference a - b over tasks: means, bootstrap 95% interval, Wilcoxon signed-rank."""
    a, b = np.array(a, float), np.array(b, float)
    d = a - b
    boot = [rng.choice(d, len(d)).mean() for _ in range(10000)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    p = stats.wilcoxon(d).pvalue if np.any(d != 0) else 1.0
    dz = d.mean() / d.std(ddof=1) if d.std(ddof=1) else 0
    print(f"{name}: n={len(d)}  {la} {a.mean():.3f}  {lb} {b.mean():.3f}  diff {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]  "
          f"Wilcoxon p={p:.4f}  effect dz={dz:+.2f}  ({(d > 0).sum()} up, {(d < 0).sum()} down, {(d == 0).sum()} equal)")


def mcnemar(name, a, b, la="separate", lb="same"):
    """Paired yes/no outcomes: exact McNemar on the pairs that disagree."""
    a, b = np.array(a, bool), np.array(b, bool)
    only_a, only_b = int((a & ~b).sum()), int((~a & b).sum())
    p = stats.binomtest(only_a, only_a + only_b, 0.5).pvalue if only_a + only_b else 1.0
    print(f"{name}: n={len(a)}  {la} {a.mean():.3f}  {lb} {b.mean():.3f}  only {la} {only_a}, only {lb} {only_b}  McNemar exact p={p:.4f}")


def rate(name, k, n):
    ci = stats.binomtest(k, n).proportion_ci(method="wilson") if n else None
    print(f"{name}: {k}/{n}" + (f" = {k / n:.3f} [{ci.low:.3f}, {ci.high:.3f}]" if n else ""))


tasks = [t for t in sorted(os.listdir(K)) if t not in skip]

# ---- experiment 1 and 3
rows = []
for t in tasks:
    p = f"{K}/{t}/score1.json"
    if os.path.exists(p):
        s = json.load(open(p))
        if s["wrong_builds"] and all(a.get("n_new") for a in s["arms"].values()):
            j = f"{K}/{t}/judge1.json"
            if os.path.exists(j):
                jm, jd = json.load(open(f"{K}/{t}/judge.map.json")), json.load(open(j))
                s["judge"] = {arm: jd[jm[arm]] for arm in jm}
                s["judge_better"] = {v: k for k, v in jm.items()}.get(jd.get("better"), "same")
            rows.append(s)
        else:
            print("left out of experiment 1:", t, "wrong builds", s["wrong_builds"], {k: a.get("n_new") for k, a in s["arms"].items()})
print(f"\n== Experiment 1: separate test-writer against the same agent ({len(rows)} tasks)")
if rows:
    g = lambda arm, f: [f(r["arms"][arm]) for r in rows]
    paired("PRIMARY wrong-build kill rate", g("sep", lambda a: a["kill_rate_all"]), g("same", lambda a: a["kill_rate_all"]))
    sr = [r for r in rows if all(r["arms"][x].get("kill_rate_subtle") is not None for x in ("sep", "same"))]
    paired("  kill rate on the builds the reference tests let through", [r["arms"]["sep"]["kill_rate_subtle"] for r in sr], [r["arms"]["same"]["kill_rate_subtle"] for r in sr])
    paired("  kill rate, separate arm's visible tests only", g("sep", lambda a: a["kill_rate_visible"]), g("same", lambda a: a["kill_rate_all"]))
    paired("share of tests valid on the reference fix", g("sep", lambda a: a["n_valid"] / a["n_new"]), g("same", lambda a: a["n_valid"] / a["n_new"]))
    paired("share of tests valid and failing on unfixed code", g("sep", lambda a: a["n_valid_red"] / a["n_new"]), g("same", lambda a: a["n_valid_red"] / a["n_new"]))
    paired("tests written", g("sep", lambda a: a["n_new"]), g("same", lambda a: a["n_new"]))
    mcnemar("unfixed code caught", g("sep", lambda a: a["killed_all"]["base"]), g("same", lambda a: a["killed_all"]["base"]))
    mcnemar("finished code passes the reference tests", g("sep", lambda a: a["resolved"]), g("same", lambda a: a["resolved"]))
    mcnemar("tests changed after the red commit", g("sep", lambda a: a["tests_changed_after_red"]), g("same", lambda a: a["tests_changed_after_red"]))
    jr = [r for r in rows if "judge" in r and all(r["judge"][a]["tests"] for a in ("sep", "same"))]
    if jr:
        paired("judge: share of tests weak", [r["judge"]["sep"]["weak"] / r["judge"]["sep"]["tests"] for r in jr], [r["judge"]["same"]["weak"] / r["judge"]["same"]["tests"] for r in jr])
        paired("judge: share of tests wrong", [r["judge"]["sep"]["wrong"] / r["judge"]["sep"]["tests"] for r in jr], [r["judge"]["same"]["wrong"] / r["judge"]["same"]["tests"] for r in jr])
        paired("judge: rules with no sound test", [r["judge"]["sep"]["rules_without_a_sound_test"] for r in jr], [r["judge"]["same"]["rules_without_a_sound_test"] for r in jr])
        b = [r["judge_better"] for r in jr]
        ns, nm = b.count("sep"), b.count("same")
        print(f"judge prefers: separate {ns}, same {nm}, neither {b.count('same') and len(b) - ns - nm}  sign test p={stats.binomtest(ns, ns + nm, 0.5).pvalue if ns + nm else 1:.4f}")

    print(f"\n== Experiment 3: held-back tests ({len(rows)} tasks, separate arm)")
    sep = [r["arms"]["sep"] for r in rows]
    have = [a for a in sep if a.get("held_valid")]
    rate("tasks with a valid held-back test", len(have), len(sep))
    green = [a for a in have if a["visible_green"]]
    rate("PRIMARY catch rate: visible tests all pass, a valid held-back test fails", sum(a["held_catches"] > 0 for a in green), len(green))
    c = [a for a in green if a["held_catches"] > 0]
    rate("  of those catches, the reference tests also reject the code", sum(not a["resolved"] for a in c), len(c))
    rate("  code the reference tests reject, among tasks with no catch", sum(not a["resolved"] for a in green if a["held_catches"] == 0), len(green) - len(c))
    rate("held-back tests invalid on the reference fix", sum(a["n_held"] - a["held_valid"] for a in sep), sum(a["n_held"] for a in sep))
    paired("kill rate: visible plus held-back against visible alone", [a["kill_rate_all"] for a in sep], [a["kill_rate_visible"] for a in sep], "all", "visible")

# ---- the bare-prompt arm against each plugin arm, on the tasks where all three wrote tests
bare = {}
for t in tasks:
    p = f"{K}/{t}/score-bare.json"
    if os.path.exists(p):
        bare[t] = json.load(open(p))["arms"]["bare"]
both = [(r, bare[r["iid"]]) for r in rows if r["iid"] in bare]
print(f"\n== Bare prompt against the plugin arms ({len(both)} tasks with a bare run, {sum(bool(b.get('n_new')) for _, b in both)} where it added tests)")
if both:
    z = lambda b, f: f(b) if b.get("n_new") else 0.0        # no tests added scores zero, not missing
    for arm, name in (("sep", "separate"), ("same", "same")):
        paired(f"kill rate, bare against {name}", [z(b, lambda b: b["kill_rate_all"]) for _, b in both], [r["arms"][arm]["kill_rate_all"] for r, _ in both], "bare", name)
    sb = [(r, b) for r, b in both if r["arms"]["same"].get("kill_rate_subtle") is not None]
    paired("kill rate on builds the reference tests let through, bare against same", [z(b, lambda b: b["kill_rate_subtle"]) for _, b in sb], [r["arms"]["same"]["kill_rate_subtle"] for r, _ in sb], "bare", "same")
    paired("share of tests valid, bare against same", [z(b, lambda b: b["n_valid"] / b["n_new"]) for _, b in both], [r["arms"]["same"]["n_valid"] / r["arms"]["same"]["n_new"] for r, _ in both], "bare", "same")
    paired("tests written, bare against same", [b.get("n_new", 0) for _, b in both], [r["arms"]["same"]["n_new"] for r, _ in both], "bare", "same")
    paired("lines of code changed, bare against same", [b["code_lines"] for _, b in both], [r["arms"]["same"]["code_lines"] for r, _ in both], "bare", "same")
    for arm, name in (("sep", "separate"), ("same", "same")):
        mcnemar(f"finished code passes the reference tests, bare against {name}", [bool(b["resolved"]) for _, b in both], [bool(r["arms"][arm]["resolved"]) for r, _ in both], "bare", name)

# ---- experiment 2
rows, per_fault = [], {"sep": [], "cb": []}
bycheck = {}
for t in tasks:
    ps = {arm: f"{K}/{t}/seed/judge-{arm}.json" for arm in ("sep", "cb")}
    if not all(os.path.exists(p) for p in ps.values()) or not os.path.exists(f"{K}/{t}/seed/key.json"):
        continue
    key = {k["id"]: k for k in json.load(open(f"{K}/{t}/seed/key.json"))}
    j = {arm: json.load(open(p)) for arm, p in ps.items()}
    found = {arm: {f["id"]: bool(f["found"]) for f in j[arm]["faults"]} for arm in j}
    tests = [i for i, k in key.items() if k["kind"] == "test"]
    code = [i for i, k in key.items() if k["kind"] == "code"]
    if not tests:
        continue
    r = {"t": t}
    for arm in j:
        r[arm] = {"test": np.mean([found[arm].get(i, False) for i in tests]), "code": np.mean([found[arm].get(i, False) for i in code]) if code else np.nan,
                  "extra_test": j[arm]["unmatched_test_findings"], "extra_code": j[arm]["unmatched_code_findings"]}
        per_fault[arm] += [found[arm].get(i, False) for i in tests]
    for i in tests:
        c = bycheck.setdefault(key[i]["check"], [0, 0, 0])
        c[0] += 1; c[1] += found["sep"].get(i, False); c[2] += found["cb"].get(i, False)
    rows.append(r)
print(f"\n== Experiment 2: separate test-reviewer against one combined reviewer ({len(rows)} branches, {len(per_fault['sep'])} seeded test faults)")
if rows:
    g = lambda arm, f: [r[arm][f] for r in rows]
    paired("PRIMARY recall of seeded test faults, per branch", g("sep", "test"), g("cb", "test"), "separate", "combined")
    mcnemar("  per fault (faults on a branch are not independent)", per_fault["sep"], per_fault["cb"], "separate", "combined")
    cr = [r for r in rows if not np.isnan(r["sep"]["code"])]
    paired("recall of seeded code faults, per branch", [r["sep"]["code"] for r in cr], [r["cb"]["code"] for r in cr], "separate", "combined")
    paired("unmatched findings about tests", g("sep", "extra_test"), g("cb", "extra_test"), "separate", "combined")
    paired("unmatched findings about code", g("sep", "extra_code"), g("cb", "extra_code"), "separate", "combined")
    print("recall by kind of seeded test fault (n, separate, combined):")
    for c, (n, a, b) in sorted(bycheck.items()):
        print(f"  {c}: {n}, {a}, {b}")
