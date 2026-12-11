# swe-skills

One Claude Code plugin, `swe`, for building software with agents. You and Claude agree what to build and why, and agents build it test-first, with separate agents reviewing the code and its tests.

## Install

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

Then start a new session, or run `/reload-plugins`.

## What it does

| Part | What it does |
|---|---|
| **align** skill | Agrees what to build before anything is built. It reads the request in the asker's own words, maps what is already there, finds every fact it can before asking you anything, and asks you for three ways it could go wrong. It brings you the choices that are hard to undo or that only you can make, one at a time, each with its recommended answer, and settles the rest. It writes one spec for each journey, as an issue in the tracker. |
| **building-specs** skill | Takes one agreed spec and gets it built. It has Explore agents read how the code stands today, plans parts that can be built at the same time without touching the same files or a test runner that allows one run, and launches a code-writer for each part with its acceptance criteria. |
| **spike** agent | Answers a question before something is decided: a fact to dig out, such as an API's contract, or one only trying settles, such as whether two systems can be connected. It writes only throwaway code outside the repository and returns a finding. |
| **spec-reviewer** agent | Reads a spec before it is built and does two jobs. It lists every silent assumption that is yours to decide rather than an agent's, such as the first web stack in a repo filed as an assumption. Then it lists every line two builders could build differently, with both builds. |
| **code-writer** agent | Builds a spec, or the part of one it is given, to a merge request with a green pipeline. It writes the failing tests from the spec first, at the cheapest level that fails on a wrong build, then the least code that passes them without changing them. It has the code-reviewer and test-reviewer review it, then opens the merge request and watches CI. |
| **code-reviewer** agent | Reviews the change against the spec, read-only, and proves or drops each finding. |
| **test-reviewer** agent | Reviews the change's tests beside the code-reviewer, read-only: whether each test fails on a wrong build, whether the code was built to the tests honestly, and whether the tests' oracles, data and claims hold up. |
| session hook | Prints a short working agreement at the start of each session: how to speak, explain and ask, and to push back when it disagrees or sees a better solution. |

The test-reviewer checks the change touches tests only in its red commits.

[experiments/](experiments/) holds the experiments behind this design, each with a spec to run it again and its results.

MIT license.
