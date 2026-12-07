# swe-skills

One Claude Code plugin, `swe`, for building software with agents. You agree what to build with one long-lived session, and agents build it against tests the builder cannot change.

## Install

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

Then start a new session, or run `/reload-plugins`.

## What it does

| Part | What it does |
|---|---|
| **alignment** skill | Agrees what to build before anything is built. It hands searches to Explore agents and investigations to the spike agent, asks you only where two builders would read the request differently, brings you only the design choices that are hard to undo, agrees how each rule will be proven, and writes a brief. It also keeps your attention for the decisions that need it: settled kinds of decision become rules, and questions that can wait are batched. |
| **spike** agent | Answers a question before something is decided: a fact to dig out, such as an API's contract, or one only trying settles, such as whether two systems can be connected. It writes only throwaway code outside the repository and returns a finding. |
| **clarifier** agent | Plans from a brief without building. Two run at once, and where their plans differ, the brief is unclear. |
| **decision-finder** agent | Reads a brief and lists every choice in it, or missing from it, that is yours to make rather than an agent's, such as the first web stack in a repo filed as an assumption. It runs beside the clarifiers. |
| **code-writer** agent | Builds an agreed brief to a merge request with a green pipeline. It has the test-writer write the failing tests, writes the least code that passes them without changing them, has the code-reviewer and test-reviewer review it, then opens the merge request and watches CI. |
| **test-writer** agent | Writes the failing tests from the brief before any code, at the cheapest level that fails on a wrong build, and holds one more example per rule back. |
| **code-reviewer** agent | Reviews the change against the brief, read-only, and proves or drops each finding. |
| **test-reviewer** agent | Reviews the change's tests beside the code-reviewer, read-only: whether each test fails on a wrong build, whether the code was built to the tests honestly, and whether the tests' oracles, data and claims hold up. |

The session running alignment checks the merge request touches no test after the red commit, and runs the held-back tests itself.

MIT license.
