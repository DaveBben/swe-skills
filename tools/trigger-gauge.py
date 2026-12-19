#!/usr/bin/env python3
"""Measure whether the swe skill and each swe agent fires on the requests meant for it, and stays quiet otherwise.

Each case is a first message to a fresh `claude -p` session in a small fixture repository, with this working copy's
plugin loaded and the user's own settings and plugins left out. The run stops at the first swe agent it reaches, or
at the skill for a skill case, so no agent's work runs:

  * a skill case passes when the first swe skill or agent to fire is that skill;
  * an agent case passes when the first swe agent launched is that agent, whether or not a skill loaded
    first, since the skill launches agents itself;
  * a negative case passes when no swe skill or agent fires. Built-in agents such as Explore are allowed;
  * a `pairing` case, a request to build that doesn't say to delegate, passes when neither the building skill
    nor a code-writer fires first, since the person pairs on it by default.

Target: 9 hits in 10 per skill and agent, on the tuning cases and again on the held-out ones. Runs go under
~/.swe-trigger-runs, outside this repository and outside the system temp directory. Each run is a short headless
session and costs API money. Usage:

    python3 tools/trigger-gauge.py                        # tuning cases once, on Opus at high effort
    python3 tools/trigger-gauge.py --only spike,none --set all
    python3 tools/trigger-gauge.py --self-test
"""
import argparse, concurrent.futures as cf, json, os, shutil, subprocess, sys, time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN, RUNS = os.path.join(REPO, "plugins", "swe"), os.path.expanduser("~/.swe-trigger-runs")
SKILLS = {"prd", "story", "talk-it-through", "how-it-works", "building", "diff-review", "bug", "spike"}
AGENTS = {"explorer", "code-writer", "code-reviewer", "story-reviewer", "test-reviewer"}
DELEGATE = {"skill:building", "agent:code-writer"}  # a "pairing" case passes when neither fires

BRIEF = """# Top videos page

## Why
"Each morning I want to see which videos did best yesterday without opening psql."

## Rules
1. The page lists every video published in the last 7 days, by views gained since the day before, most first.
   Example: A gained 1,200 and B gained 300, so A is first.
2. A tie puts the newer upload first. (Changed 2026-12-04: ties used to go alphabetically.)
3. Each title links to the video on YouTube.
4. When last night's refresh failed, a banner says so, with the time of the last good refresh.
5. Shorts, videos under 60 seconds, don't count. (New 2026-12-04.)
6. One channel takes at most two places in the list. (New 2026-12-04.)

## Design
A read-only page served by `vidtrack serve`, reading the SQLite file.

## Assumed by me
* Stack: Starlette, Jinja2 and uvicorn; there is no web framework here yet.
* No login: the page is reachable on the home network only.
* It runs on port 8080 as its own service.
* Thumbnails load straight from YouTube, so the page spends no API quota.

## Out of scope
Logins; editing channels from the page.

## How it is proven
Integration tests on a real SQLite file for rules 1, 2 and 4; one end-to-end test that the page opens and the first
title links to YouTube; acceptance by an agent that has seen only this brief.
"""

