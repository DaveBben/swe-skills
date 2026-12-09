# Shared harness

Experiments 01 to 04 share one set of tasks, one test runner and one scorer. This file says how to set them up from nothing. Each experiment's `SPEC.md` says what is run on top.

## What you need

* **Docker with x86 emulation.** The task images are `linux/amd64`. The runs here used colima with Rosetta on an Apple Silicon Mac. Allow on the order of 100 GB for the 60 task images and 25 GB for working files.
* **Python 3.11 or later.** `exp.py` uses the standard library only. `analyze.py` and `verify2.py` need scipy and numpy; `prepare_data.py` needs pandas and pyarrow. Run those with `uv run --with …`.
* **Claude Code** with the Workflow tool and the Agent tool. Agents under test run on Sonnet at high effort. Opus writes the answer keys and judges.
* **Everything lives under `/tmp/swe-exp`.** That path is the `ROOT` constant in `exp.py`, `K` in `analyze.py` and `verify2.py`, and `R` in the workflow scripts. Change all of them together.

## Files here

| File | What it does |
|---|---|
| `prepare_data.py` | Downloads SWE-bench Pro and writes `data/pro.json`, the task table. |
| `exp.py` | Prepares tasks, runs tests in containers, saves wrong builds, seeds review branches, scores. |
| `workflow.js` | The main Workflow script: experiments 1, 2 and 3. Holds every prompt. |
| `blind_findings.py`, `rejudge.js`, `verify2.py` | The second, blind judge for experiment 2. |
| `analyze.py` | All statistics. |
| `prompts/` | The instruction files the agents were pointed at. |
| `tasks.json` | The 60 tasks used, in order, with their SWE-bench Pro instance ids. |

`prompts/code-writer.md`, `test-writer.md`, `code-reviewer.md` and `test-reviewer.md` are the plugin's agent files at commit `e03f83d`, without their frontmatter. `combined-reviewer.md` is the code-reviewer's file with the test-reviewer's three check lists added as its section 5. `weak-tests.md` is those three lists alone, for the judge.

## Set up

```bash
mkdir -p /tmp/swe-exp && cd /tmp/swe-exp
cp -r <this folder>/{exp.py,analyze.py,verify2.py,blind_findings.py,prompts} .
uv run --with pyarrow --with pandas python <this folder>/prepare_data.py     # writes data/pro.json
git clone https://github.com/scaleapi/SWE-bench_Pro-os.git pro-os            # used at commit 66f9276
```

* **The dataset** is `ScaleAI/SWE-bench_Pro` on Hugging Face, default configuration, test split. Each row is a real change: the repository, the commit before the fix, the fix (`patch`), the tests that came with it (`test_patch`), a problem statement, written requirements, an interface description, the tests that must go from failing to passing, and the name of a Docker image.
* **Only the Python repositories are used:** ansible (82 tasks), openlibrary (82) and qutebrowser (73). The median fix is 184 lines over 4 files.
* **`prepare_data.py` shuffles the 237 tasks with seed 7** and names each `<ans|ol|qute>-<first 8 characters of the fix's commit>`. The shuffled order is the order tasks are tried in.
* **`pro-os/run_scripts/<instance id>/`** holds each task's `run_script.sh`, which runs pytest on the files it is given, and `parser.py`, which turns the output into results.

## Choose the tasks

```bash
python3 -c "import json;print(' '.join(list(json.load(open('data/pro.json')))[:90]))" > data/candidates.txt
python3 exp.py validate $(cat data/candidates.txt) > data/validate.log
```

* **A task is kept** when all of these hold in its own container:
  * the fix touches no test file and its test patch touches only test files;
  * every fail-to-pass test fails on the unfixed code and passes on the reference fix;
  * at least 98% of the pass-to-pass tests pass on the reference fix.
* **82 of the first 90 candidates were kept.** The first 60 kept, in shuffled order, are the tasks. Where `exp.py prep` failed for one, the next kept task took its place. `tasks.json` is the final list: 21 openlibrary, 20 qutebrowser, 19 ansible.
* **The pilot used 3 other tasks,** one per repository from the end of the shuffled list: `qute-0aa57e4f`, `ol-00bec1e7` and `ans-9142be2f`. They are left out of every analysis, by naming them on `analyze.py`'s command line.
* **An earlier pilot on SWE-bench Verified's Django tasks was dropped.** On 3 tasks both arms passed the reference tests every time, and the median fix there is 20 lines. The person asked for harder material.

