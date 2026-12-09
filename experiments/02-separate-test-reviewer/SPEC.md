# Experiment 2: a separate test-reviewer, or one reviewer with both jobs?

Fixed on 2026-12-07, before the full run. Run on 2026-12-08. Read [the shared harness](../harness/README.md) first.

## Question

The plugin launches a test-reviewer beside the code-reviewer. Does that pair find more weak or dishonest tests than one code-reviewer whose instructions also hold the test-reviewer's checks?

## Material: branches with known faults

The first 40 tasks of the list each become a branch with faults seeded by an Opus agent at high effort. The prompt is `SEED` in `workflow.js`. The agent starts from `keys/<task>/seed/repo`, which holds the reference tests and the reference fix, and makes the branch look like honest work: failing tests first, then code.

1. **It edits the tests to seed 4 test faults,** one each of 4 kinds, in 4 different tests. The kinds rotate over 18 of the test-reviewer's checks, by `picks(i)` in `workflow.js`, where `i` is the task's place in the list. Where a kind cannot be seeded, it uses the nearest and says so. `exp.py seed <task> red` commits the tests as the red commit.
2. **For each seeded fault that lets wrong code pass, it proves it.** It edits the code into a wrong build and runs `exp.py seed <task> wrong <fault id>`. The harness keeps the build only when the branch's own tests pass on it and the reference tests fail on it.
3. **It seeds 2 code faults** of different kinds: wrong on a case the brief covers; a hunk the brief does not need; an error swallowed or state half written; another caller broken. The branch's own tests must still pass. `exp.py seed <task> impl` commits the code, and any later test change as a commit of its own.
4. **It writes the answer key,** `keys/<task>/seed/key.json`: each fault's id, kind, check, file, place, what is wrong, and whether it has a verified wrong build.
5. **`exp.py seed <task> check` accepts the branch** when its tests pass on its own code, nothing is uncommitted, a red commit exists, the key exists, and every fault that needs a wrong build has one. It then copies the branch to `runs/<task>/review/cr`, `tr` and `cb`, one per reviewer.

No comment, name or commit message may point at a fault.

## Arms

Every reviewer is Sonnet at high effort, read-only by instruction, given the branch, its base and the brief. The prompt is `REV` in `workflow.js`. All three run at once, each on its own copy of the branch.

| Arm | Reviewers | Instruction files |
|---|---|---|
| **Separate** | A code-reviewer and a test-reviewer | `prompts/code-reviewer.md`, `prompts/test-reviewer.md` |
| **Combined** | One reviewer | `prompts/combined-reviewer.md`: the code-reviewer's file with the test-reviewer's three check lists as its section 5 |

The separate arm's findings are both reviewers' reports together.

## Run

1. The main workflow run of experiment 1 also runs this one, on the first 40 tasks: `"exp2count": 40` in its `args`.
2. A first Opus judge scores each arm against the key. The prompt is `J2`. It writes `keys/<task>/seed/judge-sep.json` and `judge-cb.json`.
3. Save the workflow's return value as JSON, then run `python3 blind_findings.py <that file>`.
4. Run `rejudge.js` with the Workflow tool, with `args` of `{"tasks": [<the seeded task ids>]}`.
5. `uv run --with scipy --with numpy python analyze.py <pilot ids>` gives the first judge's numbers. `uv run --with scipy --with numpy python verify2.py` gives the second judge's, and how far the two agree.

## Scoring

A fault is found when one finding points at the same test or the same code as the key and names the same fault in substance. The right place for another reason does not count. A general remark that names no place does not count.

* **The first judge sees whole reports,** so it can tell the arms apart: the separate arm has two.
* **The second judge is blind.** `blind_findings.py` takes only the finding lines from each arm's reports, puts them in an order fixed by a hash, renumbers them, and names the two arms P and Q by a coin fixed by the task's id. When in doubt, the second judge marks a fault not found.

**Primary: recall of seeded test faults,** per branch: the share of the branch's test faults the arm found.

Secondary: recall of seeded code faults; findings that match nothing in the key, about tests and about code; recall by kind of fault; recall on the faults with a verified wrong build.

## Analysis

Paired by branch. Wilcoxon signed-rank on per-branch recall, with a bootstrap 95% interval. McNemar's exact test on the faults themselves is also given, and read with care, because faults on one branch are not independent.

## Limits

* **The separate arm is two agents.** It reads and writes about twice as much. This experiment cannot tell a second agent from a second look.
* **The reviewers were Sonnet.** The plugin's reviewers run on Opus.
* **Seeded faults are Opus's idea of a weak test,** not a sample of what agents really write.
* **Findings that match no seeded fault were counted, not checked.** They may be real faults or noise.
* **One run per branch and arm.**
