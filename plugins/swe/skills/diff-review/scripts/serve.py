#!/usr/bin/env python3
"""Serve the diff-review page for one review, and relay it to Claude.

Usage: serve.py <review-dir> [--host ADDR] [--port N] [--model NAME] [--open] [--fake]

<review-dir> holds hunks.json and plan.json (from split_hunks.py and the
plan), and may hold spec.md. The server listens on 127.0.0.1, or on --host,
such as this machine's Wi-Fi address for a tablet on the same network.
Every request must carry the random token printed in the URL.

Questions, readings and explanations go to `claude -p`, run with read-only
tools (Read, Grep, Glob) in <review-dir>/tree, a snapshot of the head commit,
so Claude reads the code under review even when the checkout is elsewhere.
Each sitting keeps its own Claude session, so follow-up questions keep
their context.

Everything the person writes and every answer is saved in state.json as it
happens, so restarting the server resumes the review. When the person
presses Finish, the server writes review.md, prints
`REVIEW FINISHED <path>` and exits.

--fake answers with canned text instead of calling Claude, to try the page.
"""
import datetime
import http.server
import json
import os
import re
import secrets
import socketserver
import subprocess
import sys
import threading
import time
import uuid
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
PAGE = os.path.join(SKILL, "assets", "index.html")
PROMPT = os.path.join(SKILL, "prompts", "reviewer.md")


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


