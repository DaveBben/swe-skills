# Slicing stories

A story is thin enough when the person can hold all of it in their head while they build it, and can check it is done by trying it. Too big a story turns into a pile of code nobody designed. Too thin, and it stops being something a user notices.

## What a story is

* **A vertical slice:** it cuts through every layer one outcome needs, from what the user does to what they get back. "Switch the kitchen lights by voice" is a story. "The Home Assistant client", "the backend part" and "the UI part" are not.
* **Not a task.** Splitting a story keeps each piece something a user notices. Breaking it into tasks does not, and is the person's to do while they build it.
* **One outcome a person can check,** by trying it, with criteria in real values. A story covers one journey's main path, or one rule, variation or failure added to a journey that already exists. Criteria that describe several different outcomes are several stories.

## When to split

* **Split when the person would prioritise the criteria differently.** That is the test. Ask: "If only some of these could ship this week, which?" Criteria they would put in different weeks belong to different stories.
* **Count the criteria as a hint only.** More than about 5 or 6 is a prompt to check for a split. Many examples of one rule can also mean a concept nobody has named yet: name it, and the examples shrink.
* **Aim for one to three days of work.** A story that looks longer probably holds two.
* **Split again** when the person cannot say what done looks like in one sentence.

## How to split

Try these in order, and keep the first that leaves each piece something a user notices:

* **Workflow steps:** the first and last step now, the middle steps later. "Wake, hear, switch, reply" before "ask again when unclear".
* **Business rule variations:** one rule now, its variations later. "A named area" before "the speaker's own room".
* **Data variations:** one kind of input now. "One area" before "several areas in one request".
* **Simple or complex:** the simple case now, the hard cases later. "An exact area name" before "the nearest-sounding name".
* **Defer performance:** make it work, then make it fast, as its own story. The speed limit itself is a PRD constraint, kept by every story.
* **Break out a spike:** when an unknown blocks the slice, a timeboxed spike answers it first, by the spike skill.

## Order

* **For a new product, the first story is the walking skeleton:** the simplest complete version of the main journey, which a person can finish from start to end, through every component, hard-coded where needed. For a voice assistant: say the wake word and "turn on the kitchen light", and that one light turns on. All the groundwork goes into it, each piece in its thinnest form, and each later story adds one rule, variation or failure to it.
* **Then order by what building it will teach first, then by value.** A story that tests the riskiest assumption comes early, even if it is used less.

## Not criteria

* **Constraints:** a limit every story must keep, such as speed, accuracy, offline use or privacy, is a PRD constraint (`C-n`). The story names it by ID and never copies it.
* **Targets only time can measure,** such as "at most one false wake a week", are PRD success measures, checked after launch. A merge never waits on them.

## A worked example

One story, "Turn all lights in an area on or off by voice", had 21 criteria and became 14 merge requests. It mixed outcomes the person would have put in different weeks. Sliced, it is six stories of two to four criteria each:

1. **Switch one named area on or off.** The walking skeleton: the area switches, an unknown area is refused, and an area already in the asked state says so.
2. **The wake word anywhere in the sentence,** and woke but heard nothing.
3. **Requests versus talk,** and requests it can't do.
4. **The whole house,** and the speaker's own room when no room is named.
5. **Several areas in one request,** the nearest-sounding name, and new or renamed areas.
6. **When things fail:** lights that don't respond, Home Assistant down, a second request while busy, and its own thinking failing.

Five of the 21 were never criteria. Accuracy across the room, speed, offline use and privacy are PRD constraints, checked for every story. At most one false wake a week is a success measure, checked after launch.
