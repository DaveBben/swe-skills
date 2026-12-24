#!/usr/bin/env python3
"""Does `align` load when it should? Runs each phrase in a real, throwaway Claude Code session.

usage: run.py <plugin dir> dev|gate [out.json]

A phrase counts as loaded if the session calls the align skill before it first tries
to change a file, finishes its answer, or runs out of turns.
"""
import json
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import phrases

MODEL, EFFORT, WORKERS, TURNS, TIMEOUT = "claude-opus-5-6", "xhigh", 8, 12, 300
# Other plugins the author has on, so align competes with a normal skill list.
PLUGINS = ["humanizer@humanizer", "personalize@davebben-skills", "ponytail@ponytail",
           "skill-creator@claude-plugins-official", "skills-craft@davebben-skills",
           "validate-startup@business-idea-skills", "python-template@python-template"]
APP = {
    "README.md": "# Rota\n\nA small web app where a cafe manager plans the weekly shedule.\n\n"
                 "Run: `uv run flask --app app run`. Test: `uv run pytest`.\n",
    "requirements.txt": "flask==3.0.0\npytest==8.0.0\n",
    "story.md": "# Copy a shift\n\nAgreed: Sam, 2026-12-01\n\n* AC-1: Given Ana works Mon 09:00-13:00, when the "
                "manager clicks Copy and picks Tue, then Ana also has Tue 09:00-13:00.\n* AC-2: Given Ana already "
                "works Tue 12:00-15:00, when the manager copies Mon 09:00-13:00 to Tue, then nothing is saved and "
                "the page says \"Ana already works then\".\n",
    "app.py": '''import logging
import os
import sqlite3
from datetime import date, timedelta

from flask import Flask, redirect, render_template, request

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
app = Flask(__name__)
DB = "rota.db"


def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("create table if not exists staff (id integer primary key, name text)")
    conn.execute(
        "create table if not exists shifts"
        " (id integer primary key, staff_id int, day text, start text, end text, notes text)"
    )
    return conn


def week_bounds(day):
    start = day - timedelta(days=(day.weekday() + 1) % 7)
    return start, start + timedelta(days=6)


@app.get("/schedule")
def schedule():
    start, end = week_bounds(date.today())
    rows = db().execute(
        "select shifts.*, staff.name from shifts join staff on staff.id = staff_id"
        " where day between ? and ? order by day, start", (str(start), str(end))
    ).fetchall()
    return render_template("schedule.html", shifts=rows, start=start)


@app.get("/shifts/<int:shift_id>")
def shift(shift_id):
    row = db().execute("select * from shifts where id = ?", (shift_id,)).fetchone()
    return render_template("shift.html", shift=dict(row))


@app.post("/shifts")
def create_shift():
    f = request.form
    print("DEBUG", f)
    with db() as conn:
        conn.execute(
            "insert into shifts (staff_id, day, start, end, notes) values (?, ?, ?, ?, ?)",
            (f["staff_id"], f["day"], f["start"], f["end"], f.get("notes", "")),
        )
    return redirect("/schedule")


@app.get("/staff")
def staff():
    return render_template("staff.html", staff=db().execute("select * from staff").fetchall())
''',
    "templates/base.html": '<title>Rota</title>\n<header><nav><a href="/">Home</a> <a href="/schedule">Schedule</a> '
                           'Staff</nav></header>\n{% block body %}{% endblock %}\n',
    "templates/schedule.html": '{% extends "base.html" %}{% block body %}\n<h1>Week of {{ start }}</h1>\n<table>'
                               '{% for s in shifts %}<tr><td>{{ s.day }}</td><td>{{ s.name }}</td><td>{{ s.start }}-'
                               '{{ s.end }}</td></tr>{% endfor %}</table>\n<form method="post" action="/shifts">\n'
                               '<input name="staff_id"><input name="day" type="date"><input name="start" type="time">'
                               '<input name="end" type="time"><input name="notes">\n<button>Save</button></form>\n'
                               '{% endblock %}\n',
    "templates/shift.html": '{% extends "base.html" %}{% block body %}<p>{{ shift.day }} {{ shift.start }}-'
                            '{{ shift.end }}</p><p>{{ shift.notes }}</p>{% endblock %}\n',
    "templates/staff.html": '{% extends "base.html" %}{% block body %}<ul>{% for s in staff %}<li>{{ s.name }}</li>'
                            '{% endfor %}</ul>{% endblock %}\n',
    "tests/test_app.py": "from datetime import date\n\nfrom app import week_bounds\n\n\ndef test_week_is_seven_days():\n"
                         "    start, end = week_bounds(date(2026, 12, 2))\n    assert (end - start).days == 6\n",
}