class Review:
    def __init__(self, d, model=None, fake=False):
        self.d = os.path.abspath(d)
        self.model = model
        self.fake = fake
        self.meta = json.load(open(os.path.join(self.d, "hunks.json")))
        self.plan = json.load(open(os.path.join(self.d, "plan.json")))
        self.hunks = {h["id"]: h for h in self.meta["hunks"]}
        self.sittings = [dict(s, key=str(i + 1)) for i, s in enumerate(self.plan["sittings"])]
        if self.plan.get("skim"):
            self.sittings.append(dict(self.plan["skim"], key="skim", title=self.plan["skim"].get("title") or "Skim"))
        # Claude reads the head commit, not the checkout, which may be on another branch.
        self.tree = os.path.join(self.d, "tree")
        if not os.path.isdir(self.tree):
            tmp = self.tree + ".tmp"
            os.makedirs(tmp, exist_ok=True)
            subprocess.run(["git", "-C", self.meta["repo"], "archive", "-o", tmp + ".tar", self.meta["head_sha"]], check=True)
            subprocess.run(["tar", "-xf", tmp + ".tar", "-C", tmp], check=True)
            os.remove(tmp + ".tar")
            os.replace(tmp, self.tree)
        self.state_path = os.path.join(self.d, "state.json")
        self.state = json.load(open(self.state_path)) if os.path.exists(self.state_path) else {"sittings": {}}
        for s in self.sittings:
            self.state["sittings"].setdefault(s["key"], {"status": "unread", "readings": [], "thread": [], "session": None})
        self.save_lock = threading.Lock()
        self.locks = {s["key"]: threading.Lock() for s in self.sittings}
        self.slots = threading.Semaphore(2)
        self.save()

    # ---- state ----
    def save(self):
        with self.save_lock:
            tmp = self.state_path + ".tmp"
            with open(tmp, "w") as f:
                json.dump(self.state, f, indent=1)
            os.replace(tmp, self.state_path)

    def sitting(self, key):
        for s in self.sittings:
            if s["key"] == key:
                return s
        raise KeyError(key)

    def payload(self):
        out = []
        for s in self.sittings:
            hs = [self.hunks[h] for h in s["hunks"] if h in self.hunks]
            out.append({"key": s["key"], "title": s["title"], "skim": s["key"] == "skim",
                        "changed": sum(h["changed"] for h in hs), "hunks": hs})
        return {
            "title": self.plan.get("title") or f"{self.meta['base']}...{self.meta['head']}",
            "base": self.meta["base"], "head": self.meta["head"],
            "base_sha": self.meta["base_sha"][:8], "head_sha": self.meta["head_sha"][:8],
            "total_changed": self.meta["total_changed"],
            "sittings": out, "state": self.state["sittings"], "fake": self.fake,
        }

    # ---- Claude ----
    def sitting_diff(self, s):
        parts = []
        for hid in s["hunks"]:
            h = self.hunks[hid]
            head = f"### {h['path']}" + (f" ({h['status']})" if h["status"] != "modified" else "")
            if h["context"]:
                head += f"  @@ {h['context']}"
            parts.append(head)
            if h["binary"]:
                parts.append("(binary file)")
            for l in h["lines"]:
                sign = {"add": "+", "del": "-", "ctx": " "}[l["t"]]
                num = l.get("n", l.get("o"))
                label = f"{num:>5}" if "n" in l else f"(old {num})"
                parts.append(f"{sign}{label} | {l['s']}")
        return "\n".join(parts)

    def preamble(self, s):
        spec = os.path.join(self.d, "spec.md")
        lines = [
            f"Repository: {self.tree} (the head commit, checked out from {self.meta['repo']})",
            f"Change: {self.meta['base']}...{self.meta['head']} ({self.meta['base_sha'][:8]}...{self.meta['head_sha'][:8]})",
            f"Full diff: {os.path.join(self.d, 'full.diff')}",
        ]
        if os.path.exists(spec):
            lines.append(f"Spec: {spec}")
        elif self.plan.get("spec"):
            lines.append(f"Spec: {self.plan['spec']}")
        titles = "; ".join(f"{x['key']}. {x['title']}" for x in self.sittings)
        lines.append(f"All sittings: {titles}")
        lines.append(f"\nThis is sitting {s['key']}: {s['title']}. Its diff, with new-file line numbers:\n")
        lines.append("```diff\n" + self.sitting_diff(s) + "\n```")
        return "\n".join(lines)

    def ask_claude(self, key, message):
        st = self.state["sittings"][key]
        s = self.sitting(key)
        if self.fake:
            time.sleep(1.2)
            return fake_answer(message)
        base = ["claude", "-p", "--output-format", "json",
                # --restricted keeps reads in the snapshot and review folder, and ignores the
                # person's own allow rules, since anyone with the page's link can ask.
                "--restricted", "--tools", "Read,Grep,Glob",
                "--permission-mode", "dontAsk", "--max-turns", "20",
                "--append-system-prompt-file", PROMPT, "--add-dir", self.d]
        if self.model:
            base += ["--model", self.model]
        attempts = []
        if st.get("session"):
            attempts.append((["-r", st["session"]], message))
        new_id = str(uuid.uuid4())
        attempts.append((["--session-id", new_id], self.preamble(s) + "\n\n---\n\n" + message))
        err = ""
        with self.slots:
            for extra, text in attempts:
                try:
                    p = subprocess.run(base + extra, input=text, capture_output=True, text=True,
                                       cwd=self.tree, timeout=600)
                except subprocess.TimeoutExpired:
                    err = "Claude took longer than 10 minutes."
                    continue
                try:
                    out = json.loads(p.stdout)
                except ValueError:
                    err = (p.stderr or p.stdout or "no output").strip()[-800:]
                    continue
                if out.get("is_error") or p.returncode != 0:
                    err = str(out.get("result") or p.stderr)[-800:]
                    continue
                st["session"] = out.get("session_id") or extra[1]
                return str(out.get("result", "")).strip()
        raise RuntimeError(err or "Claude did not answer.")

    # ---- actions ----
    def act(self, kind, key, body):
        st = self.state["sittings"][key]
        with self.locks[key]:
            if kind == "ask":
                q = body["text"].strip()
                st["thread"].append({"role": "you", "kind": "question", "text": q, "at": now()})
                self.save()
                a = self.ask_claude(key, "Question from the person:\n\n" + q)
                st["thread"].append({"role": "claude", "kind": "answer", "text": a, "at": now()})
            elif kind == "reading":
                r = body["text"].strip()
                st["thread"].append({"role": "you", "kind": "reading", "text": r, "at": now()})
                self.save()
                a = self.ask_claude(key, "The person's reading of this sitting, in their own words. Check it as your instructions say.\n\n" + r)
                m = re.match(r"\s*VERDICT:\s*(right|partly|wrong)\s*\n?", a, re.I)
                verdict = m.group(1).lower() if m else "partly"
                feedback = a[m.end():].strip() if m else a
                st["readings"].append({"text": r, "verdict": verdict, "feedback": feedback, "at": now()})
                st["thread"].append({"role": "claude", "kind": "check", "verdict": verdict, "text": feedback, "at": now()})
                if st["status"] == "unread":
                    st["status"] = "read"
            elif kind == "explain":
                if not st["readings"]:
                    raise PermissionError("Write your own reading first.")
                a = self.ask_claude(key, "The person has written their reading. Now give your explanation of this sitting, as your instructions say.")
                st["thread"].append({"role": "claude", "kind": "explanation", "text": a, "at": now()})
            elif kind == "status":
                st["status"] = body["status"]
            self.save()
        return st

    def write_report(self):
        p = self.payload()
        out = [f"# Review: {p['title']}", "",
               f"`{p['base']}...{p['head']}` ({p['base_sha']}...{p['head_sha']}), {p['total_changed']} changed lines, finished {now()}", ""]
        for s in p["sittings"]:
            st = self.state["sittings"][s["key"]]
            files = sorted({h["path"] for h in s["hunks"]})
            label = "Skim" if s["skim"] else f"Sitting {s['key']}"
            out += [f"## {label}: {s['title']}", "",
                    f"{s['changed']} changed lines. Status: {st['status']}. Files: " + ", ".join(f"`{f}`" for f in files), ""]
            if st["readings"]:
                last = st["readings"][-1]
                out += ["**Reader's reading, in their own words:**", "", last["text"], "",
                        f"**Claude's check:** {last['verdict']}", "", last["feedback"], ""]
                if len(st["readings"]) > 1:
                    out += [f"_{len(st['readings'])} readings written; the last is shown._", ""]
            elif not s["skim"]:
                out += ["_No reading written._", ""]
            qa = [m for m in st["thread"] if m["kind"] in ("question", "answer")]
            if qa:
                out += ["**Questions:**", ""]
                for m in qa:
                    out += [("**Q:** " if m["kind"] == "question" else "**A:** ") + m["text"], ""]
        path = os.path.join(self.d, "review.md")
        with open(path, "w") as f:
            f.write("\n".join(out))
        return path


