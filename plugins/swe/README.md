# swe

7 skills, 7 agents and a session hook for building software with Claude Code agents. The prd skill agrees with you a product's problem, goals and scope, and writes a short PRD of numbered requirements. The story skill agrees with you what to build and why, and writes a story for each journey as an issue. The spec skill holds the design discussion with you, one area at a time, assumes nothing silently, and adds what you agree to the story. The spike skill frames a timeboxed question with you and files it before the work it blocks. The bug skill reproduces and files a bug, and hands its fix to a code-writer. The building skill splits a spec into parts and builds one related grouping at a time with you, in the checkout your session runs in, so you read the code before each merge request opens. The diff-review skill opens each change in your browser in sittings of about 400 lines, and Claude corrects your own reading of each. The explorer agent, on Sonnet, finds and summarizes facts for the skills, the spike-runner runs a framed spike in a scratch directory, the story-reviewer lists a story's vague lines and the behaviour it does not handle, the spec-reviewer reviews a design for the places architectures typically fail, and each code-writer builds its part of the spec to a merge request with a green pipeline, writing the failing tests first, with reviews from the code-reviewer and the test-reviewer.

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

See the [repository README](../../README.md) for what each part does.
