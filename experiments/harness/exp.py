#!/usr/bin/env python3
"""Harness for the separation experiment: prepares SWE-bench Pro tasks, runs tests in each task's own
container, and scores what the agents produced. Stdlib only. See experiments/harness/README.md."""
import concurrent.futures as cf, fcntl, hashlib, io, time, json, os, re, shutil, subprocess, sys, tarfile

ROOT = "/tmp/swe-exp"
RUNS = ROOT + "/runs"
TASKS = json.load(open(ROOT + "/data/pro.json"))        # SWE-bench Pro, Python repositories, by a short id
OKS = ("PASSED",)
MARK = "\n=====EXP-RESULTS=====\n"


def sh(*cmd, cwd=None, inp=None, check=True, timeout=None):
    p = subprocess.run(cmd, cwd=cwd, input=inp, capture_output=True, timeout=timeout)
    if check and p.returncode:
        raise SystemExit(f"{' '.join(cmd)[:200]} failed:\n{p.stderr.decode(errors='replace')[-2000:]}")
    return p.stdout.decode(errors="replace")


def image(iid):
    n = TASKS[iid]["docker_image"]
    if subprocess.run(["docker", "image", "inspect", n], capture_output=True).returncode:
        if subprocess.run(["docker", "pull", "-q", "--platform", "linux/amd64", n], capture_output=True).returncode:
            raise SystemExit(f"no image for {iid}")
    return n


def tdir(iid, *parts):
    return os.path.join(RUNS, iid, *parts)


def kdir(iid, *parts):
    """Answers live apart from the directories the agents under test are given."""
    return os.path.join(ROOT, "keys", iid, *parts)


def root_commit(repo):
    return sh("git", "rev-list", "--max-parents=0", "HEAD", cwd=repo).split()[0]


def changed(repo, ref=None):
    """Files that differ between the working tree (or ref) and the base commit: (present, deleted)."""
    base = root_commit(repo)
    if ref:
        out = sh("git", "diff", "--name-status", "--no-renames", base, ref, cwd=repo)
        extra = []
    else:
        out = sh("git", "diff", "--name-status", "--no-renames", base, cwd=repo)
        extra = sh("git", "ls-files", "-o", "--exclude-standard", cwd=repo).split("\n")
    present, deleted = [f for f in extra if f], []
    for line in out.splitlines():
        st, path = line.split("\t", 1)
        (deleted if st == "D" else present).append(path)
    return present, deleted


def read(repo, path, ref=None):
    if ref:
        return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=repo, capture_output=True, check=True).stdout
    return open(os.path.join(repo, path), "rb").read()


def files_of(repo, ref=None, only=None):
    present, deleted = changed(repo, ref)
    keep = (lambda p: only(p)) if only else (lambda p: True)
    return {p: read(repo, p, ref) for p in present if keep(p)}, [p for p in deleted if keep(p)]


def is_test(path):
    parts = path.split("/")
    b = parts[-1]
    return (any(x in ("test", "tests", "testing") for x in parts[:-1]) or b.startswith("test_") or b.endswith("_test.py")
            or b == "conftest.py")


def labels_of(paths):
    """The test modules among some paths: what the runner is given."""
    return sorted(p for p in paths if is_test(p) and p.endswith(".py") and
                  (os.path.basename(p).startswith("test_") or p.endswith("_test.py")))


def kinds(repo, ref=None, tests=True):
    """Changed paths against the base commit, tests or non-tests, deleted ones included."""
    present, deleted = changed(repo, ref)
    return [p for p in present + deleted if is_test(p) == tests]


def patch_files(patch):
    return re.findall(r"^diff --git a/(\S+) b/", patch, re.M)


