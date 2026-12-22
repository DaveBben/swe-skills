# swe-skills

One Claude Code plugin, `swe`, for building software you can own. You design and drive; Claude reviews your design and writes each step with you, test-first. The goal is that you can explain, change and debug what gets built without help.

## Install

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

Then start a new session, or run `/reload-plugins`.

## The workflow

1. **PRD,** for a new product or a large new capability only: the problem, scope, requirements (`R-n`), constraints (`C-n`) and success measures.
2. **Thin stories,** each one outcome a user can notice, with Given/When/Then criteria (`AC-n`). The first story of a new product is a walking skeleton.
3. **Talk it through.** You describe how you mean to build it, often by voice. Claude critiques your approach. Each decision that is hard to undo is written down as an ADR, in your reasons.
4. **Pair,** with the pair-programming skill, given the story: `/swe:pair-programming <issue>`. You drive in small steps. Claude writes each one test-first (red, green, refactor), and flags a bad instruction before it writes it, then does what you decide.
5. **Review:** before the merge request (or whenever you ask), the code-reviewer and test-reviewer check the branch together, and you decide what to fix.

Or, for a change you'd rather not drive, tell Claude to build it. The building skill plans it as parts, and code-writer agents build each one test-first and have it reviewed, and Claude merges the parts into one merge request and takes its pipeline to green, without stopping for you unless a choice would be hard to undo.

A paired story goes out as one merge request or less, and a built one as a single merge request, each with its issue linked and a green pipeline.

**Voice:** run `/voice` in Claude Code to dictate, holding a key to talk, or `/voice tap`. It needs a claude.ai account and a local microphone.

## What it does

| Part | What it does |
|---|---|
| **prd** skill | Agrees a new product's problem, users, goals, scope, constraints and success measures with you, and writes a short PRD. Constraints are limits every story keeps, checked before it merges: the project's definition of done. A target only time can measure, such as a false-wake rate, is a success measure checked after launch. |
| **story** skill | Interviews you, one question at a time, and writes thin stories: vertical slices of one to three days, split when you would prioritise their criteria differently, ordered by what they teach first. Each names the PRD constraints it keeps, by ID. The story-reviewer checks each before you file it as an issue. |
| **talk-it-through** skill | Reviews the approach you describe, most serious point first, each tied to a criterion, a constraint or plain engineering, and says plainly when it holds. It asks about data, failures, concurrency, limits, security, operations and testing only where your approach leaves them open. For each choice that is hard to undo it gives options, and has the adr skill record the one you choose. |
| **adr** skill | Records one decision as `docs/adr/<decision-name>.md`: what was decided, your reasons, the alternatives rejected, what it gives up, and the test that fails if the decision is broken. It drafts the reasons for you to correct and never records one you have not given. |
| **pair-programming** skill | Pairs with you on code, on the story or PRD you give it (`/swe:pair-programming <issue or path>`): you choose each step, and Claude writes it test-first, red, green, refactor, commit, then stops. It says so before writing something it thinks is poor engineering, checks the story's constraints, and runs the code-reviewer and test-reviewer together before the merge request. |
| **building** skill | Builds what you tell it to, hands-off: a story, a document or just your request, which it turns into numbered criteria. It plans parts of about 400 lines and has a code-writer build each, running every part whose files don't overlap at the same time, each in its own git worktree. Then it merges the parts, opens one merge request, fixes its pipeline until it is green, and reports every choice made for you. |
| **bug** skill | Reproduces a bug with a failing test or command, files one report with a severity and a decision, and pairs on the fix with the reproduction as its first failing test. |
| **spike** skill | Frames a timeboxed question with you in four lines, runs it now or files it as a ticket, and has spike-runner agents investigate in a scratch directory. |
| **explorer** agent | Runs on Sonnet. Finds facts and summarizes them, each with its file and line, command or URL, so the reading stays out of the main conversation. |
| **spike-runner** agent | Runs on Sonnet. Runs one framed spike in a scratch directory and returns the answer with its evidence. |
| **story-reviewer** agent | Lists every line of a story two readers could take differently, then what people will really do that no criterion covers. |
| **code-writer** agent | Builds one part for the building skill: failing tests first, then the least code that passes them, reviewed by the code-reviewer and test-reviewer, with their findings fixed. It hands back its branch unpushed. |
| **code-reviewer** agent | Reviews a branch against its story, its ADRs and the PRD's constraints, read-only, before a merge request or when you ask for a review. |
| **test-reviewer** agent | Reviews a change's tests, read-only: whether each fails on a wrong build, whether its oracles, data and claims hold up, and which add nothing another test doesn't. |
| session hooks | Print the working agreement (how Claude speaks, explains and asks) and the ADRs in force, at each start, resume, `/clear` and compaction. |

