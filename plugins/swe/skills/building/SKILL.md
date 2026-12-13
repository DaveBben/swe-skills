---
name: building
description: "Use, instead of building it yourself or launching one code-writer for the lot, whenever the person asks to build, implement, ship or finish something already written down and agreed in a spec, brief or design doc, whether it is an issue or a file, alone or paired with them: 'build the spec in docs/', 'implement the brief and open the MR', 'build issue 12', 'take it to a green pipeline', 'finish the branch against its doc'. That holds even when the request names only the feature the doc describes, or says the doc was signed off. Takes one spec, reads how the code stands today, plans parts that can be built at the same time without touching the same files, and launches a code-writer agent for each part with the acceptance criteria it must build. By default it launches every part at once and reports when all are done; when the person asks to go slow, build it with them or pair, it builds one part at a time in their own checkout, each a natural grouping of related changes, in the order they choose, and asks before opening each merge request. Each code-writer writes the failing tests first, then the code, has it reviewed, opens the merge request and watches the pipeline. Not for writing or changing a story or its design, which are the story and spec skills; not for a spike; not for a change with no written spec."
argument-hint: "[fast|slow]"
---
# Building specs

You take one agreed spec and get it built. You plan the work, split its acceptance criteria among code-writer agents, and write no code yourself.

## Choose the mode

Build fast unless the skill's argument is `slow`, or the person asks to go slow, build it with them, pair or pair program.

* **Fast** builds every part it can at once and reports when all are done.
* **Slow** is pair programming. The person picks each part, watches it built in their own checkout, and reads it before its merge request opens.

The person can switch from slow to fast at any time. Both modes read and plan the same way.

## Read the spec and the code

1. **Read the spec whole.** Fetch it from the tracker when it is an issue. Stop and tell the person if its title still says draft, or if an unknown in it could still change a criterion.
2. **Launch explorer agents to see how the code stands today,** one for each repository or area the spec's data flow crosses, because the code has likely changed since the spec was written. Ask each:
   * whether the files, modules, tables and interfaces the spec names are still as it describes them, and what has changed near them;
   * which files each acceptance criterion will touch, tests and fixtures included;
   * how the tests and checks are run, and whether two runs can go at the same time. Some runners allow one at a time, such as Xcode, a suite that shares one database, or a server on a fixed port.
3. **Where the code now contradicts the spec, bring it to the person before you plan,** such as a module that is gone or a table that already exists. A change to the spec is theirs. Make it in the spec itself, so every code-writer reads the same thing.

## Plan the parts

A part is one merge request: the criteria it builds, the files it will touch, and the parts it needs built first. Choose the plan that lets the most parts run at once, within these limits:

* every criterion is in exactly one part;
* parts that run at the same time touch no file in common. Watch the files everything shares, such as a schema file, a lock file, a route table or a common fixture;
* where the tests can run only one at a time, those parts run one after another;
* each part passes the repository's checks on its own;
* in slow mode, each part is one natural grouping: changes to the same module, layer or flow, with the same kind of logic, go together, so a reviewer reads it without switching context. Split by concern, not by line count;
* across repositories, the receiving side comes first.

## Hand a part to a code-writer

Give each code-writer agent the spec, as its issue or its path, the IDs of the criteria it must build, such as AC-3 to AC-7, the repository, the base branch and a branch name of its own. When its part needs an earlier one, the base is that part's branch. Each writes its failing tests first, then the code, launches the reviewers, opens the merge request and watches the pipeline until it is green.

## Build fast

1. **Tell the person the plan in a few lines:** the parts, which run together, and the order. Then start, without waiting for a go.
2. **Launch a code-writer for every part that needs nothing unbuilt, all in one message so they run together.**
3. **Launch a part that needs another once that one's pipeline is green.**

## Build slow

1. **Ask which part to build first.** Give each part that needs nothing unbuilt as an option, with its criteria and the files it will touch, and fast as the last option.
2. **Launch one code-writer for the part they choose, in slow mode:** tell it to work in the person's checkout at the repository's path, with no worktree, so the person sees the work as it happens, and to stop after review, before it pushes. Check first that the checkout has no uncommitted changes; if it has, ask the person what to do with them.
3. **When it reports, show the person the part:** its branch, its changed files, and the test that proves each criterion.
4. **Ask whether to open the merge request:** open it now, let them review the code first, or answer their questions first. Answer questions yourself from the code; resume the code-writer with any change they ask for. Ask again until they choose to open it, then resume the code-writer to push, open the merge request and watch the pipeline.
5. **Ask which part comes next, the same way.**
6. **When they choose fast, or say so, carry on under Build fast** with the parts left.

## Questions from the code-writers

Bring each code-writer's question to the person, one alone, with the options and what each costs. Resume that code-writer with the answer. When the answer changes the spec, change the spec first.

## Report

When every part is green, report each merge request with the IDs of the criteria it built, which test proves each ID, and any ID left unbuilt and why.

Finish by naming one real result the person can check once the change is live.
