# swe

9 skills, 5 agents and session hooks for building software you can own with Claude Code. You design and drive; Claude reviews your design and pairs with you, test-first. The prd skill agrees a new product's scope and constraints. The story skill writes thin stories, each one outcome a user can notice. `/swe:start <issue>` loads a story, and session hooks put the PRD and the story into every session on its branch. The talk-it-through skill critiques the approach you describe, and the adr skill records the decisions that are hard to undo. The working agreement has Claude pair with you in small, test-first steps, and say so before it writes something it thinks is poor engineering. The how-it-works skill documents the system from the code as built once a story passes. The code-reviewer and test-reviewer agents review the branch when you ask. The bug and spike skills reproduce bugs and run timeboxed spikes, and the diff-review skill has you review a change you did not drive in your own words. The explorer, spike-runner and story-reviewer agents help along the way.

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for the workflow and what each part does.
