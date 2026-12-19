---
name: start
description: "Starts work on one story: fetches its issue into a local cache that every later session loads, switches to the story's branch, and reports what was loaded. Typed by the person as /swe:start <issue>."
disable-model-invocation: true
argument-hint: "<issue>"
allowed-tools: Bash(python3 -I "${CLAUDE_PLUGIN_ROOT}/hooks/context.py" fetch *)
---
# Start a story

The person is starting work on story $ARGUMENTS. The plugin's session hooks load the story of the current `story/<issue>-<slug>` branch, and the project's PRD, at the start of every session, so the branch is what tells each session which story it is on.

The issue was just fetched into `.swe/stories/`, a folder git ignores for this checkout only:

!`python3 -I "${CLAUDE_PLUGIN_ROOT}/hooks/context.py" fetch $ARGUMENTS`

1. **If the fetch failed, or no issue number was given,** say so and stop. Ask for the issue number when it is missing.
2. **Check for uncommitted changes** with `git status --short`. If there are any, ask the person what to do with them, and switch nothing until they say. Never stash, reset or discard them.
3. **Switch to the story's branch.** If a branch starting `story/<issue>-` already exists, switch to it. Otherwise create the branch shown above from the default branch, after pulling it.
4. **Read the cached story in full,** from the path shown above, since this session started before it was cached.
5. **Report in three lines:** the story's title and its number of acceptance criteria, the PRD's title, and the branch. If its title says draft or it has no criteria, it is not filled in yet: offer the story skill, and go no further. If it has more than about 6 criteria, say it may hold more than one story and offer the story skill to split it. Otherwise ask the person how they mean to build it.
