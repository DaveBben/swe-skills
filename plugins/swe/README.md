# swe

1 skill and 4 agents for building software with Claude Code agents. You type `/swe:story` with a story. The story skill maps where it lands, asks you what could go wrong, and writes a brief. The spike agent answers open questions, and the code-writer builds the brief to a merge request with a green pipeline, writing the failing tests first, with reviews from the code-reviewer and the test-reviewer.

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for what each part does.