## Freeze the workflow per project

Once a project starts on a version of this plugin, it stays on that version until the project ends. Changes go in between projects, so we can tell which version caused what.

## Why it works this way

AI agents built a voice assistant with earlier versions of this plugin. The right thing got built, but its owner could not explain its design. One story became about 17,000 lines across 14 merge requests, and 8 of them, about 11,000 lines, merged in one day.

* **You design, Claude critiques.** Agreeing to a design someone else proposed feels like understanding but fades: the illusion of explanatory depth (Rozenblit and Keil, 2002). What you produce yourself you remember better: the generation effect. A program's real design lives in the heads of the people who built it (Peter Naur, *Programming as Theory Building*, 1985).
* **Claude pushes back.** Users of a highly agreeable chatbot corrected fewer misconceptions and did worse at debugging ([arXiv 2510.03667](https://arxiv.org/abs/2510.03667)). Coding agents also keep editing after saying no change is needed ([arXiv 2610.36346](https://arxiv.org/pdf/2610.36346)). A navigator who treats the driver as an order-taker is a known pairing failure ([Thoughtworks](https://www.thoughtworks.com/insights/blog/effective-navigation-in-pair-programming); [Waterloo CS346](https://student.cs.uwaterloo.ca/~cs346/1249/software-process/pair-programming)).
* **Thin stories.** No universal size, but smaller wins ([Allan Kelly](https://dzone.com/articles/what-right-size-user-story)); three days or less ([PMI Disciplined Agile](https://www.pmi.org/disciplined-agile/tester/practice-decomposing-features-into-stories)); balance independence against size ([Thoughtworks](https://www.thoughtworks.com/insights/blog/stop-hurting-your-velocity)). Split when the criteria would be prioritised differently ([Mike Cohn](https://www.mountaingoatsoftware.com/blog/the-two-ways-to-add-detail-to-user-stories)), and split stories, not tasks ([Cohn](https://www.mountaingoatsoftware.com/blog/story-splitting-how-to-split-user-stories-so-teams-can-finish)), with the standard patterns ([Humanizing Work](https://www.humanizingwork.com/the-humanizing-work-guide-to-splitting-user-stories/)). Criteria-count guidance ranges from 1–3 ([Pluralsight](https://www.pluralsight.com/resources/blog/guides/refine-user-stories-and-acceptance-criteria-with-agile)) through 3–8 ([freeCodeCamp](https://www.freecodecamp.org/news/the-acceptance-criteria-for-writing-acceptance-criteria-6eae9d497814/)) to 6–12 ([GitLab](https://handbook.gitlab.com/handbook/customer-success/professional-services-engineering/professional-services-delivery-methodology/good-user-stories/)), and many examples can mean a concept nobody has named ([Gojko Adzic](https://leanpub.com/read/50quickideas-tests/leanpub-auto-focus-on-key-examples)). Walking skeletons and thin vertical slices suit AI workflows ([superpowers #1173](https://github.com/obra/superpowers/issues/1173); [elephant carpaccio](https://skills.sh/bnadlerjr/dotfiles/slicing-elephant-carpaccio)).
* **Constraints as the definition of done.** Non-functional requirements are constraints that narrow the design ([Cohn](https://www.mountaingoatsoftware.com/agile/non-functional-requirements-as-user-stories)), checked on every story as part of the definition of done ([Cohn](https://www.mountaingoatsoftware.com/blog/clarifying-the-relationship-between-definition-of-done-and-conditions-of-sa); [SAFe](https://scaledagileframework.com/nonfunctional-requirements)).
* **Test first, in small steps.** Anthropic's own recommended workflow for Claude Code ([best practices](https://www.anthropic.com/engineering/claude-code-best-practices)).
* **Review about every 400 lines.** Reviewers find markedly fewer faults past 200–400 lines ([SmartBear and Cisco](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/)). Rootly dropped its small-PR rule for blast radius and feature flags ([InfoQ](https://infoq.com/news/2026/08/rootly-small-pr-agentic-ai/)); that is about shipping safely, not understanding.
* **Separate code and test reviewers.** They found 85% of seeded test faults against 68% for one combined reviewer ([experiment 02](experiments/02-separate-test-reviewer/)).

[experiments/](experiments/) holds the experiments behind this design, each with a spec to run it again and its results. [archive/](archive/) holds the retired parts: the spec skill and the spec-reviewer.

MIT license.
