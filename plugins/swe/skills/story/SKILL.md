---
name: story
description: Walk one story to a merge request. The person names what could go wrong before anything is built, and explains the change back before anyone reviews it.
argument-hint: "[the story]"
disable-model-invocation: true
---
# Story

Story: $ARGUMENTS

Take this one story to a merge request. The person must end up understanding the change, so two of the steps are theirs, and you wait for them.

1. **Map it, and build nothing.** Draw one diagram of where the story lands: the path the data takes, each repository it crosses, and where each new value comes from, with file paths. Hand wide reading to Explore agents. The map is good when the person can point at where each value enters.
2. **Ask the person for three reasons this went badly a month after it shipped.** Wait for their answer, and offer none of your own first, because your list would replace theirs. Then add what they missed.
3. **Write the brief:** one file a builder can follow without guessing, in a folder of its own outside the repository. It holds:
   * the story in the person's words, and the map;
   * each rule, with an example that gives an input and the result expected;
   * each reason, as a rule with its example, or as a stated risk when no test can show it;
   * where the story has them: input that matches nothing raises an error, and a new setting stops start-up when it is empty or a placeholder;
   * what is out of scope.
4. **Ask who knows this code,** so the person can show them the brief before anything is built.
5. **Launch a code-writer agent for each repository,** the receiving side first, with the brief's path, the repository, the base branch and a branch name. It commits the failing tests alone, builds without changing them, and has its work reviewed. Bring its questions to the person, and show them which test proves which rule.
6. **Before anyone is asked to review, have the person explain the change from memory:** where each new value comes from, and what happens in each failure case. Don't show the answer first. Say only what they got wrong or left out, because recalling it is what makes the change theirs.

Finish by naming one real result the person can check once the change is live.
