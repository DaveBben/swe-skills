# Experiment 5: does pairing leave the person able to own the code?

Proposed on 2026-12-19 with swe 0.14.0. Not run yet.

## Question

Experiments 1 to 4 measure the quality of agent-written tests. None measures what the plugin is now for: whether the person understands what was built well enough to explain it, change it and debug it without help.

Does a story built with the 0.14.0 workflow (the person designs and drives, Claude pairs) leave the person better able to explain it, a week later, than a story built with the 0.9 to 0.12 workflow (agents build from an agreed spec)?

## Arms

* **Pairing:** octavia's next story, #4 (weather), built with swe 0.14.0: `/swe:start`, talk-it-through, pairing step by step, then how-it-works.
* **Delegated:** octavia's lights story, #3, built in December 2026 with swe 0.9 to 0.12, as it stands on `feature/v1.0.0`.

This is one person and two stories that differ in size and subject, so any result is a lead, not proof. The lights story is also several times larger.

## Steps

1. Build story #4 with the pairing workflow. Freeze the plugin at 0.14.0 for the whole story. Record the dates and the number of merge requests and changed lines.
2. Seven days after #4's last merge, with no code, docs or Claude open, the person answers the same questions for each story, in writing:
   * Draw the components and how one request flows through them.
   * Where does the data live, and who writes it?
   * What happens when the outside service (Home Assistant; the weather source) is down?
   * Name one place a bug would most likely hide, and why.
   * Describe how you would add one named small change, such as a new reply phrase, and which files it touches.
3. Claude grades each answer against the code, citing `file:line`: right, partly or wrong, with what was missed. A second, fresh Claude session grades the same answers blind to which arm they came from.
4. Then one timed task per story, with Claude allowed only to answer questions, not to write code: make a small change the person has not seen, such as a new failure reply. Record the time taken and the number of questions asked.

## Measured

* **Primary:** answers graded right, out of the five, per story.
* Time and questions to make the small change.
* The person's own rating, from 1 to 5, of how well they could debug each story with no help.

## Limits

* One person, two stories, and the lights story was built first, so the person has had more time with it.
* The questions are written before step 1 and not changed.
* The grader is Claude. The blind second grader reduces, but does not remove, its bias.
