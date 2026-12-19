# Decision record template

One file per hard-to-undo choice, as `docs/decisions/NNNN-<slug>.md`, numbered in order: `0001-wake-word-engine.md`. Write it in the person's reasons, not yours. A record is never edited to say something else: when a decision changes, write a new record, and set the old one's status to `Replaced by NNNN`.

```markdown
# NNNN. <the decision, as a short phrase: "Wake word runs on openWakeWord">

Date: <YYYY-MM-DD> · Status: accepted | replaced by NNNN · Story: <issue link>

## Context

<what forced the choice, in two to four sentences: the need, the constraint (C-n) or criterion (AC-n) it serves, and what makes it hard to undo>

## Options

- **<option>:** <what it gives, and what it gives up>
- **<option>:** <what it gives, and what it gives up>

## Decision

<the option chosen, and the person's reason>

## Consequences

<what gets easier, what gets harder, and what would make us revisit it>
```
