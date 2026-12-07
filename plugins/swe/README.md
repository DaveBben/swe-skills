# swe

1 skill and 7 agents for building software with Claude Code agents. The alignment skill agrees with you what to build and writes a brief. The spike agent answers open questions, clarifiers check the brief, the decision-finder lists the choices in it that are yours, and the code-writer builds it to a merge request with a green pipeline, against failing tests from the test-writer and reviews from the code-reviewer and the test-reviewer.

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for what each part does.