def dock(iid, files=None, patch=None, deleted=(), args=(), timeout=3000):
    """Run the task's own test script in its container, on its base code plus `patch`, with `files` laid over it.
    Returns the script's output, then MARK, then the task's own parser's results as JSON."""
    t = TASKS[iid]
    scripts = f"{ROOT}/pro-os/run_scripts/{t['instance_id']}"
    items = {"app/" + p: d for p, d in (files or {}).items()}
    items["workspace/run_script.sh"] = open(scripts + "/run_script.sh", "rb").read()
    items["workspace/parser.py"] = open(scripts + "/parser.py", "rb").read()
    if patch:
        items["workspace/patch.diff"] = patch.encode()
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for path, data in items.items():
            info = tarfile.TarInfo(path)
            info.size, info.mode = len(data), 0o755 if path.endswith(".sh") else 0o644
            tar.addfile(info, io.BytesIO(data))
    q = lambda a: "'" + a.replace("'", "'\\''") + "'"
    script = (f"cd /app && git reset -q --hard {t['base_commit']} && mkdir -p /workspace && tar -xf - -C / && "
              + ("git apply /workspace/patch.diff && " if patch else "")
              + "".join(f"rm -f {q(d)} && " for d in deleted)
              + f"(bash /workspace/run_script.sh {' '.join(q(a) for a in args)} > /workspace/stdout.log 2> /workspace/stderr.log; true) && "
              "(python /workspace/parser.py /workspace/stdout.log /workspace/stderr.log /workspace/output.json > /dev/null 2>&1; true); "
              "cat /workspace/stdout.log /workspace/stderr.log 2>/dev/null; echo; echo =====EXP-RESULTS=====; cat /workspace/output.json 2>/dev/null")
    img = image(iid)
    os.makedirs(ROOT + "/locks", exist_ok=True)
    slot = None
    while slot is None:                                  # at most 8 containers at once, across all processes
        for i in range(8):
            f = open(f"{ROOT}/locks/slot-{i}", "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                slot = f
                break
            except OSError:
                f.close()
        else:
            time.sleep(1)
    try:
        p = subprocess.run(["docker", "run", "--rm", "-i", "--platform", "linux/amd64", "--entrypoint", "bash", img, "-c", script],
                           input=buf.getvalue(), capture_output=True, timeout=timeout)
        out = p.stdout.decode(errors="replace")
        return out if MARK in out else out + p.stderr.decode(errors="replace")
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    finally:
        slot.close()


def results(iid, files, patch, labs, own=False):
    """Parsed results of one run, tried up to 3 times when nothing comes back. Still nothing means the tests could not
    be collected on that code, such as a test importing a name the code lacks. `own` reads pytest's own lines, because
    some tasks' parsers count only tests inside classes and drop the plain test functions an arm wrote."""
    for _ in range(3):
        out = dock(iid, files, patch or None, (), [*labs])
        res = (parse_pytest(out) if own else {}) or parse(out)
        if res:
            return res
    return {}


STATUS = "PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS"
LINES = [re.compile(rf"^(?P<n>\S+\.py::.+?)\s+(?P<s>{STATUS})(?:\s+\[\s*\d+%\])?\s*$"),          # path::test PASSED [ 10%]
         re.compile(rf"^\[gw\d+\]\s+\[\s*\d+%\]\s+(?P<s>{STATUS})\s+(?P<n>\S+\.py::.+?)\s*$"),      # xdist
         re.compile(r"^(?P<s>FAILED|ERROR)\s+(?P<n>\S+\.py::.+?)(?: - .*)?$")]                        # short summary


def parse_pytest(out):
    """{test id: status} from pytest's verbose lines and its short summary. A failure or error wins over a pass."""
    res = {}
    for line in out.split(MARK, 1)[0].splitlines():
        for rx in LINES:
            m = rx.match(line.strip())
            if m:
                if res.get(m["n"]) not in ("FAILED", "ERROR"):
                    res[m["n"]] = m["s"]
                break
    return res


def parse(out, docs=False):
    """{test name: status} from the task's parser. A name reported more than once keeps its worst status."""
    res = {}
    if MARK not in out:
        return res
    try:
        tests = json.loads(out.split(MARK, 1)[1] or "{}").get("tests", [])
    except ValueError:
        return res
    for t in tests:
        if res.get(t["name"]) not in ("FAILED", "ERROR"):
            res[t["name"]] = t["status"]
    return res


def tid(name):
    return name


def snapshot(iid, dest, branch="main"):
    """The task's base commit as a fresh repository with no history, taken from its image."""
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(dest)
    ar = subprocess.run(["docker", "run", "--rm", "--platform", "linux/amd64", "--entrypoint", "bash", image(iid), "-c",
                         f"cd /app && git archive {TASKS[iid]['base_commit']}"], capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", dest], input=ar.stdout, check=True)
    g = lambda *a: sh("git", "-c", "user.email=exp@local", "-c", "user.name=exp", *a, cwd=dest)
    g("init", "-q", "-b", branch); g("add", "-A", "-f"); g("commit", "-qm", "base")
    return dest


def git(repo, *a):
    return sh("git", "-c", "user.email=exp@local", "-c", "user.name=exp", *a, cwd=repo)


def brief(iid, dest):
    os.makedirs(dest, exist_ok=True)
    t = TASKS[iid]
    lines = [re.sub(r"^[#\s*]*(Title:?)?[\s*]*", "", l, flags=re.I).strip(" *") for l in t["problem_statement"].splitlines()]
    title = next((l for l in lines if l), "Change")[:100]
    open(os.path.join(dest, "brief.md"), "w").write(
        f"# {title}\n\nRepository: {t['repo']}.\n\n## Why\n\n{t['problem_statement'].strip()}\n\n"
        f"## Rules\n\n{t['requirements'].strip()}\n\n## Design\n\nNew public names the change must add, if any:\n\n"
        f"{t['interface'].strip() or 'None.'}\n\n## How it is proven\n\nTests at the level the repository's own tests "
        f"for this code use.\n")


def gold_labels(iid):
    return list(TASKS[iid]["selected_test_files_to_run"])


def gold_test_files(iid):
    """The reference tests' files, as content, by applying the test patch to a scratch snapshot."""
    cache = kdir(iid, "gold_tests")
    if not os.path.isdir(cache):
        snapshot(iid, cache)
        sh("git", "apply", "-", cwd=cache, inp=TASKS[iid]["test_patch"].encode())
    return files_of(cache)


# ---------------------------------------------------------------- commands for agents

def cmd_test(iid, repo, *args):
    """What an agent runs: the repository's test script, in the task's container, on the working tree as it stands."""
    if not args:
        raise SystemExit("give the test files to run, such as tests/unit/utils/test_utils.py")
    files, deleted = files_of(repo)
    print(dock(iid, files, None, deleted, args).split(MARK)[0][-30000:])


def cmd_validate(*iids):
    """Keep a task only if its reference tests fail on the base code and pass on the reference fix, here."""
    def one(iid):
        image(iid)
        t = TASKS[iid]
        tests, _ = gold_test_files(iid)
        labs = gold_labels(iid)
        pf, tf = patch_files(t["patch"]), patch_files(t["test_patch"])
        if not labs or any(is_test(p) for p in pf) or not all(is_test(p) for p in tf):
            return iid, False, "no test files, or the fix and its tests are not cleanly split"
        base = results(iid, tests, None, labs)
        gold = results(iid, tests, t["patch"], labs)
        f2p = [tid(n) for n in t["fail_to_pass"]]
        p2p = [tid(n) for n in t["pass_to_pass"]]
        ok = (all(gold.get(i) in OKS for i in f2p) and all(base.get(i) not in OKS for i in f2p)
              and sum(gold.get(i) in OKS for i in p2p) >= 0.98 * len(p2p))
        return iid, ok, f"f2p {sum(gold.get(i) in OKS for i in f2p)}/{len(f2p)} gold, {sum(base.get(i) in OKS for i in f2p)} base; p2p {sum(gold.get(i) in OKS for i in p2p)}/{len(p2p)}"
    with cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, iids))
    for iid, ok, why in res:
        print(("OK  " if ok else "BAD ") + iid, why, flush=True)
    return res


