# swe

8 skills, 6 agents and session hooks for building software you can own with Claude Code. You design and drive; Claude reviews your design and pairs with you, test-first. The prd skill agrees a new product's scope and constraints. The story skill writes thin stories, each one outcome a user can notice. The talk-it-through skill steers and stress-tests the design you work out and writes a short shareable design note, and the adr skill records the decisions that are hard to undo. The pair-programming skill, given a story or PRD, has Claude pair with you in small, test-first steps, and say so before it writes something it thinks is poor engineering. When you would rather not drive, the building skill has code-writer agents build it and opens one merge request. The code-reviewer and test-reviewer agents review the branch together before a merge request or when you ask. The bug and spike skills reproduce bugs and run timeboxed spikes. The explorer, spike-runner and story-reviewer agents help along the way.

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for the workflow and what each part does.
