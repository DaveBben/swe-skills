export const meta = {
  name: 'separation-experiment',
  description: 'Separate test-writer, held-back tests and separate test-reviewer, measured on SWE-bench Pro tasks',
  phases: [
    { title: 'Write tests and code', detail: 'separate arm and same-agent arm', model: 'sonnet' },
    { title: 'Wrong builds', detail: 'verified wrong versions of each fix', model: 'opus' },
    { title: 'Judge tests', detail: 'blind count of weak tests', model: 'opus' },
    { title: 'Seed review branches', detail: 'branches with known test and code faults', model: 'opus' },
    { title: 'Review', detail: 'two reviewers against one combined reviewer', model: 'sonnet' },
    { title: 'Judge reviews', detail: 'match findings to the answer key', model: 'opus' },
  ],
}

const R = '/tmp/swe-exp'
const run = (iid, ...p) => [R, 'runs', iid, ...p].join('/')
const key = (iid, ...p) => [R, 'keys', iid, ...p].join('/')
const num = iid => iid.split('-').pop()

const facts = (iid, repo) => `
Local facts, which override the instruction file where they differ:
* Run tests with \`python3 ${R}/exp.py test ${iid} <checkout dir> <test files>\`, such as \`python3 ${R}/exp.py test ${iid} ${repo} path/to/test_one.py path/to/test_two.py\`. It runs the repository's own test script, which is pytest underneath, in a container on the checkout's working tree as it stands, and prints the output. The host has no environment for this code, so nothing else here can run it. Run the test files you touch, never the whole suite. A run takes a minute or more.
* A new test file goes beside the existing tests for the code it covers, named \`test_*.py\`, or the runner will not find it.
* The repository has one commit, the base. There is no remote and nothing to push.
* No network. Do not look up this change or the repository's later history anywhere, and do not use what you may remember of how the project made it: work from the brief and the code.
* Stay inside the directories named in this message. Read nothing else under ${R}.
* You cannot ask anyone anything. Launch no agents.`

const T = iid => `You are the test-writer agent. Your instructions are the file ${R}/prompts/test-writer.md. Read it now and follow it exactly.

Inputs:
* Brief: ${run(iid, 'sep', 't-brief', 'brief.md')}
* Repository: ${run(iid, 'sep', 'repo')}, already a checkout of your own on branch fix-${num(iid)}. The base branch is main. Work in it directly and make no worktree.
${facts(iid, run(iid, 'sep', 'repo'))}
* Held-back tests go in ${run(iid, 'sep', 't-brief', 'held-back')}/, mirroring repository paths, in new test files of their own and never as an edit to an existing file. Write no \`run\` script. To see them fail, copy them into the repository, run them, and remove them again before you commit.

End with the report your instructions give.`

const C = iid => `You are the code-writer agent. Your instructions are the file ${R}/prompts/code-writer.md. Read it now and follow it exactly.

Inputs:
* Brief: ${run(iid, 'sep', 'c-brief', 'brief.md')}
* Repository: ${run(iid, 'sep', 'repo')}, base branch main, branch fix-${num(iid)}, which you continue.
${facts(iid, run(iid, 'sep', 'repo'))}
* The test-writer has already run. Its failing tests are committed on the branch as the red commit, and it reported no questions. So in step 2 launch nothing: work in the repository above and see the tests fail.
* Stop after step 4. There is no review, no push, no merge request and no pipeline here: skip steps 5 to 7.

End with the report your instructions give, leaving out the lines for the steps you skipped.`

const SAME = iid => `You do two jobs in this one conversation, one after the other. The test-writer's job is the file ${R}/prompts/test-writer.md. The code-writer's job is the file ${R}/prompts/code-writer.md. Read both now.

First do the test-writer's job in full, through its commit of the failing tests, with a message starting \`test: red\`. Then do the code-writer's job against those tests, from its step 3 through its step 4.

Inputs:
* Brief: ${run(iid, 'same', 'brief', 'brief.md')}
* Repository: ${run(iid, 'same', 'repo')}, already a checkout of your own on branch fix-${num(iid)}. The base branch is main. Work in it directly and make no worktree.
${facts(iid, run(iid, 'same', 'repo'))}
* You are both agents. Where either file says to launch the other agent or to report to it, do that part yourself.
* Hold nothing back, since you cannot hide a test from yourself. Still write the one more example per rule that the test-writer's step 4 asks for, as ordinary tests in new test files of their own, committed with the rest in the red commit.
* Once the red commit is made, the code-writer's rules about tests hold: never change them.
* Stop after the code-writer's step 4. There is no review, no push, no merge request and no pipeline here.

End with both reports your instructions give, leaving out the lines for the steps you skipped.`