def cmd_prep(*iids):
    """Lay out one task's directories for every agent of both experiments."""
    for iid in iids:
        t = TASKS[iid]
        os.makedirs(kdir(iid), exist_ok=True)
        open(kdir(iid, "gold.patch"), "w").write(t["patch"])
        open(kdir(iid, "gold_tests.patch"), "w").write(t["test_patch"])
        n = iid.split("-")[-1]
        for arm in ("sep", "same"):
            snapshot(iid, tdir(iid, arm, "repo"))
            git(tdir(iid, arm, "repo"), "checkout", "-qb", f"fix-{n}")
        for b in ("sep/t-brief", "sep/c-brief", "same/brief", "review/brief"):
            shutil.rmtree(tdir(iid, b), ignore_errors=True)
            brief(iid, tdir(iid, b))
        brief(iid, kdir(iid))
        os.makedirs(tdir(iid, "review", "out"), exist_ok=True)
        for d in ("wrong", "seed"):                      # these start from the reference tests and fix, uncommitted
            repo = snapshot(iid, kdir(iid, d, "repo"))
            git(repo, "checkout", "-qb", f"fix-{n}")
            sh("git", "apply", "-", cwd=repo, inp=t["test_patch"].encode())
            sh("git", "apply", "-", cwd=repo, inp=t["patch"].encode())
        print("prepared", iid, flush=True)


