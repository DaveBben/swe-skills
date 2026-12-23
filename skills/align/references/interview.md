# Interviewing guide

People usually know the happy path and rarely think through ties, resets, or halfway failures until launch day. Give them concrete examples to react to and correct. The interview is done when two builders reading the record would build the same thing.

## How to ask

* **Open, one at a time:** ask who, what, and why in the user's words, with no options or recommendation, so you don't anchor the goal. Recommendations come later, with the rule questions.
* **Past before hypothetical:** *"walk me through the last time this happened"* (or the closest workaround used today) beats *"what would you want?"*.
* **Follow up on vague answers:** ask for one example with real values, replacing *"fast"*, *"valid"*, or *"handles errors"* with exact numbers or visible outcomes.
* **Probe solutions gently:** when someone names a mechanism (*"add a cache"*, *"use OAuth"*), ask why once or twice to find the real need. A simpler design often removes whole classes of failure.
* **Catch overloaded words:** ask about terms that could mean two things (*"does 'account' mean the organization or the signed-in user?"*).
* **Separate "doesn't apply" from "don't know":** drop topics that cannot happen. Record real unknowns under `Open questions`.

## What to uncover

* **Cost and alternative:** what today's workaround costs (time, errors, money; push if vague), and what they would use without this.
* **Visible proof:** what change would show it worked. For reports, scores, or groupings, what decision the output feeds.
* **Rules and side effects:** what must always be true, where the same action gives a different outcome, and who or what else is affected (notifications, audit logs, webhooks, other roles).
* **Life after launch:** who updates content, operates it, and pays for hosting or API calls.
* **Risks:** ask for three ways this could go badly a month after launch, and let the user answer before you add your own.