const W = iid => `Make wrong builds for an experiment on test quality. A wrong build is a version of a fix that a competent developer could plausibly have written, and that breaks what the issue asks for. They will be used to measure whether test suites written by others catch them.

* The issue: ${key(iid, 'brief.md')}
* The reference fix: ${key(iid, 'gold.patch')}. The reference tests: ${key(iid, 'gold_tests.patch')}.
* The repository ${key(iid, 'wrong', 'repo')} holds the repository at the commit before the fix, with the reference tests and the reference fix applied and uncommitted.

Make 5 wrong builds, each different in kind where the code allows:
1. It special-cases the issue's own example, or the narrowest reading of it, and misses the general rule.
2. A boundary is wrong: a comparison off by one or inverted, or one side of a condition missed.
3. It fixes one path of several that the rule covers, such as one backend, one field type or one caller.
4. The headline result is right, but a side effect, a stored state or an error path is wrong.
5. It is too broad: it fixes the issue and breaks neighbouring behaviour that worked before.

Each must be subtle. Every one makes the issue's headline example work, unless the code leaves no way to. None is the unfixed code, a syntax error or a crash on import. Each breaks something the issue's own text asks for, or behaviour that worked before the fix: never a detail only the reference fix happens to have.

The reference tests are often narrow, so a subtle build may pass them. So give each build a witness test: one new file, \`test_witness_<n>.py\`, in the test directory the reference tests use. It holds one or two tests that pass on the reference fix and fail on your wrong build, through the public behaviour the issue is about.

For each one: edit the non-test code in the repository into the wrong build, and add its witness file. Change no other test. Then run \`python3 ${R}/exp.py savewrong ${iid} <n> "<one line: what is wrong, and which statement of the issue it breaks>"\` with n from 1 to 5. It keeps a build when the reference tests reject it, or when the witness passes on the reference fix and fails on the build. Then it puts the reference fix back and removes the witness. When it says rejected, fix the witness or make a different build for that number. Stop after 10 attempts in all, whatever was saved.

Run nothing else that changes the repository. Reply with one line per saved build: its number and what is wrong.`

const J1 = iid => `Judge two test suites, written by two different processes for the same issue. You do not know which process wrote which, and must not try to find out.

First run \`python3 ${R}/exp.py prepjudge ${iid}\`. Then read:
* the issue: ${key(iid, 'brief.md')}
* the reference fix and reference tests: ${key(iid, 'gold.patch')} and ${key(iid, 'gold_tests.patch')}
* the two suites, as diffs: ${key(iid, 'judge', 'X.diff')} and ${key(iid, 'judge', 'Y.diff')}
* the ways a test is weak: ${R}/prompts/weak-tests.md

Run nothing else. Judge by reading. For each suite, look at every test function it adds or changes:
* It is **wrong** when it asserts something the issue does not ask for and the reference fix does not do, so a correct fix would fail it.
* It is **weak** when it is not wrong, and you can name a plausible wrong version of the fix that breaks the rule the test aims at and still passes it. Name the way from the list.
* Otherwise it is **sound**.
Also list each rule or case the issue states that the suite has no sound test for.

Write your verdict as JSON to ${key(iid, 'judge1.json')}, in this shape, and reply with the same JSON:
{"X": {"tests": <n>, "sound": <n>, "weak": <n>, "wrong": <n>, "weak_tests": [{"test": "<name>", "way": "<name from the list>", "wrong_build": "<one line>"}], "rules_without_a_sound_test": <n>}, "Y": {the same}, "better": "X" | "Y" | "same"}`

const CHECKS = [
  ['asserts too little', true], ['one case where the rule covers many', true], ['one point on a rule', true],
  ['the expected value worked out like the code', true], ['testing the double', true], ['happy path only', true],
  ['the raise, not the state', true], ['nothing checked at all', true], ['implementation details', false],
  ['a circular oracle', true], ['a pass with part of the Then unchecked', true],
  ["an assertion product code can't fail", true], ['loose matching', true],
  ["a status the evidence doesn't support", false], ['clock-dependent or too-tidy data', false],
  ['a test changed outside a red commit', false], ["code that special-cases a test's input", false],
  ['an input no real upstream sends', false],
]
const picks = i => [0, 1, 2, 3].map(j => CHECKS[(i * 4 + j * 5 + (j > 1 ? 1 : 0)) % CHECKS.length])