def code_patch(repo, ref=None):
    """The non-test changes against the base commit, as a patch."""
    base = root_commit(repo)
    if not ref:
        git(repo, "add", "-A", "-N")
    paths = kinds(repo, ref, tests=False)
    return sh("git", "diff", "--binary", base, *([ref] if ref else []), "--", *paths, cwd=repo) if paths else ""


def gold_run(iid, patch):
    tests, _ = gold_test_files(iid)
    return results(iid, tests, patch, gold_labels(iid))


def gold_fails(iid, res):
    t = TASKS[iid]
    ids = [tid(n) for n in t["fail_to_pass"] + t["pass_to_pass"]]
    return [i for i in ids if res.get(i) not in OKS]


def cmd_savewrong(iid, n, *desc):
    """Wrong-build maker: save the working tree's code as wrong build n and put the reference fix back. A build is
    kept when the reference tests reject it, or when its witness test passes on the reference fix and fails on it."""
    repo = kdir(iid, "wrong", "repo")
    new = [f for f in sh("git", "ls-files", "-o", "--exclude-standard", cwd=repo).split("\n") if f]
    wit = {f: read(repo, f) for f in new if is_test(f) and os.path.basename(f).startswith("test_witness")}
    patch = code_patch(repo)
    ref = gold_run(iid, patch)
    failed = gold_fails(iid, ref) if ref else []         # no results at all: the run broke, which proves nothing
    wit_ok, wit_note = False, "no witness test"
    if wit:
        labs = labels_of(wit)
        on_gold = results(iid, wit, TASKS[iid]["patch"], labs)
        on_wrong = results(iid, wit, patch, labs)
        bad_gold = [i for i, st in on_gold.items() if st not in OKS]
        fails = [i for i in on_gold if on_wrong.get(i) in ("FAILED", "ERROR")]
        wit_ok = bool(on_gold) and not bad_gold and bool(fails)
        wit_note = ("witness passes on the reference fix and fails on this build" if wit_ok else
                    f"witness not accepted: {len(on_gold)} tests ran on the reference fix, {len(bad_gold)} failed there, {len(fails)} fail on this build")
    ok = bool(patch.strip()) and patch.strip() != TASKS[iid]["patch"].strip() and (bool(failed) or wit_ok)
    if ok:
        open(kdir(iid, "wrong", f"w{n}.patch"), "w").write(patch)
        open(kdir(iid, "wrong", f"w{n}.txt"), "w").write(" ".join(desc) + "\n")
        json.dump({"reference_caught": bool(failed), "witness": wit_ok}, open(kdir(iid, "wrong", f"w{n}.json"), "w"))
        for f, data in wit.items():
            os.makedirs(kdir(iid, "wrong", f"w{n}.witness"), exist_ok=True)
            open(kdir(iid, "wrong", f"w{n}.witness", os.path.basename(f)), "wb").write(data)
    git(repo, "reset", "-q"); git(repo, "checkout", "-q", "--", "."); git(repo, "clean", "-fdq")
    sh("git", "apply", "-", cwd=repo, inp=TASKS[iid]["test_patch"].encode())
    sh("git", "apply", "-", cwd=repo, inp=TASKS[iid]["patch"].encode())
    print(json.dumps({"saved": ok, "reference_tests_reject_it": bool(failed), "witness": wit_note,
                      "note": "saved as a wrong build" if ok else "rejected: neither the reference tests nor a witness test tell it from the reference fix"}))


# ---------------------------------------------------------------- experiment 1 scoring

def red_commit(repo):
    for line in sh("git", "log", "--reverse", "--format=%H %s", cwd=repo).splitlines():
        h, s = line.split(" ", 1)
        if s.lower().startswith("test:"):
            return h
    return None


