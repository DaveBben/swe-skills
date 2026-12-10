---
name: align
description: "Use first, before any plan or code, whenever the person asks for something to be built or changed that two capable builders could build differently, or whose design would be hard to undo: a feature, a command, a page or dashboard, a report, an integration, a migration or schema change, a change to how a rule works, or a half-formed idea, such as 'add an export', 'rank by something else instead', 'let users sign in', 'support a second provider' or 'could it predict which orders will be late?'. Also when they ask to scope, spec, plan or flesh out an idea, write a brief, or be interviewed about it. Not for a change one check proves done, such as a rename, a bump or a typo; not for debugging; and not for building a brief that is already agreed, which goes to the code-writer agent. Finds the gaps and the design choices that only the person can settle, asks only about those, and writes a brief a builder can follow without guessing."
---
# Align

Aligned means whoever asked, the person you work with, and you would each describe the same thing to build, and why. The person answers for the change, so they must end up able to explain it.

1. **Get the why and the what in the words of whoever asked.** Read the ticket, thread or document yourself where there is one, because a retelling drops what its author assumed everyone knew. Ask the person the why, open, before you suggest anything.
2. **Map what is there, and build nothing.** Draw one diagram: the path the change takes, each repository it crosses, what reads its output downstream, and where each new value comes from, with file paths. Look at what the real data holds today, not what the code implies. Hand wide reading to Explore agents and anything that needs running to a spike agent.
3. **Ask the person for three reasons this went badly a month after it shipped.** Wait for their answer, and offer none of your own first, because your list would replace theirs. Then add what they missed.
4. **Write the brief:** one file a builder can follow without guessing, in a folder of its own outside the repository. It holds:
   * the why in the asker's words, and the map;
   * each rule, with an example that gives an input and the result expected;
   * each reason, as a rule with its example, or as a stated risk when no test can show it;
   * where the change has them: input that matches nothing raises an error, and a new setting stops start-up when it is empty or a placeholder;
   * what was decided and by whom, what you settled yourself with the riskiest first, and what is out of scope.
5. **Launch the decision-finder agent on the brief,** because an author misses its own blind spots. A choice is the person's when undoing it takes more than new code, when it can break something others use, when it turns on what only they know, or when it is the first of its kind here. Bring them each one alone, stored data first, with the options and what each costs. Hold your pick until they answer. Settle the rest yourself and list it.
6. **Ask who else must agree,** such as whoever asked and whoever knows this code. The person shows them the brief before anything is built.
7. **When the person says build, launch a code-writer agent for each repository,** the receiving side first, with the brief's path, the repository, the base branch and a branch name. Bring its questions to the person, and show them which test proves which rule.
8. **Before anyone reviews the change, have the person explain it from memory:** where each new value comes from, and what happens in each failure case. Don't show the answer first. Say only what they got wrong or left out, because recalling it is what makes the change theirs.

Finish by naming one real result the person can check once the change is live.
