# swe

10 skills, 6 bounded agents and deterministic lifecycle hooks for building software you can own at agentic speed—solo or on a team—with Claude Code. Not sure where to begin? Just describe what you want in plain English, or run `/swe:start`.

* **Skills:** `start` (manual front-door router), `prd`, `story`, `talk-it-through`, `adr`, `harness`, `pair-programming`, `building`, `bug`, `spike`.
* **Agents:** `explorer`, `spike-runner`, `story-reviewer`, `code-writer`, `code-reviewer`, `test-reviewer`.
* **Hooks:** `SessionStart`, `SubagentStart`, `PreToolUse`, `PostToolUse`, and `SubagentStop` (repo `.swe.json` config, auto-detected ADRs injected into sessions and subagents, read-only and secret/prod guards, optional post-edit lint/typecheck backpressure, and clean-handoff verification).

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for the workflow and component details.
