# Interviewing guide

People usually know the happy path; they rarely think through decision boundaries, ties, resets, or halfway failures until launch day. Surface concrete examples they can react to and correct quickly. The interview is done when two builders reading the record would build the same thing.

## How to ask

* **Open before closed, one at a time:** ask who, what, and why open—one question per turn, in the user's words, with no options or recommendation—so you do not anchor the goal.
* **Ask in rounds (design-tree frontier):** ask every question whose prerequisites are settled, numbered; hold back follow-ups that depend on an unresolved choice or a fact you are still inspecting.
* **Past before hypothetical:** *"walk me through the last time this happened"* (or the closest workaround used today) beats *"what would you want?"*.
* **Follow up on vague answers:** ask for one concrete example with real values, replacing *"fast"*, *"valid"*, or *"handles errors"* with exact numbers or visible outcomes.
* **Pin rules with sharp pairs and short traces:** test boundaries with a match/non-match pair or 3-step sequence so the user feels the trade-off (*"if we ignore punctuation, `C` and `C++` collide—still ignore it?"*; *"pass → fail → pass: is the next gap 1 day or 3?"*).
* **Separate scope choices from rule grilling:** do not bury ungrilled behavioral defaults inside a full draft while asking big scope or feasibility questions—people answer the headlines and miss the fine print.
* **Return to grilling after a spike:** once a spike proves feasibility, grill the remaining rules and failure paths before moving to design, and fold spike discoveries into the criteria.
* **Probe solutions gently:** when someone names a mechanism (*"add a cache"*, *"use OAuth"*), ask why once or twice to uncover the real need—a simpler design often eliminates entire failure classes.
* **Catch overloaded words:** flag domain terms that could mean two things (*"does 'account' mean the organization or the signed-in user?"*).
* **Recommend bounded defaults:** batch 2–3 closely related edge cases, each with a recommended default worded so "yes" accepts it, and say what the alternative changes.
* **Stop talking when a sketch settles it:** for new screens or non-obvious UI flows, offer a throwaway clickable mock via a spike before freezing criteria.
* **Distinguish `N/A` from `unknown`:** drop topics that cannot happen; record real unknowns under `Open questions` with who can answer them and which `AC-n` they change.

## What to uncover

* **Cost and alternative:** ask what today's workaround costs (time, errors, money—push if vague) and what they would use without building this.
* **Visible proof & downstream decision:** ask *"what visible change proves this worked?"*—and for reports, scores, or groupings, what decision the output feeds.
* **Invariants, variations, and side effects:** ask *"what must always be true?"*, where the same action gives a different outcome, and what secondary side effects must occur (notifications, audit logs, webhooks, events, other affected roles).
* **Life after launch:** when the change creates something someone must run, ask who updates content, operates it, and pays for hosting or API calls.
* **Post-launch risk check:** ask for **three reasons this went badly a month after launch** and let the user answer before adding risks they missed.
* **Closing sweep:** once the frontier is empty, ask *"what didn't I ask that I should have?"* before drafting.
