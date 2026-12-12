# swe

3 skills, 6 agents and a session hook for building software with Claude Code agents. The story skill agrees with you what to build and why, and writes a story for each journey as an issue. The spec skill holds the design discussion with you, one area at a time, assumes nothing silently, and adds what you agree to the story. The building-specs skill splits a spec among code-writer agents. The spike agent answers open questions, the story-reviewer lists a story's vague lines and the behaviour it does not handle, the spec-reviewer lists what in a design was never settled with you and the decisions that cannot both hold, and each code-writer builds its part of the spec to a merge request with a green pipeline, writing the failing tests first, with reviews from the code-reviewer and the test-reviewer.

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for what each part does.
