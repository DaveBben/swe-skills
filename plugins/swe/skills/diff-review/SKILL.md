---
name: diff-review
description: "Use when the person wants to review, in their own words, a change they did not drive step by step themselves: what agents built in delegate mode, a merge or pull request, a branch or a commit range. Examples: 'walk me through this branch', 'I want to review the diff before it merges', 'help me understand what the agent built', 'quiz me on this PR', 'open the review UI'. Also when the building skill hands a part over for the person's review. It opens the change in a local, dark browser page, in sittings of about 400 changed lines, each grouping related logic. The person writes in their own words what each sitting does. Claude checks that reading against the code and corrects it, and answers questions with line citations. Not for the small steps of a pairing session, which the person reads as they go; not for Claude reviewing code for bugs on its own, which is the code-reviewer's job."
---
# Diff review

The person reviews a change in their browser, one sitting at a time. For each sitting they write what it does in their own words, and Claude corrects that reading against the code. Their goal is to understand the change well enough to own it. Agents can write far more than a person can take in, and approving a summary someone else wrote shows nothing. Writing their own reading shows what they understood, and where they did not.

The scripts are in this skill's `scripts/` folder. Run them with `python3`. They need nothing beyond the standard library, `git`, and the `claude` command.

## 1. Settle the change

* **You need the repository, the base, the head and the spec.** The building skill gives you all four. Otherwise take the head from the person's words, or the current branch. Take the base from its merge or pull request, or its merge-base with the default branch. Ask only when you cannot tell.
* **Use a review folder outside the repository:** `${TMPDIR:-/tmp}/diff-review/<repo>-<head short sha>`. If it already holds a `state.json`, the person started this review before. Skip to step 4, and the page resumes where they stopped.
* **Save the spec there as `spec.md`** when there is one, such as with `gh issue view <n> > spec.md`. Claude checks readings against it as well as the code.

## 2. Split the diff

Run `split_hunks.py <repo> <base> <head> <review-folder>`. It writes `hunks.json` and `full.diff`, and prints each hunk's id, size in changed lines, and place. It cuts any hunk over 200 changed lines into parts.

## 3. Plan the sittings

Read the diff. Then write `<review-folder>/plan.json`:

```json
{
  "title": "Part 4 of #3: act on a request",
  "spec": "issue #3",
  "sittings": [
    { "title": "Request log: what is written per request", "hunks": ["h25", "h46"] }
  ],
  "skim": { "title": "Assets and config", "hunks": ["h2", "h3"] }
}
```

* **At most 400 changed lines in a sitting.** Reviewers find markedly fewer faults beyond that.
* **Group by logic, not by file.** One sitting holds one behaviour or one piece of the design. Put the code and the tests that prove it in the same sitting, code first. If they will not fit together, put the tests in the next sitting.
* **Order the sittings the way a reader needs them.** Put types, data and interfaces first, then the logic that uses them, then the wiring, then configuration and operations. Keep the parts of a cut hunk in order.
* **A title names the area and the place, never what the code does or whether it is right.** "Handler: unknown areas and replies" is a title. "Handler now correctly retries Home Assistant" is not: it hands the person a reading they should write themselves.
* **Skim holds only what needs no reading:** generated files, lockfiles, binary assets, and fixture data. When unsure, put it in a sitting.

Run `check_plan.py <review-folder>`, and fix the plan until it prints `plan OK`.

## 4. Open the page

Run `serve.py <review-folder> --open` as a background command, so you are told when it exits. It prints `REVIEW URL <url>`, and also writes the URL to `url.txt`. Send the person:

* the URL, with a note that it opens on this machine only, unless you passed `--host`;
* the sittings, each with its size, and that each takes about an hour of careful reading;
* that they can close the tab and come back, because everything is saved as it happens.

Each question, reading check and explanation is one `claude -p` call. It runs on the person's account, with read-only tools confined to a snapshot of the head commit and the review folder. Pass `--model <name>` to choose the model. Pass `--fake` to try the page without calling Claude.

**When the person reads on a tablet or phone on the same network,** pass `--host <this machine's network address>`, such as from `ipconfig getifaddr en0`. Tell them anyone on that network who has the link can use the page.

**When the page cannot open on any of the person's devices,** do not start the server. Send them `full.diff` with the sittings listed, ask for their reading of each, and correct each reading yourself, as `prompts/reviewer.md` says.

## 5. Wait, then report

Do not poll the server. When it exits, it has printed `REVIEW FINISHED <path>` and written `review.md` there. If the person returns to the chat before then, read `state.json` to see where they are.

Read `review.md`, then tell the person:

* each sitting whose last check was `partly` or `wrong`, or that was not marked understood, with the one point they missed. These are where their understanding is thinnest. Offer to go through them.
* nothing about the sittings they got right.

When the building skill called you, give it the path to `review.md`. The person's readings, in their own words, go into the merge request's description.
