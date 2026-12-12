# The story interview

The person knows what they want, but rarely in concrete terms. Draw it out with real cases and examples they correct. Each answer fills a part of the story, shown in brackets.

## How to ask

* **One question at a time,** short and in the person's words, with no jargon.
* **Open before closed.** Ask who, what and why open, with no options and no recommendation, because an offered answer anchors theirs.
* **The past before the hypothetical.** "Tell me about the last time" beats "would you want". For something new, ask about the nearest workaround they use today.
* **Recommend only a bounded choice,** such as what happens on an edge case. Word it so "yes" accepts it, and say what the other option would change.
* **Follow up on every vague answer:** ask for one real example, with real values.
* **Ask why again** when an answer names a solution, such as "add a cache". Once or twice, not five times.
* **Say when a word could mean two things,** and ask which: does "account" mean the customer or the user?
* **Hold back a question that depends on one still open.**
* **"N/A" is always a valid answer.** Say so, and offer it as an option wherever you give options. It means the question does not apply to this story: write nothing for it, never ask it again, and skip the questions that only follow from it. It is not "I don't know", which is marked `unknown` with who can answer it.

## The questions, in order

1. "Tell me about the last time this came up. What happened, step by step?" [context, role]
2. "Who was doing it? Who else is affected, or has to approve?" [role]
3. "What were they trying to get done, and how do they do it today?" [I want]
4. "What does the current way cost them: time, errors, money?" [so that] Push on this one: the why is the part most often left vague.
5. "If this works, what will you see change, and how would you notice?" [success]
6. "What could make this go badly a month after it ships?" Ask for three, and offer none of yours until they answer, because your list would replace theirs. Then add what they missed. [criteria, open questions]
7. "What must always be true here? What are the rules?" [one criterion per rule]
8. For each rule: "Give me one real example, with actual values." [Given/When/Then]
9. "Is there a situation where the same action should give a different result?" [more rules and examples]
10. "When that happens, should anything else happen, such as a message, a record, or someone told?" [the Then]
11. The edges, each with your recommended answer: nothing there; too many; it fails halfway; someone not allowed; two people at once; later, or after something expired. Skip any that cannot arise. [edge criteria]
12. "What is this not? What could wait for a later story?" [out of scope, other journeys]
13. "If only one of these journeys ships first, which?" [order]
14. Read back the user story line, each rule with its example, and what it will not do. Then ask "What did I get wrong or leave out?" [all]

Ask nothing the code, the data, the tracker or a page could answer: an explorer agent finds that. Stop when the read-back turns up nothing new, or the person says to write it now; mark each gap left `unknown`, with who can answer it.
