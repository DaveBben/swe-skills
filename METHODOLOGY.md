# Agentic engineering methodology

Use this as a lightweight methodology—copy it into a project's `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`, or reference it directly. Keep it in plain English; reach for skills or agents only where plain prompts reliably fall short.

Agentic work runs as **two loops**: a fast loop per thin slice, and a compounding loop per repository.

## Per-slice loop

### 1. Align and define "done"
Agree on the problem, why it matters, **one thin vertical slice**, and **checkable acceptance criteria** before writing code.
* Write "done" in a form something can verify—executable `Given / When / Then` scenarios, a test table, a measurable metric, or golden example outputs. An agent cannot verify its work against a vague goal.
* Surface failure and edge cases upfront (empty states, limits, retries, concurrency, auth, halfway failures, interruptions, expiry, undo), and state what is out of scope for now.
* If an unknown blocks alignment (API behavior, feasibility, or a new UI flow), run a quick throwaway **spike** first—keep the answer and discard the code.
* Load [`skills/align/SKILL.md`](skills/align/SKILL.md) when requirements are fuzzy or you want structured slicing and edge-case grilling.

### 2. Design
Talk through the simplest approach before coding.
* Have the agent push back on assumptions and call out the 2–3 choices that are painful to undo later (data model, concurrency/integrity boundaries, external contracts).
* Save the result as a short spec or plan (a brief section in `SPEC.md` is enough—skip heavy design docs unless a choice is genuinely hard to reverse).

### 3. Execute in small slices
Build, run `./check`, and fix one piece at a time against the agreed criteria.
* Keep each step small enough to verify immediately.
* **Rule:** a change is not done until `./check` passes.

### 4. Verify independently
*"The agent says it works" isn't evidence.* Escalate verification in order:
1. **Deterministic checks** (`./check`: types, lint, automated tests, and a rendered browser smoke check for web UIs).
2. **Fresh-context review** — for non-trivial changes, run [`agents/test-reviewer.md`](agents/test-reviewer.md) in a separate context to prove the tests actually fail on plausible wrong builds.
3. **Human live check** — try the running product yourself on user-facing or risky changes, then choose the next thin slice.

## Per-repo loop (build once, improve as you go)

### Set up the harness
Give the agent the context, tools, permissions, and fast `./check` feedback loop it needs once per repository, then tighten it as the repo grows. Load [`skills/harness/SKILL.md`](skills/harness/SKILL.md) to bootstrap a language stack or tighten checks.

### Ship, observe, and improve
When something fails in review, live use, or production:
1. Fix the output.
2. Compound the lesson into the cheapest permanent guardrail so it does not recur—**type/schema constraint → lint/static check → regression test → one-line prose rule** as a last resort.

## Working rules

* **Match ceremony to stakes:** skip this loop for typos, one-line fixes, and pure questions. Don't create tickets, PRDs, or config files you won't maintain.
* **Plain English, bottom line first:** skip preamble, recap, hedging, and filler.
* **Push back when you disagree:** say why and offer a simpler or safer option before doing what was asked.
* **Trust reality over stale prose:** running code and passing checks override outdated docs; flag contradictions.
* **Inspect before asking:** never ask what a file or command can answer.
* **Make every pause a concrete decision:** batch 1–3 bounded choices with trade-offs and a recommendation so "yes" accepts fast.