def fake_answer(message):
    if message.startswith("The person's reading"):
        return ("VERDICT: partly\n\n**What is wrong:** the handler does not retry; it reports `couldnt` once "
                "Home Assistant fails (src/octavia/handler.py:120).\n\n**What is missing that matters:**\n"
                "- A request naming an unknown area is answered with `didnt_catch` (src/octavia/handler.py:88).")
    if message.startswith("The person has written"):
        return "This sitting adds the request handler. It takes intents from `rules.parse`, then ...\n\n```python\nawait self._ha.switch(area, on)\n```"
    return "It is called once per transcript, from the listener (src/octavia/handler.py:42). Nothing else calls it."


def make_handler(review, token, page):
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, ctype="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(data)

        def authed(self):
            return secrets.compare_digest(self.headers.get("X-Review-Token", ""), token)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/":
                q = self.path.partition("?")[2]
                if f"t={token}" not in q.split("&"):
                    return self.send(403, b"Open the full link the review printed, with its ?t= token.", "text/plain")
                return self.send(200, page, "text/html; charset=utf-8")
            if path == "/api/review":
                if not self.authed():
                    return self.send(403, {"error": "bad token"})
                return self.send(200, review.payload())
            self.send(404, {"error": "not found"})

        def do_POST(self):
            if not self.authed():
                return self.send(403, {"error": "bad token"})
            n = int(self.headers.get("Content-Length") or 0)
            try:
                body = json.loads(self.rfile.read(n) or b"{}")
            except ValueError:
                return self.send(400, {"error": "bad json"})
            m = re.fullmatch(r"/api/(ask|reading|explain|status)/([\w-]+)", self.path)
            if m:
                kind, key = m.groups()
                if key not in review.state["sittings"]:
                    return self.send(404, {"error": "no such sitting"})
                if kind in ("ask", "reading") and not str(body.get("text", "")).strip():
                    return self.send(400, {"error": "empty"})
                if kind == "status" and body.get("status") not in ("unread", "read", "done"):
                    return self.send(400, {"error": "bad status"})
                try:
                    return self.send(200, review.act(kind, key, body))
                except PermissionError as e:
                    return self.send(409, {"error": str(e)})
                except Exception as e:  # report Claude failures to the page
                    review.state["sittings"][key]["thread"].append(
                        {"role": "system", "kind": "error", "text": str(e), "at": now()})
                    review.save()
                    return self.send(502, {"error": str(e), "state": review.state["sittings"][key]})
            if self.path == "/api/finish":
                path = review.write_report()
                self.send(200, {"report": path})
                print(f"REVIEW FINISHED {path}", flush=True)
                threading.Timer(0.5, lambda: os._exit(0)).start()
                return
            self.send(404, {"error": "not found"})

    return H


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    args = sys.argv[1:]
    host, port, model, do_open, fake = "127.0.0.1", 0, None, False, False
    if "--host" in args:
        i = args.index("--host"); host = args[i + 1]; del args[i:i + 2]
    if "--port" in args:
        i = args.index("--port"); port = int(args[i + 1]); del args[i:i + 2]
    if "--model" in args:
        i = args.index("--model"); model = args[i + 1]; del args[i:i + 2]
    if "--open" in args:
        args.remove("--open"); do_open = True
    if "--fake" in args:
        args.remove("--fake"); fake = True
    if len(args) != 1:
        sys.exit(__doc__)
    review = Review(args[0], model=model, fake=fake)
    token = secrets.token_urlsafe(18)
    page = open(PAGE, "rb").read()
    srv = Server((host, port), make_handler(review, token, page))
    url = f"http://{host}:{srv.server_address[1]}/?t={token}"
    with open(os.path.join(review.d, "url.txt"), "w") as f:
        f.write(url + "\n")
    print(f"REVIEW URL {url}", flush=True)
    if do_open:
        webbrowser.open(url)
    srv.serve_forever()


if __name__ == "__main__":
    main()
