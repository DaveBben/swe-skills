# swe-skills

One Claude Code plugin, `swe`, for building software with agents. You and Claude agree what to build and why, then how, and agents build it test-first, with separate agents reviewing the code and its tests.

## Install

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

Then start a new session, or run `/reload-plugins`.

## What it does

| Part | What it does |
|---|---|
| **story** skill | Agrees what to build before anything is designed. It reads the request in the asker's own words, finds every fact it can before asking you anything, and asks you for three ways it could go wrong. It brings you the choices about what the product does, one at a time, each with its recommended answer. It writes one story for each journey, as an issue in the tracker: what it must do, why, and its acceptance criteria, with no design in it. |
| **spec** skill | Holds the design discussion with you when a story is picked up, one area at a time, across nineteen areas: the requirements that drive the design, fit with what exists, interface, data, system architecture, API, sign-in, security, speed and scale, reliability, observability, operations, deployment, outside services, compliance, cost, maintainability, testing, and decisions and diagrams. For each area it proposes a design as it would be built and lists every choice in it, so nothing is assumed silently. It asks you the hard-to-undo choices one at a time, each with two answers: its recommended option with the reason, or "Let's discuss this". You confirm or change the rest. It adds what you agree to the story's issue, which makes it a spec. |
| **building-specs** skill | Takes one agreed spec and gets it built. It has Explore agents read how the code stands today, plans parts that can be built at the same time without touching the same files or a test runner that allows one run, and launches a code-writer for each part with its acceptance criteria. |
| **spike** agent | Answers a question before something is decided: a fact to dig out, such as an API's contract, or one only trying settles, such as whether two systems can be connected. It writes only throwaway code outside the repository and returns a finding. |
| **story-reviewer** agent | Reads a story before you see it and does two jobs. It lists every line two readers could take differently, with both readings. Then it lists what people will really do that no rule covers, such as a step that fails, someone with no access or a phone that dies halfway. |
| **spec-reviewer** agent | Reads a spec before it is built and does two jobs. It lists each area of the design, and each choice in it, that was never settled with you. Then it lists the decisions that cannot both hold, such as a one-file database on a host that runs several copies. |
| **code-writer** agent | Builds a spec, or the part of one it is given, to a merge request with a green pipeline. It writes the failing tests from the spec first, at the cheapest level that fails on a wrong build, then the least code that passes them without changing them. It has the code-reviewer and test-reviewer review it, then opens the merge request and watches CI. |
| **code-reviewer** agent | Reviews the change against the spec, read-only, and proves or drops each finding. |
| **test-reviewer** agent | Reviews the change's tests beside the code-reviewer, read-only: whether each test fails on a wrong build, whether the code was built to the tests honestly, and whether the tests' oracles, data and claims hold up. |
| session hook | Prints a short working agreement at the start of each session: how to speak, explain and ask, and to push back when it disagrees or sees a better solution. |

The test-reviewer checks the change touches tests only in its red commits.

[experiments/](experiments/) holds the experiments behind this design, each with a spec to run it again and its results.

MIT license.