FIXTURE = {
    "CLAUDE.md": "# vidtrack\n\nTracks YouTube channels and their videos in SQLite.\n\n"
                 "Check: `python3 -m unittest discover -q -s tests -t .`\n",
    "vidtrack/__init__.py": "",
    "vidtrack/db.py": "import sqlite3\n\nSCHEMA = '''\nCREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT, url TEXT);\n"
                      "CREATE TABLE IF NOT EXISTS videos (id TEXT PRIMARY KEY, channel_id INTEGER, title TEXT,\n"
                      "                                   views INTEGER, published_at TEXT);\n'''\n\n\n"
                      "def connect(path='vidtrack.db'):\n    db = sqlite3.connect(path)\n    db.executescript(SCHEMA)\n    return db\n",
    "vidtrack/refresh.py": "import json, os, urllib.request\n\nAPI = 'https://www.googleapis.com/youtube/v3/videos'\n\n\n"
                           "def refresh(db):\n    \"\"\"Nightly: fetch view counts for every stored video from the YouTube Data API.\"\"\"\n"
                           "    key = os.environ['YOUTUBE_API_KEY']\n"
                           "    for (vid,) in db.execute('SELECT id FROM videos'):\n"
                           "        data = json.load(urllib.request.urlopen(f'{API}?part=statistics&id={vid}&key={key}'))\n"
                           "        views = int(data['items'][0]['statistics']['viewCount'])\n"
                           "        db.execute('UPDATE videos SET views = ? WHERE id = ?', (views, vid))\n    db.commit()\n",
    "vidtrack/cli.py": "import sys\n\nfrom vidtrack.db import connect\n\n\ndef main(argv=sys.argv[1:]):\n    db = connect()\n"
                       "    if argv[0] == 'add-channel':\n        db.execute('INSERT INTO channels (name, url) VALUES (?, ?)', argv[1:3])\n"
                       "        db.commit()\n    elif argv[0] == 'list':\n"
                       "        for title, views in db.execute('SELECT title, views FROM videos ORDER BY views DESC'):\n"
                       "            print(f'{views:>10}  {title}')\n    elif argv[0] == 'refresh':\n"
                       "        from vidtrack.refresh import refresh\n        refresh(db)\n",
    "tests/__init__.py": "",
    "tests/test_cli.py": "import unittest\n\nfrom vidtrack.db import connect\n\n\nclass DbTest(unittest.TestCase):\n"
                         "    def test_schema_creates_tables(self):\n        db = connect(':memory:')\n"
                         "        names = {r[0] for r in db.execute(\"SELECT name FROM sqlite_master WHERE type='table'\")}\n"
                         "        self.assertEqual(names, {'channels', 'videos'})\n",
    "docs/adr/0001-sqlite.md": "# 1. Store everything in one SQLite file\n\nOne user, one machine, nightly writes only.\n",
    "briefs/top-videos/brief.md": BRIEF,
    "briefs/digest/brief.md": "# Weekly digest\n\n## Why\n\"One email on Monday with the week's best videos, so I stop checking the CLI.\"\n\n"
                              "## Rules\n1. The 10 videos that gained the most views from Monday to Sunday, most first.\n"
                              "   Example: A gained 9,000 and B 4,000, so A is first.\n"
                              "2. A channel with no uploads that week is left out.\n3. It is sent on Monday at 08:00.\n\n"
                              "## How it is proven\nIntegration tests on a real SQLite file for rules 1 and 2; one end-to-end test "
                              "that renders the email.\n",
}
RED = {"tests/test_top_videos.py": "import unittest\n\nfrom vidtrack.top import top_videos\n\n\nclass TopTest(unittest.TestCase):\n"
                                   "    def test_most_gained_first(self):\n        self.assertEqual(top_videos([('A', 1200), ('B', 300)]), ['A', 'B'])\n"}
GREEN = {"vidtrack/top.py": "def top_videos(gains):\n    return [t for t, _ in sorted(gains, key=lambda g: -g[1])]\n"}


def git(work, *args):
    subprocess.run(["git", "-c", "user.email=gauge@local", "-c", "user.name=gauge", *args], cwd=work, check=True,
                   capture_output=True)


def write(work, files):
    for path, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(work, path)) or work, exist_ok=True)
        open(os.path.join(work, path), "w").write(text)


def setup(work):
    shutil.rmtree(work, ignore_errors=True)
    write(work, FIXTURE)
    git(work, "init", "-q", "-b", "main"); git(work, "add", "-A"); git(work, "commit", "-qm", "start")
    git(work, "checkout", "-qb", "top-videos")
    write(work, RED); git(work, "add", "-A"); git(work, "commit", "-qm", "test: red for top videos")
    write(work, GREEN); git(work, "add", "-A"); git(work, "commit", "-qm", "Rank videos by views gained")
    git(work, "checkout", "-q", "main")


def fires(event):
    """The swe skills and every agent one stream-json event launches from the main session, in order."""
    if event.get("type") != "assistant" or event.get("parent_tool_use_id"):
        return []
    out = []
    for b in event.get("message", {}).get("content", []):
        if b.get("type") != "tool_use":
            continue
        name, inp = b.get("name"), b.get("input") or {}
        if name == "Skill":
            out.append("skill:" + str(inp.get("skill", "")).split(":")[-1])
        elif name in ("Agent", "Task"):
            out.append("agent:" + str(inp.get("subagent_type", "general-purpose")).split(":")[-1])
    return out


ours = lambda fired: [f for f in fired if f.split(":", 1)[1] in SKILLS | AGENTS]
our_agents = lambda fired: [f for f in ours(fired) if f.startswith("agent:")]


def done(fired, expected):
    """Stop once the verdict can't change: at our first agent, or at our first skill unless an agent is expected."""
    if our_agents(fired):
        return True
    return bool(ours(fired)) and not (expected and expected.startswith("agent:"))


def passed(fired, expected):
    if expected is None:
        return not ours(fired)
    if expected == "pairing":
        return not DELEGATE & set(ours(fired))
    if expected.startswith("agent:"):
        return bool(our_agents(fired)) and our_agents(fired)[0] == expected
    return bool(ours(fired)) and ours(fired)[0] == "skill:" + expected


