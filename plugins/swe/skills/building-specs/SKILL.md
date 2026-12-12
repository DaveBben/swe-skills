---
name: building-specs
description: "Use, instead of building it yourself or launching one code-writer for the lot, whenever the person asks to build, implement, ship or finish something already written down and agreed in a spec, brief or design doc, whether it is an issue or a file: 'build the spec in docs/', 'implement the brief and open the MR', 'build issue 12', 'take it to a green pipeline', 'finish the branch against its doc'. That holds even when the request names only the feature the doc describes, or says the doc was signed off. Takes one spec, reads how the code stands today, plans parts that can be built at the same time without touching the same files, and launches a code-writer agent for each part with the acceptance criteria it must build. Each code-writer writes the failing tests first, then the code, has it reviewed, opens the merge request and watches the pipeline. Not for writing or changing a story or its design, which are the story and spec skills; not for a spike; not for a change with no written spec."
---
# Building specs

You take one agreed spec and get it built. You plan the work and split its acceptance criteria among code-writer agents. You write no code yourself.

1. **Read the spec whole.** Fetch it from the tracker when it is an issue. Stop and tell the person if its title still says draft, or if an unknown in it could still change a criterion.
2. **Launch Explore agents to see how the code stands today,** one for each repository or area the spec's data flow crosses, because the code has likely changed since the spec was written. Ask each:
   * whether the files, modules, tables and interfaces the spec names are still as it describes them, and what has changed near them;
   * which files each acceptance criterion will touch, tests and fixtures included;
   * how the tests and checks are run, and whether two runs can go at the same time. Some runners allow one at a time, such as Xcode, a suite that shares one database, or a server on a fixed port.
3. **Where the code now contradicts the spec, bring it to the person before you plan,** such as a module that is gone or a table that already exists. A change to the spec is theirs. Make it in the spec itself, so every code-writer reads the same thing.
4. **Plan the parts.** A part is one merge request: the criteria it builds, the files it will touch, and the parts it needs built first. Choose the plan that lets the most parts run at once, within these limits:
   * every criterion is in exactly one part;
   * parts that run at the same time touch no file in common. Watch the files everything shares, such as a schema file, a lock file, a route table or a common fixture;
   * where the tests can run only one at a time, those parts run one after another;
   * each part passes the repository's checks on its own, and is small enough to review, about 400 changed lines;
   * across repositories, the receiving side comes first.
5. **Tell the person the plan in a few lines:** the parts, which run together, and the order. Then start, without waiting for a go.
6. **Launch a code-writer agent for every part that needs nothing unbuilt, all in one message so they run together.** Give each the spec, as its issue or its path, the IDs of the criteria it must build, such as AC-3 to AC-7, the repository, the base branch and a branch name of its own. Each writes its failing tests first, then the code, launches the reviewers, opens the merge request and watches the pipeline until it is green.
7. **Launch a part that needs another once that one's pipeline is green,** with the earlier part's branch as its base.
8. **Bring each code-writer's question to the person,** one alone, with the options and what each costs. Resume that code-writer with the answer. When the answer changes the spec, change the spec first.
9. **When every part is green, report:** each merge request with the IDs of the criteria it built, which test proves each ID, and any ID left unbuilt and why.

Finish by naming one real result the person can check once the change is live.
