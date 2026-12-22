# Why a bug escaped (and how to harden the harness)

Identify the escape point—the first check after the fault entered that should have caught it—and judge whether preventing that class costs less than the bug did. Pick one kind from the reproduction and git history:

* **No scenario:** no criterion or failure example covered the input or state. Name the missing scenario class.
* **No test:** a scenario covered it, but no test pinned it.
* **Weak oracle:** a test executed the faulty line and still passed (often asserting only an exception without checking post-failure state). Strengthen or replace it with the reproduction.
* **Review:** the faulty line was in the introducing PR's diff. Name the PR and line.
* **Detectable:** a type, schema constraint, lint rule, or static fitness check would have blocked the class automatically.
* **Accepted escape:** a one-off, or prevention costs more than the bug. Add nothing.

## Close the compound loop

Never leave `Escape:` as passive ticket text. For every confirmed `Detectable`, `Weak oracle`, or `No test` escape (anything other than `Accepted escape`):

1. **Propose one concrete guardrail** at the tightest layer that catches the whole class—a type/schema constraint, lint/import rule in `post_edit_cmd` or CI, a recorded local fake / fixture edge case, or (last resort) a one-line `CLAUDE.md` rule.
2. **Offer to wire it now** alongside the fix (or invoke `harness` immediately after), verifying the check fails on the buggy code and passes on the fix.

For recurring bugs ("why do we keep getting these?"): group reports by `Escape:`, `Entered:`, and touched files, and propose one structural refactor or harness check for the largest cluster. A file with repeated fixes in `git log --oneline -- <file>` is a design smell—propose refactoring it as its own change.
