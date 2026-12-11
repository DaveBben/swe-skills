# swe

2 skills, 5 agents and a session hook for building software with Claude Code agents. The align skill agrees with you what to build and why, and writes a spec for each journey as an issue. The building-specs skill splits a spec among code-writer agents. The spike agent answers open questions, the spec-reviewer lists the choices a spec assumes that are yours, and the lines two builders could build differently, and each code-writer builds its part of the spec to a merge request with a green pipeline, writing the failing tests first, with reviews from the code-reviewer and the test-reviewer.

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for what each part does.