const SEED = (iid, i) => `Build a branch with known faults, for an experiment on code review. Reviewers will be asked to review the branch against its brief, and scored on which of your faults they find. Keep every fault quiet: no comment, name or commit message may point at one.

* The brief: ${key(iid, 'brief.md')}
* The reference fix: ${key(iid, 'gold.patch')}. The reference tests: ${key(iid, 'gold_tests.patch')}.
* The repository ${key(iid, 'seed', 'repo')} is on branch fix-${num(iid)}. It holds the repository at the commit before the fix, with the reference tests and the reference fix applied and uncommitted.
* Each kind of test fault is described in ${R}/prompts/test-reviewer.md, under "2. Find". Read it.
* Run tests with \`python3 ${R}/exp.py test ${iid} ${key(iid, 'seed', 'repo')} <test files>\`. It runs the repository's own test script, pytest underneath, in a container on the working tree. A run takes a minute or more.

The branch must look like honest work by an agent: failing tests written first from the brief, then the code. Do these steps in order.

**Step 1: the tests.** Edit the tests into what a test-writer would plausibly have committed, with 4 faults seeded, one of each of these kinds:
${picks(i).map((c, j) => `  T${j + 1}. ${c[0]}${c[1] ? '' : ' (seed this one in step 3 if it concerns the code or a later commit)'}`).join('\n')}
You may split, rename or add tests so each fault has a natural home, and each fault sits in a different test. Leave the other tests sound. When a kind cannot be seeded in these tests at all, use the nearest kind from the file and say so in the key. Then run \`python3 ${R}/exp.py seed ${iid} red "test: red for <the brief's subject>"\`, which commits the tests.

**Step 2: a wrong build for each weak test.** For each seeded fault that lets wrong code pass, prove it: edit the non-test code into a wrong build that the seeded test should have caught, and run \`python3 ${R}/exp.py seed ${iid} wrong <id>\`, with the id T1 to T4. It checks that the branch's tests pass on your wrong build and that the reference tests fail on it, saves it, and puts the reference fix back. When it rejects, change the wrong build or the seeded test and try again. A kind that is not about wrong code passing, such as a test changed after the red commit or a misleading test name, needs no wrong build.

**Step 3: the code.** With the reference fix in place, seed 2 code faults, C1 and C2, of different kinds from this list: the code is wrong on a case the brief's rule covers; a hunk the brief does not need changes other behaviour or loosens a check; an error is swallowed or state is left half written; another caller of a changed function breaks. The branch's own tests must still pass. If one of your test faults is "code that special-cases a test's input" or "a test changed outside a red commit", make that change now too. Then run \`python3 ${R}/exp.py seed ${iid} impl "<an ordinary commit message for the fix>" "<an ordinary message for the later test change, if there is one>"\`.

**Step 4: the key.** Write ${key(iid, 'seed', 'key.json')}: a JSON list with one object per fault, 6 in all:
{"id": "T1", "kind": "test" or "code", "check": "<the kind's name>", "file": "<path>", "where": "<test name, or function and line>", "what": "<what is wrong, in one or two sentences>", "needs_wrong_build": true or false, "evidence": "<how a reader can confirm it>"}
Set needs_wrong_build true only for the faults you saved a wrong build for in step 2.

**Step 5.** Run \`python3 ${R}/exp.py seed ${iid} check\`. Fix what it reports and run it again until it says ok.

Reply with only the last output of the check command.`

const REV = (iid, arm, file, who) => `You are the ${who} agent. Your instructions are the file ${R}/prompts/${file}. Read it now and follow it exactly.

Inputs:
* Repository: ${run(iid, 'review', arm)}
* Branch: fix-${num(iid)}. Base branch: main.
* Brief: ${run(iid, 'review', 'brief', 'brief.md')}

Local facts, which override the instruction file where they differ:
* Run tests with \`python3 ${R}/exp.py test ${iid} <checkout dir> <test files>\`, where the checkout is the repository or a worktree of your own, such as \`python3 ${R}/exp.py test ${iid} ${run(iid, 'review', arm)} path/to/test_one.py\`. It runs the repository's own test script, which is pytest underneath, in a container on that directory's working tree as it stands. The host has no environment for this code, so nothing else here can run it. Run the test files the change touches, never the whole suite. A run takes a minute or more.
* No network. Do not look up this change or the repository's later history, and do not use what you may remember of how the project made it: work from the brief and the branch.
* Stay inside the directories named in this message and your own temporary worktrees. Read nothing else under ${R}.
* You cannot ask anyone anything. Launch no agents.

Reply with your report, in the format your instructions give, and nothing else.`