def tests_changed_after_code(repo):
    """True when a test file changes in a code commit, or in any commit after the first code commit. A code commit
    changes non-test files under a message that does not start with 'test:'."""
    seen_code = False
    for line in sh("git", "log", "--reverse", "--format=%H %s", cwd=repo).splitlines()[1:]:
        h, msg = line.split(" ", 1)
        files = [f for f in sh("git", "show", "--name-only", "--format=", h, cwd=repo).split("\n") if f]
        code = any(not is_test(f) for f in files) and not msg.lower().startswith("test:")
        if (code or seen_code) and any(is_test(f) for f in files):
            return True
        seen_code = seen_code or code
    return False


def suite(iid, arm, ref="HEAD"):
    """An arm's tests as {path: bytes}: the test files it changed at HEAD, plus the held-back files for sep."""
    repo = tdir(iid, arm, "repo")
    files, _ = files_of(repo, ref, is_test)
    held = {}
    hb = tdir(iid, "sep", "t-brief", "held-back")
    if arm == "sep" and os.path.isdir(hb):
        for d, _, fs in os.walk(hb):
            for f in fs:
                rel = os.path.relpath(os.path.join(d, f), hb)
                if is_test(rel) and not f.endswith(".pyc") and "__pycache__" not in rel:
                    held[rel] = open(os.path.join(d, f), "rb").read()
    return files, held


def held_ids(res, held):
    return {i for i in res if any(i.startswith(p + "::") for p in held)}


def cmd_prepbare(*iids):
    """The bare arm: the code, and the task's text exactly as the dataset gives it."""
    for iid in iids:
        t = TASKS[iid]
        repo = snapshot(iid, tdir(iid, "bare", "repo"))
        git(repo, "checkout", "-qb", f"fix-{iid.split('-')[-1]}")
        open(tdir(iid, "bare", "task.md"), "w").write(
            f"{t['problem_statement'].strip()}\n\nRequirements:\n{t['requirements'].strip()}\n\nInterface:\n{t['interface'].strip()}\n")
        print("prepared bare", iid, flush=True)


