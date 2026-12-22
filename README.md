# swe-skills

One Claude Code plugin, `swe`, for building software you can own. You design and drive; Claude reviews your design and writes each step with you, test-first. The goal is that you can explain, change and debug what gets built without help.

## Install

```bash
claude plugin marketplace add DaveBben/swe-skills
claude plugin install swe@swe-skills
```

Then start a new session, or run `/reload-plugins`.

## The workflow

1. **PRD,** sized to the stakes: a full PRD (`R-n`, `C-n`, success measures) for a long-lived or team product; a 10–15 line brief (or straight to `story`) for a small or short-lived app. For a new UI flow, build a throwaway clickable mock via `spike` before locking rules.
2. **Thin stories,** each one outcome a user can notice, with Given/When/Then criteria (`AC-n`). On a new product, detail only Story #1 (the walking skeleton, proving the real end-to-end runtime loop and establishing the repo's fast local verification harness) first and leave the rest as draft titles until you try Story #1 live and revise them.
3. **Talk it through.** You (or a small group) work out how to build a story or general ask, often by voice. Claude pushes back with concrete failure cases and side effects, steers silently across the design areas that fit the stakes, records hard-to-undo choices as ADRs in your reasons, and writes a short shareable point-in-time design note under `docs/designs/`. Start a fresh session (`/clear`) before building, carrying forward only the story, named `C-n` constraints, ADRs and this change's design note (on a small app, lightweight brief + mock + Story #1 can stay in one brisk framing session first).
4. **Pair,** with the pair-programming skill, given the story: `/swe:pair-programming <issue>`. Best for the walking skeleton, first-of-its-kind architecture, and tricky domain/concurrency/security logic on code you plan to own. You drive by design seam and risk (grouping low-risk plumbing, slowing down on hard invariants to confirm test cases before code and inspect the actual deciding lines), with targeted tests per step and live app verification before final review.
5. **Review:** before the merge request (or whenever you ask), the code-reviewer and test-reviewer check the branch together, and you decide what to fix.

Or, once the codebase's patterns and fast test harness are in place—or from Story #1 on a disposable short-lived app where you don't need long-term code ownership—tell Claude to build hands-off. The building skill plans the work as parts, code-writer agents build each one test-first on fast local checks, and Claude merges the parts, runs local CI-parity checks, has the code-reviewer and test-reviewer check the merged branch once (or each part on large builds), opens one merge request, takes its pipeline to green and tells you how to launch and verify the live result, stopping only for hard-to-undo choices (and once on a greenfield walking skeleton to confirm hands-off vs. pairing).

A paired story goes out as one merge request or less, and a built one as a single merge request, each with its issue linked and a green pipeline.

**Voice:** run `/voice` in Claude Code to dictate, holding a key to talk, or `/voice tap`. It needs a claude.ai account and a local microphone.

## What it does

| Part | What it does |
|---|---|
| **prd** skill | Agrees a new product's problem, users, goals, scope, constraints and success measures with you, and writes a short PRD. Constraints are limits every story keeps, checked before it merges: the project's definition of done. A target only time can measure, such as a false-wake rate, is a success measure checked after launch. |
| **story** skill | Interviews you, one question at a time, and writes thin stories: vertical slices of one to three days, split when you would prioritise their criteria differently, ordered by what they teach first. Each names the PRD constraints it keeps, by ID. Runs the story-reviewer when stakes justify it (hands-off builds, team/external stories, risky or ambiguous rules). |
| **talk-it-through** skill | Steers and stress-tests the design you (or a small group) work out from a story or general ask, most serious point first. Silently tracks the engineering areas that fit the stakes—numbers and constraints, boundaries and state, data and concurrency, failures and limits, security, rollout and ops, and testing—raising concrete "what if" cases and side effects without authoring the design for you. Hands hard-to-undo choices to the adr skill and writes a short shareable design note under `docs/designs/` holding only what you agreed. |
| **adr** skill | Records one decision as `docs/adr/<decision-name>.md`: what was decided, your reasons, the alternatives rejected, what it gives up, and the test that fails if the decision is broken. It drafts the reasons for you to correct and never records one you have not given. |
| **pair-programming** skill | Pairs with you on code, on the story or PRD you give it (`/swe:pair-programming <issue or path>`): you choose each step, and Claude writes it test-first, red, green, refactor, commit, then stops. It says so before writing something it thinks is poor engineering, checks the story's constraints, and runs the code-reviewer and test-reviewer together before the merge request. |
| **building** skill | Builds what you tell it to, hands-off: a story, a document or just your request, which it turns into numbered criteria. It plans parts of about 400 lines and has a code-writer build each in its own git worktree, running non-overlapping parts at the same time. Then it merges the parts, runs local CI-parity checks, has the code-reviewer and test-reviewer check the merged change (or each part on large builds), opens one merge request, fixes its pipeline until it is green, and reports every choice made for you. |
| **bug** skill | Reproduces a bug with a failing test or command, files one report with a severity and a decision, and pairs on the fix with the reproduction as its first failing test. |
| **spike** skill | Frames a timeboxed question with you in four lines, runs it now or files it as a ticket, and has spike-runner agents investigate in a scratch directory. |
| **explorer** agent | Runs on Sonnet. Finds facts and summarizes them, each with its file and line, command or URL, so the reading stays out of the main conversation. |
| **spike-runner** agent | Runs on Sonnet. Runs one framed spike in a scratch directory and returns the answer with its evidence. |
| **story-reviewer** agent | Lists every line of a story two readers could take differently, then what people will really do that no criterion covers. |
| **code-writer** agent | Builds one part for the building skill (or standalone): failing tests first, then the least code that passes them, checked by fast local tests and checks—plus code-reviewer and test-reviewer when run standalone (or when building requests per-part review on large builds). Hands back its branch unpushed. |
| **code-reviewer** agent | Reviews a branch against its story, its ADRs and the PRD's constraints, read-only, before a merge request or when you ask for a review. |
| **test-reviewer** agent | Reviews a change's tests, read-only: whether each fails on a wrong build, whether its oracles, data and claims hold up, and which add nothing another test doesn't. |
| session hooks | Print the working agreement (Speak, Explain, Ask and cross-phase Workflow rules) and the ADRs in force, at each start, resume, `/clear` and compaction. |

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