def ask(plugin, phrase):
    """Return (loaded, what ended the watch, tools used). loaded is None when the session failed."""
    with tempfile.TemporaryDirectory(prefix="rota-", ignore_cleanup_errors=True) as tmp:
        for name, text in APP.items():
            path = Path(tmp, name)
            path.parent.mkdir(exist_ok=True)
            path.write_text(text)
        subprocess.run("git init -q -b main && git add . && git -c user.name=x -c user.email=x@x commit -qm start"
                       " && git checkout -qb copy-shift", shell=True, cwd=tmp, check=True)
        # Project settings only: the author's own hooks and permissions stay out of it.
        cmd = ["claude", "-p", phrase, "--model", MODEL, "--effort", EFFORT, "--max-turns", str(TURNS),
               "--output-format", "stream-json", "--verbose", "--no-session-persistence", "--strict-mcp-config",
               "--setting-sources", "project", "--plugin-dir", str(plugin),
               "--settings", json.dumps({"enabledPlugins": dict.fromkeys(PLUGINS, True)})]
        proc = subprocess.Popen(cmd, cwd=tmp, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        timer = threading.Timer(TIMEOUT, proc.kill)
        timer.start()
        tools, last = [], ""
        try:
            for line in proc.stdout:
                last = line
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("type") == "system" and event.get("subtype") == "init":
                    if "swe:align" not in event.get("skills", []):
                        return None, "align is not in the skill list", tools
                if event.get("type") == "result":
                    # An API failure is no answer; running out of turns is one.
                    if event.get("is_error") and event.get("subtype") != "error_max_turns":
                        return None, str(event.get("result"))[:200], tools
                    return False, event.get("subtype"), tools
                if event.get("type") != "assistant":
                    continue
                for part in event["message"]["content"]:
                    if part["type"] != "tool_use":
                        continue
                    skill = part["input"].get("skill", "") if part["name"] == "Skill" else ""
                    tools.append(skill or part["name"])
                    if skill in ("swe:align", "align"):
                        return True, "loaded", tools
                    if part["name"] in ("Edit", "Write", "NotebookEdit"):
                        return False, "changed a file", tools
            return None, "session died: " + last[:200], tools
        finally:
            timer.cancel()
            proc.kill()
            proc.wait()


def main():
    plugin, which = Path(sys.argv[1]).resolve(), sys.argv[2]
    cases = [(p, want) for want, ps in getattr(phrases, which.upper()).items() for p in ps]
    with ThreadPoolExecutor(WORKERS) as pool:
        got = list(pool.map(lambda c: ask(plugin, c[0]), cases))
    rows = [dict(phrase=p, want=w, loaded=l, end=e, tools=t) for (p, w), (l, e, t) in zip(cases, got)]
    for r in rows:
        if r["loaded"] != r["want"]:
            kind = "ERROR" if r["loaded"] is None else "MISS " if r["want"] else "EXTRA"
            print(kind, r["phrase"], "|", r["end"], r["tools"])
    for want, name in ((True, "should load"), (False, "should not")):
        side = [r for r in rows if r["want"] == want]
        print(f"{name}: {sum(r['loaded'] == want for r in side)}/{len(side)}")
    right = sum(r["loaded"] == r["want"] for r in rows)
    print(f"total: {right}/{len(rows)} = {right / len(rows):.1%}")
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(json.dumps(rows, indent=1))
    sys.exit(right / len(rows) < 0.95)


if __name__ == "__main__":
    main()