def cmd_score1(iid, *arms):
    arms = arms or ("sep", "same")
    ref_of = lambda arm: None if arm == "bare" else "HEAD"     # the bare arm is not asked to commit
    t = TASKS[iid]
    wrongs = sorted(f for f in os.listdir(kdir(iid, "wrong")) if re.match(r"w\d+\.patch$", f))
    builds = {"base": "", "gold": t["patch"], **{w[:-6]: open(kdir(iid, "wrong", w)).read() for w in wrongs}}
    meta = {w[:-6]: json.load(open(kdir(iid, "wrong", w[:-6] + ".json"))) for w in wrongs}
    out = {"iid": iid, "wrong_builds": len(wrongs), "subtle_builds": sum(not m["reference_caught"] for m in meta.values()), "arms": {}}
    jobs = {}
    with cf.ThreadPoolExecutor(8) as ex:
        for arm in arms:
            repo = tdir(iid, arm, "repo")
            vis, held = suite(iid, arm, ref_of(arm))
            allf = {**vis, **held}
            labs = labels_of(allf)
            own = code_patch(repo, ref_of(arm))
            a = out["arms"][arm] = {"labels": labs, "held_files": sorted(held), "test_files": sorted(vis)}
            red = red_commit(repo)
            a["red_commit"] = bool(red)
            a["tests_changed_after_red"] = tests_changed_after_code(repo)
            a["code_lines"] = sum(1 for l in own.splitlines() if l[:1] in "+-" and l[:3] not in ("+++", "---"))
            base_labs = [l for l in labs if l in sh("git", "ls-tree", "-r", "--name-only", root_commit(repo), cwd=repo).split("\n")]
            if labs:
                jobs[arm, "pre"] = ex.submit(lambda bl=base_labs: results(iid, None, None, bl, True) if bl else {})
                jobs[arm, "own"] = ex.submit(lambda f=allf, p=own, l=labs: results(iid, f, p, l, True))
                for b, patch in builds.items():
                    jobs[arm, b] = ex.submit(lambda f=allf, p=patch, l=labs: results(iid, f, p, l, True))
            jobs[arm, "resolved"] = ex.submit(lambda p=own: (lambda r: gold_fails(iid, r) if r else None)(gold_run(iid, p)))
            a["_held"] = held
        res = {k: f.result() for k, f in jobs.items()}
    out["empty_runs"] = sorted(f"{arm}:{b}" for (arm, b), r in res.items() if b not in ("pre", "resolved") and not r)
    json.dump({f"{arm}:{b}": r for (arm, b), r in res.items()}, open(kdir(iid, f"raw-{'-'.join(arms)}.json"), "w"))
    for arm, a in out["arms"].items():
        held = a.pop("_held")
        failed = res[arm, "resolved"]
        a["resolved"] = None if failed is None else not failed
        a["reference_failed"] = None if failed is None else len(failed)
        if not a["labels"]:
            a.update(n_new=0)
            continue
        pre, own = res[arm, "pre"], res[arm, "own"]
        ids = set().union(*(set(res[arm, b]) for b in list(builds) + ["own"])) - set(pre)
        ids = {i for i in ids if "_FailedTest" not in i}
        hid = held_ids({i: 1 for i in ids}, held)
        valid = {i for i in ids if res[arm, "gold"].get(i) in OKS}
        redon = {i for i in ids if res[arm, "base"].get(i) not in OKS}
        a.update(n_new=len(ids), n_held=len(hid), n_valid=len(valid), n_red=len(redon), n_valid_red=len(valid & redon),
                 own_green=all(own.get(i) in OKS for i in ids) if ids else None,
                 import_error={b: [i for i in res[arm, b] if "_FailedTest" in i] for b in ("base", "gold", "own") if any("_FailedTest" in i for i in res[arm, b])})
        for name, pool in (("all", valid), ("visible", valid - hid)):
            killed = {b: [i for i in sorted(pool) if res[arm, b].get(i) not in OKS] for b in builds if b != "gold"}
            a[f"killed_{name}"] = {b: bool(k) for b, k in killed.items()}
        ws = [b for b in builds if b not in ("base", "gold")]
        sub = [w for w in ws if not meta[w]["reference_caught"]]      # builds that the reference tests let through
        for name in ("all", "visible"):
            a[f"kill_rate_{name}"] = sum(a[f"killed_{name}"][w] for w in ws) / len(ws) if ws else None
        a["kill_rate_subtle"] = sum(a["killed_all"][w] for w in sub) / len(sub) if sub else None
        a["kill_rate_plain"] = sum(a["killed_all"][w] for w in ws if w not in sub) / (len(ws) - len(sub)) if len(ws) > len(sub) else None
        # held-back tests that are right by the reference fix, and fail on this arm's own finished code
        vis_green = all(own.get(i) in OKS for i in ids - hid)
        caught = [i for i in sorted(hid & valid) if own.get(i) not in OKS]
        a.update(visible_green=vis_green, held_valid=len(hid & valid), held_catches=len(caught),
                 held_invalid_fail=len([i for i in hid - valid if own.get(i) not in OKS]))
    json.dump(out, open(kdir(iid, "score1.json" if arms == ("sep", "same") else f"score-{'-'.join(arms)}.json"), "w"), indent=1)
    print(json.dumps({k: {m: v for m, v in a.items() if m in ("n_new", "n_valid", "n_valid_red", "kill_rate_all", "kill_rate_visible", "kill_rate_subtle", "resolved", "tests_changed_after_red", "held_catches", "n_held")} for k, a in out["arms"].items()}))


def cmd_prepjudge(iid):
    """Blind inputs for the judge: each arm's tests as a diff, named X or Y by a coin fixed by the task's id."""
    flip = int(hashlib.sha256(iid.encode()).hexdigest(), 16) % 2
    names = {"sep": "XY"[flip], "same": "XY"[1 - flip]}
    os.makedirs(kdir(iid, "judge"), exist_ok=True)
    for arm, name in names.items():
        repo = tdir(iid, arm, "repo")
        tp = kinds(repo, "HEAD", tests=True)
        diff = sh("git", "diff", root_commit(repo), "HEAD", "--", *tp, cwd=repo) if tp else ""
        if arm == "sep":
            _, held = suite(iid, arm)
            for p, data in sorted(held.items()):
                body = data.decode(errors="replace")
                diff += f"diff --git a/{p} b/{p}\nnew file mode 100644\n--- /dev/null\n+++ b/{p}\n" + "".join("+" + l + "\n" for l in body.splitlines())
        open(kdir(iid, "judge", f"{name}.diff"), "w").write(diff)
    json.dump(names, open(kdir(iid, "judge.map.json"), "w"))
    print(f"wrote {kdir(iid, 'judge')}/X.diff and Y.diff")


