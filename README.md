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
| **prd** skill | Agrees with you why a product or a large capability exists, for whom, what is in and out of scope, and how you will know it worked. It writes a short PRD, at most 200 lines, of numbered high-level requirements (`R-1`) with no acceptance criteria and no design, checks that a fresh agent can restate it, then hands it to the story skill, whose stories link back to the requirement IDs they cover. |
| **story** skill | Agrees what to build before anything is designed. It has explorer agents find every fact it can, then interviews you one question at a time: the last real case, who, what they do today and what it costs them, the rules with real examples, and the edges. It writes one story per journey in the standard form, "As a… I want… so that…" with Given/When/Then criteria, has the story-reviewer check it for common failures, vague lines and missed behaviour, then sends you the story to confirm before it files it as an issue. |
| **spec** skill | Designs the architecture and code with you when a story is picked up, as a conversation. Explorer agents first read this codebase and any other it crosses, and research best practice on the web. It sizes the design to the stakes across seven sections: problem and context, requirements with numbers, the design, decisions and trade-offs, quality attributes, operations and delivery, and risks. It asks what only you know open-ended, offers a question with one realistic answer as options with its pick first, and talks through each hard-to-undo choice with two or three alternatives and what each gives up. It says when a choice breaks best practice, and adds what you agree to the story's issue, which makes it a spec. |
| **building** skill | Takes one agreed spec and gets it built. It has explorer agents read how the code stands today, plans the spec as parts, each a related grouping of changes, and builds one part at a time in the order you choose. A code-writer builds each part in the checkout your session runs in, with no worktree, and stops before it pushes, so you can read the code and ask about it before the merge request opens. To build two specs at once, open a second session in a checkout of its own, such as with `claude --worktree <name>`. |
| **diff-review** skill | Opens a change in a local, dark browser page, in sittings of about 400 changed lines that each group related logic. You write what each sitting does in your own words; Claude checks that reading against the code, says what you got wrong or missed with the lines that show it, and answers questions with clickable line citations. Its explanation stays hidden until you have written your own reading. When you finish, your readings go into the merge request. The building skill runs it before each merge request opens. |
| **bug** skill | Reproduces a bug with a failing test or command, finds where it entered and where else the same fault sits, and files one report with a severity and a decision: fix now, a story, won't fix, a duplicate, or can't reproduce. It triages a backlog, reviews a bug report, and for a bug that reached users names the check that should have caught it. When you say fix it, it hands the report to a code-writer as its spec. |
| **spike** skill | Frames an open question with you in four lines: the decision it changes, a question that could turn out false with its bar, the finish line and a timebox. It checks the frame, runs it now or files it as a ticket blocking the story or spec it unblocks, launches spike-runner agents to do the investigation in a scratch directory, records the finding on the ticket, and takes the answer back to the decision. |
| **explorer** agent | Runs on Sonnet. Finds facts and summarizes them, so the reading stays out of the main conversation: what the code does today, what a table or ticket holds, what a doc page says. Each fact comes with the file and line, command or URL behind it. The prd, story, spec and building skills launch it before they ask you anything. Read-only. |
| **spike-runner** agent | Runs on Sonnet. Runs one spike the spike skill has framed with you: the least throwaway code that shows the signal, in a scratch directory, measured against the bar, with every write undone. It returns the answer and its evidence, and its code is never merged. |
| **story-reviewer** agent | Reads a story before you see it and does two jobs. It lists every line two readers could take differently, with both readings. Then it lists what people will really do that no rule covers, such as a step that fails, someone with no access or a phone that dies halfway. |
| **spec-reviewer** agent | Reviews a spec before it is built for the places architectures typically fail: the red flags seen in the first pages (technology before the problem, unmeasurable requirements, only the happy path, no trade-offs, services split with no reason, thin security, no rollback), what experienced architects catch (data ownership, consistency, synchronous chains, no limits, cost, one-way doors treated casually, decisions that cannot both hold), and how it will fail after launch. Each finding comes with a quote, the case in which it breaks and a fix, worst first. |
| **code-writer** agent | Builds a spec, or the part of one it is given, to a merge request with a green pipeline. It writes the failing tests from the spec first, at the cheapest level that fails on a wrong build, then the least code that passes them without changing them. It has the code-reviewer and test-reviewer review it, stops for you to read the code, then opens the merge request and watches CI. |
| **code-reviewer** agent | Reviews the change against the spec, read-only, and proves or drops each finding. |
| **test-reviewer** agent | Reviews the change's tests beside the code-reviewer, read-only: whether each test fails on a wrong build, whether the code was built to the tests honestly, and whether the tests' oracles, data and claims hold up. |
| session hook | Prints a short working agreement at the start of each session: how to speak, explain and ask, and to push back when it disagrees or sees a better solution. |

The test-reviewer checks the change touches tests only in its red commits.

[experiments/](experiments/) holds the experiments behind this design, each with a spec to run it again and its results.

MIT license.
