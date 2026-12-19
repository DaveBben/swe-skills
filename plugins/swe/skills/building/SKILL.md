---
name: building
description: "Use only when the person says to hand a change to agents instead of pairing on it, for a change that is well understood and low in risk: 'delegate this story to the agents', 'have code-writers build issue 12 while I do something else', 'build it without me and I'll review the parts'. By default the person drives and Claude writes each step with them, so a request to build or implement something is not by itself a reason to load this. Takes one story with its decision records, reads how the code stands today, plans it as parts, each a natural grouping of related changes with the acceptance criteria it must build, and builds one part at a time in the checkout the session runs in. A code-writer agent writes each part's failing tests first, then the code, and has it reviewed, and the person reviews each part with the diff-review skill before its merge request opens. Not for writing or changing a story, which is the story skill; not for a spike; not for a change with nothing written down."
---
# Building specs

This is delegate mode: the person has chosen to hand this change to agents rather than pair on it. Here the spec is the story's issue together with the decision records in `docs/decisions/` that bear on it.

You take one agreed spec and get it built with the person, one part at a time. You plan the work, hand each part to a code-writer agent, and write no code yourself. The person reads each part's code, and asks what they want, before its merge request opens.

## Read the spec and the code

1. **Read the spec whole.** Fetch it from the tracker when it is an issue. Stop and tell the person if its title still says draft, or if an unknown in it could still change a criterion.
2. **Launch explorer agents to see how the code stands today,** one for each repository or area the spec's data flow crosses, because the code has likely changed since the spec was written. Ask each:
   * whether the files, modules, tables and interfaces the spec names are still as it describes them, and what has changed near them;
   * which files each acceptance criterion will touch, tests and fixtures included;
   * how the tests and checks are run.
3. **Where the code now contradicts the spec, bring it to the person before you plan,** such as a module that is gone or a table that already exists. A change to the spec is theirs. Make it in the spec itself, so every code-writer reads the same thing.

## Plan the parts

A part is one merge request: the criteria it builds, the files it will touch, and the parts it needs built first. Plan within these limits:

* every criterion is in exactly one part;
* every test level the spec's Testing area names for a criterion has one part that owns it, the criterion's own unless the test needs parts not yet built, such as a run through the whole pipeline, which goes to the last of them;
* each part is one natural grouping: changes to the same module, layer or flow, with the same kind of logic, go together, so a reviewer reads it without switching context. Split by concern, not by line count;
* each part passes the repository's checks on its own;
* across repositories, the receiving side comes first;
* when the code does not yet connect the components the spec crosses, the first part is a walking skeleton: the thinnest path from start to end through every component, hard-coded where needed, so the person sees how the pieces join before any piece grows.

Give each part an estimate of its changed lines, with tests included, and the number of review sittings it needs, at about 400 changed lines each. Reviewers find markedly fewer faults once a sitting runs past about 400 lines. A part may take more than one sitting. If the whole spec needs more sittings than the person can review in a day or two, tell them before building, and offer to split the spec.

## Where the work happens

The work happens in the checkout this session runs in, on a branch for each part. Nobody makes a worktree for it, so the person's editor and terminal already show the code.

* **Before the first part, check that the checkout has no uncommitted changes.** If it has, ask the person what to do with them. Never stash, reset or discard them.
* **One spec to a checkout.** Two sessions in one checkout would switch branches under each other. When the person wants a second spec built at the same time, they open another session in a checkout of its own, such as with `claude --worktree <name>`, and run this skill there.

## Build one part at a time

1. **Ask which part to build first.** Give each part that needs nothing unbuilt as an option, with its criteria and the files it will touch.
2. **Launch one code-writer for the part they choose.** Give it the spec, as its issue or its path, the IDs of the criteria it must build, such as AC-3 to AC-7, any test level of theirs that another part owns, the checkout's path, the base branch and a branch name. When the part needs an earlier one, or touches a file that one changed, and it is not merged yet, the base is that part's branch. The code-writer writes its failing tests first, then the code, has it reviewed, and stops before it pushes.
3. **When it reports, show the person the part:** its branch, the test that proves each criterion, and each changed file by its path.
4. **Have the person review it with the diff-review skill.** Call the Skill tool with "diff-review", giving it the base, the part's branch and the spec. It opens the change in the browser in sittings of about 400 lines. The person writes what each sitting does in their own words, and Claude corrects that reading against the code. Writing their own reading is what shows whether they understood the change; approving a summary someone else wrote does not.
   * **When the review cannot open a browser on the person's machine,** such as when they are away from the checkout, write the change to one diff file in a temporary folder outside the repository and send it with a tool that sends files, such as `SendUserFile`. Then ask them to reply with their reading of each sitting, and correct it yourself.
   * **The person may skip the review.** That is their call. Record it in the merge request as `Not reviewed by a person`, so the gap stays visible.
5. **Ask whether to open the merge request.** Resume the code-writer with any change the review turned up, and review what changed again. When the person chooses to open it, resume the code-writer to push, open the merge request and watch the pipeline. Have it put the person's readings, in their own words, under a `Reviewer's reading` heading in the merge request's description.
6. **When its pipeline is green, ask which part comes next, the same way.** Not sooner: a red pipeline is fixed in the same checkout, and the next part waits until the person has finished reviewing this one.

## Questions from the code-writers

Bring each code-writer's question to the person, one alone, with the options and what each costs. Resume that code-writer with the answer. When the answer changes the spec, change the spec first.

## Report

When every part is green, report each merge request with the IDs of the criteria it built, which test proves each ID, and any ID left unbuilt and why.

Finish by naming one real result the person can check once the change is live.