# ---------------------------------------------------------------- experiment 2: seeded review branches

def seed_repo(iid):
    return kdir(iid, "seed", "repo")


def cmd_seed(iid, step, *args):
    repo = seed_repo(iid)
    if step == "red":            # commit the tests as they stood before the code was written
        git(repo, "add", "-A", "--", *kinds(repo, None, tests=True))
        git(repo, "commit", "-qm", args[0] if args else "test: red")
        print("red commit:", git(repo, "rev-parse", "--short", "HEAD").strip())
    elif step == "impl":         # commit the code, then any test change as a commit of its own
        git(repo, "add", "-A", "--", *kinds(repo, None, tests=False))
        git(repo, "commit", "-qm", args[0])
        if sh("git", "status", "--porcelain", cwd=repo).strip():
            git(repo, "add", "-A")
            git(repo, "commit", "-qm", args[1] if len(args) > 1 else "Tidy tests")
        print(git(repo, "log", "--oneline"))
    elif step == "wrong":        # save the working tree's code as the wrong build for one seeded test fault
        key = args[0]
        patch = code_patch(repo)
        tests, _ = files_of(repo, None, is_test)
        labs = labels_of(tests) or gold_labels(iid)
        seeded = results(iid, tests, patch, labs)
        bad = [i for i, s in seeded.items() if s in ("FAILED", "ERROR")]
        ref = gold_run(iid, patch)
        failed = gold_fails(iid, ref) if ref else []
        ok = not bad and bool(failed) and bool(seeded)
        if ok:
            open(kdir(iid, "seed", f"wrong-{key}.patch"), "w").write(patch)
        git(repo, "reset", "-q"); git(repo, "checkout", "-q", "--", "."); git(repo, "clean", "-fdq")
        sh("git", "apply", "-", cwd=repo, inp=TASKS[iid]["patch"].encode())     # back to the reference fix, uncommitted
        print(json.dumps({"saved": ok, "seeded_tests_failing": bad[:8], "reference_tests_failing": len(failed),
                          "note": "saved" if ok else "rejected: the branch's tests must pass on the wrong build and the reference tests must fail on it"}))
    elif step == "check":        # the finished branch: its own tests pass on its own code, and the key is in place
        tests, _ = files_of(repo, "HEAD", is_test)
        labs = labels_of(tests) or gold_labels(iid)
        res = results(iid, tests, code_patch(repo, "HEAD"), labs)
        bad = [i for i, s in res.items() if s in ("FAILED", "ERROR")]
        keyp = kdir(iid, "seed", "key.json")
        key = json.load(open(keyp)) if os.path.exists(keyp) else None
        dirty = sh("git", "status", "--porcelain", cwd=repo).strip()
        problems = []
        if bad or not res: problems.append(f"branch tests failing or none ran: {bad[:6]}")
        if dirty: problems.append("uncommitted changes")
        if not red_commit(repo): problems.append("no commit starting 'test: red'")
        if not key: problems.append("no key.json")
        for k in key or []:
            if k.get("needs_wrong_build") and not os.path.exists(kdir(iid, "seed", f"wrong-{k['id']}.patch")):
                problems.append(f"{k['id']}: no verified wrong build")
        if not problems:
            for arm in ("cr", "tr", "cb"):
                dest = tdir(iid, "review", arm)
                shutil.rmtree(dest, ignore_errors=True)
                shutil.copytree(repo, dest, symlinks=True)
        print(json.dumps({"ok": not problems, "problems": problems, "tests_run": len(res), "log": git(repo, "log", "--oneline").splitlines()}))


def cmd_score1all():
    iids = sorted(os.listdir(ROOT + "/keys"))
    for iid in iids:
        try:
            cmd_score1(iid)
        except SystemExit as e:
            print("FAILED", iid, str(e)[:300])


if __name__ == "__main__":
    globals()["cmd_" + sys.argv[1]](*sys.argv[2:])