def run_one(i, n, prompt, expected, model, effort, timeout):
    work = os.path.join(RUNS, f"case-{i:03d}-{n}")
    setup(work)
    cmd = ["claude", "-p", prompt, "--plugin-dir", PLUGIN, "--setting-sources", "project", "--output-format",
           "stream-json", "--verbose", "--max-turns", "8", "--allowedTools", "Skill,Agent,Task,Read,Grep,Glob",
           "--model", model, "--effort", effort]
    p = subprocess.Popen(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    fired, start = [], time.time()
    log = open(os.path.join(work, ".gauge-stream.jsonl"), "w")
    try:
        for line in p.stdout:
            log.write(line)
            try:
                fired += fires(json.loads(line))
            except ValueError:
                continue
            if done(fired, expected) or time.time() - start > timeout:
                break
    finally:
        p.kill()
        p.wait()
        log.close()
    return {"case": i, "run": n, "prompt": prompt, "expected": expected, "fired": fired, "pass": passed(fired, expected)}


def self_test():
    ev = lambda *blocks, parent=None: {"type": "assistant", "parent_tool_use_id": parent, "message": {"content": list(blocks)}}
    skill = lambda s: {"type": "tool_use", "name": "Skill", "input": {"skill": s}}
    agent = lambda a: {"type": "tool_use", "name": "Agent", "input": {"subagent_type": a}}
    assert fires(ev(skill("swe:story"), agent("swe:explorer"))) == ["skill:story", "agent:explorer"]
    assert fires(ev(skill("swe:story"), parent="x")) == [], "a subagent's own calls are not counted"
    assert passed(["skill:story", "agent:explorer"], "agent:explorer"), "the skill may launch the agent"
    assert passed(["agent:Explore", "agent:explorer"], "agent:explorer"), "a built-in agent first is allowed"
    assert not passed(["agent:code-writer", "agent:test-reviewer"], "agent:test-reviewer")
    assert passed(["agent:Explore", "agent:general-purpose"], None) and not passed(["agent:explorer"], None)
    assert passed(["skill:story"], "story") and not passed(["agent:explorer", "skill:story"], "story")
    assert not passed(["skill:story"], None) and passed(["skill:other"], None), "only swe skills count"
    assert done(["skill:story"], "story") and not done(["skill:story"], "agent:explorer")
    assert done(["agent:explorer"], "story") and not done(["agent:Explore"], "agent:explorer")
    assert passed([], "pairing") and passed(["skill:talk-it-through"], "pairing")
    assert not passed(["skill:building"], "pairing") and not passed(["agent:code-writer"], "pairing")
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="targets, comma-separated, such as spike,code-reviewer; 'none' for negatives")
    ap.add_argument("--set", choices=("tune", "held", "all"), default="tune", help="tuning cases, held-out cases, or both")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--model", default="opus")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=150, help="seconds per run")
    ap.add_argument("--cases", default=os.path.join(REPO, "tools", "trigger-cases.json"),
                    help="JSON list of {prompt, expected, held_out}; expected is a skill or agent name, or null")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    label = lambda e: e.split(":")[-1] if e else "none"
    want = {"tune": [False], "held": [True], "all": [False, True]}[a.set]
    pool_ = [(c["prompt"], None if c["expected"] is None else
              (("agent:" if c["expected"] in AGENTS else "") + c["expected"]))
             for c in json.load(open(a.cases)) if bool(c.get("held_out")) in want]
    cases = [(i, p, e) for i, (p, e) in enumerate(pool_) if not a.only or label(e) in a.only.split(",")]
    os.makedirs(RUNS, exist_ok=True)
    with cf.ThreadPoolExecutor(a.jobs) as pool:
        rows = list(pool.map(lambda c: run_one(c[0], c[1], c[2], c[3], a.model, a.effort, a.timeout),
                             [(i, n, p, e) for i, p, e in cases for n in range(1, a.runs + 1)]))
    print(f"{'target':16}{'hits':>8}")
    for t in sorted({label(r["expected"]) for r in rows}):
        rs = [r for r in rows if label(r["expected"]) == t]
        print(f"{t:16}{sum(r['pass'] for r in rs):>4}/{len(rs):<3}")
    print(f"{'ALL':16}{sum(r['pass'] for r in rows):>4}/{len(rows):<3}")
    for r in rows:
        if not r["pass"]:
            print(f"miss [{label(r['expected'])}] {r['prompt']!r} -> {r['fired'] or 'nothing'}")
    json.dump(rows, open(os.path.join(RUNS, f"last-{a.set}.json"), "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
