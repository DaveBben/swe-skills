# swe

1 skill and 5 agents for building software with Claude Code agents. The align skill agrees with you what to build and why, and writes a brief. The spike agent answers open questions, the decision-finder lists the choices in the brief that are yours, and the code-writer builds the brief to a merge request with a green pipeline, writing the failing tests first, with reviews from the code-reviewer and the test-reviewer.

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for what each part does.
