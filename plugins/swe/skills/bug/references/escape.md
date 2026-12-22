# Why a bug escaped (and how to harden the harness)

Find the escape point: the first check after the fault entered that should have caught it, and whether preventing that class costs less than the bug did. Pick its kind from the reproduction and git history:

* **No scenario:** no criterion or failure example covered the failing input or state. Name the missing scenario class.
* **No test:** a scenario covered it and no test did.
* **Weak oracle:** a test ran the faulty line and passed (often asserting only an exception without checking post-failure state). Strengthen or replace it with the reproduction.
* **Review:** the faulty line was in the diff of the `Entered:` commit's PR. Name it and the line.
* **Detectable:** a type, schema constraint, lint rule, or static fitness check would have blocked this class automatically.
* **Accepted escape:** a one-off, or the check costs more than the bug did. Add nothing.

## Close the compound loop

Don't leave `Escape:` as passive ticket prose. For every confirmed `Detectable`, `Weak oracle`, or `No test` escape (except `Accepted escape`):

1. **Name one concrete harness guardrail** at the tightest layer that catches the entire class—a type/schema constraint, lint/import rule in `post_edit_cmd` or CI, a Digital Twin/fixture edge case, or (last resort) a one-line `CLAUDE.md` rule.
2. **Offer to wire it now** alongside the bug fix (or invoke `harness` as an immediate follow-up) and verify the guardrail fails on the buggy code and passes on the fix.

For recurring bugs ("why do we keep getting these"): group reports by `Escape:`, `Entered:`, and faulty files, and propose one structural refactor or harness check for the largest group. A file with repeated fixes in `git log --oneline -- <file>` is a design finding: propose refactoring it as its own change.