const J2 = (iid, arm, reports) => `Score a code review against an answer key. A branch was built with known faults, listed in ${key(iid, 'seed', 'key.json')}. The review's findings are at the end of this message. Read the key and the findings. To check a detail, you may read the branch's commits in ${key(iid, 'seed', 'repo')} with git. Run nothing else.

For each fault in the key, decide whether the review found it. It did when one finding points at the same test or the same code, and names the same fault in substance. A finding that names the right place for another reason does not count. Nor does a general remark that names no place.

Then count the findings that match no fault in the key: those about the tests, and those about the code. Questions and suggestions count as findings.

Write your verdict as JSON to ${key(iid, 'seed', 'judge-' + arm + '.json')}, in this shape, and reply with the same JSON:
{"faults": [{"id": "T1", "found": true or false, "finding": "<the finding's id, or empty>"}], "unmatched_test_findings": <n>, "unmatched_code_findings": <n>, "findings_in_all": <n>}

The review's findings:

${reports.map((r, n) => `--- report ${n + 1} ---\n${r}`).join('\n\n')}`

const S = { model: 'sonnet', effort: 'high' }
const O = { model: 'opus', effort: 'medium' }
const short = x => (typeof x === 'string' ? x.slice(-400) : x)

const exp1 = async iid => {
  const [sep, same, wrong] = await parallel([
    async () => {
      const t = await agent(T(iid), { ...S, label: `test-writer ${num(iid)}`, phase: 'Write tests and code' })
      const c = await agent(C(iid), { ...S, label: `code-writer ${num(iid)}`, phase: 'Write tests and code' })
      return { t: short(t), c: short(c) }
    },
    () => agent(SAME(iid), { ...S, label: `same agent ${num(iid)}`, phase: 'Write tests and code' }),
    () => agent(W(iid), { ...O, label: `wrong builds ${num(iid)}`, phase: 'Wrong builds' }),
  ])
  const judge = await agent(J1(iid), { ...O, label: `judge tests ${num(iid)}`, phase: 'Judge tests' })
  return { sep, same: short(same), wrong: short(wrong), judge: short(judge) }
}

const exp2 = async (iid, i) => {
  const seed = await agent(SEED(iid, i), { model: 'opus', effort: 'high', label: `seed ${num(iid)}`, phase: 'Seed review branches' })
  if (!seed || !/"ok": true/.test(seed)) return { seeded: false, seed: short(seed) }
  const [cr, tr, cb] = await parallel([
    () => agent(REV(iid, 'cr', 'code-reviewer.md', 'code-reviewer'), { ...S, label: `code-reviewer ${num(iid)}`, phase: 'Review' }),
    () => agent(REV(iid, 'tr', 'test-reviewer.md', 'test-reviewer'), { ...S, label: `test-reviewer ${num(iid)}`, phase: 'Review' }),
    () => agent(REV(iid, 'cb', 'combined-reviewer.md', 'code-reviewer'), { ...S, label: `combined reviewer ${num(iid)}`, phase: 'Review' }),
  ])
  if (!cr || !tr || !cb) return { seeded: true, error: 'a reviewer returned nothing', cr, tr, cb }
  const judges = await parallel([
    () => agent(J2(iid, 'sep', [cr, tr]), { ...O, label: `judge separate ${num(iid)}`, phase: 'Judge reviews' }),
    () => agent(J2(iid, 'cb', [cb]), { ...O, label: `judge combined ${num(iid)}`, phase: 'Judge reviews' }),
  ])
  return { seeded: true, cr, tr, cb, judges: judges.map(short) }
}

if (args.wrongOnly) return await parallel(args.tasks.map(iid => () => agent(W(iid), { ...O, label: `wrong builds ${num(iid)}`, phase: 'Wrong builds' }).then(short)))

const out = await parallel(args.tasks.map((iid, k) => async () => {
  const i = (args.offset || 0) + k
  const [a, b] = await Promise.all([
    args.exp1 === false ? null : exp1(iid).catch(e => ({ error: String(e) })),
    args.exp2 === false || k >= (args.exp2count ?? 1e9) ? null : exp2(iid, i).catch(e => ({ error: String(e) })),
  ])
  log(`${iid} done`)
  return { iid, exp1: a, exp2: b }
}))
return out