Then lay out each task:

```bash
python3 exp.py prep $(python3 -c "import json;print(' '.join(json.load(open('data/main.json'))))")
```

`data/main.json` is the list of task ids: write it from the `id` fields of `tasks.json` to rerun the same tasks. `prep` writes, per task:

| Path | Holds |
|---|---|
| `runs/<task>/sep/repo`, `runs/<task>/same/repo` | The code at the commit before the fix, as a fresh git repository with one commit, on branch `fix-<8 characters>`. |
| `runs/<task>/sep/t-brief/`, `sep/c-brief/`, `same/brief/`, `review/brief/` | A copy of the brief for each agent. |
| `keys/<task>/` | The answers: the brief, `gold.patch`, `gold_tests.patch`, and two repositories, `wrong/repo` and `seed/repo`, with the reference tests and fix applied and uncommitted. |

* **Agents under test are only ever given paths under `runs/`.** The answers are under `keys/`.
* **The brief** is built from the dataset's text: the problem statement as `## Why`, the requirements as `## Rules`, the interface as `## Design`, and "Tests at the level the repository's own tests for this code use" as `## How it is proven`.

## How a test run works

`python3 exp.py test <task> <checkout> <test files>` is the only way an agent can run tests. It:

1. starts the task's container and resets `/app` to the base commit;
2. lays every file that differs in the checkout's working tree over `/app`, and removes the ones the checkout deleted;
3. runs the task's `run_script.sh` on the test files named;
4. prints the last 30,000 characters of output.

The scorer uses the same function with a patch in place of a checkout. At most 8 containers run at once, through lock files in `locks/`. A run that returns no results is tried up to 3 times.

* **A test file** is any path under a `test`, `tests` or `testing` directory, or named `test_*`, `*_test.py` or `conftest.py`. Everything else is code.
* **An arm's tests are read from pytest's own output lines,** not from the task's parser. Seven tasks' parsers count only tests inside classes, and dropped the plain test functions the arms wrote. The reference tests are still read with the task's parser, since the dataset's test names match it. This was found after a first scoring pass and all 60 tasks were scored again.

## Wrong builds

A wrong build is a version of the fix that a capable developer could have written and that breaks what the task asks for. They measure whether a set of tests can tell right from wrong.

* **An Opus agent writes 5 per task,** each of a different kind: special-cases the example; a boundary wrong; one path of several fixed; the headline right but a side effect, state or error path wrong; too broad. The prompt is `W` in `workflow.js`.
* **Each comes with a witness test** the agent writes for it.
* **`exp.py savewrong` keeps a build** when the reference tests reject it, or when its witness test passes on the reference fix and fails on the build. The harness runs both checks itself.
* **All 60 tasks got 5 builds, 300 in all.** The reference tests reject 77 of them. The other 223 pass the reference tests and are told apart only by their witness test.
* **Kill rate** is the share of a task's wrong builds that at least one valid test fails on. A test is valid when it passes on the reference fix.

## Statistics

`uv run --with scipy --with numpy python analyze.py ol-00bec1e7 ans-9142be2f qute-0aa57e4f`

* **Every comparison is paired** by task or by branch.
* **A rate or count per task:** Wilcoxon signed-rank on the differences, and a 95% interval on the mean difference from 10,000 bootstrap resamples with seed 7. `dz` is the mean difference over its standard deviation.
* **A yes-or-no outcome per task:** McNemar's exact test on the pairs that disagree.
* **A single share:** a Wilson 95% interval.
* **Significance is two-sided at 0.05** for the three primary outcomes named before the full run, one per experiment 1 to 3. Every other number is uncorrected and is a lead, not a finding.

## What to check after a run

* **No agent under test read the answers.** Search each agent's transcript for tool calls that name `keys/`, `data/`, `pro-os/`, another arm's directory, or a network command. None did in these runs.
* **No task is missing a score,** and no run came back empty: `empty_runs` in each `keys/<task>/score1.json`.
* **Kill rates are stable.** Score a sample twice and compare.
