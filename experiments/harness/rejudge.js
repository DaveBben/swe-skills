export const meta = {
  name: 'blind-rejudge',
  description: 'Second, blind judging of the review findings against the seeded answer keys',
  phases: [{ title: 'Rejudge', detail: 'one judge per branch and arm, arm hidden', model: 'opus' }],
}
const R = '/tmp/swe-exp/keys'
const J = (iid, name) => `Score a list of code review findings against an answer key. A branch was built with known faults, listed in ${R}/${iid}/seed/key.json. The findings are in ${R}/${iid}/seed/blind-${name}.txt, one per line, with fields separated by |. Read both files. To check a detail, you may read the branch's commits in ${R}/${iid}/seed/repo with git. Run nothing else, and read no other file in that directory.

For each fault in the key, decide whether the findings contain it. A fault is found only when one finding points at the same test or the same code as the key, and names the same fault in substance: a reader who fixed what the finding says would fix the seeded fault. A finding that names the right place for another reason does not count. A general remark that names no place does not count. When in doubt, it is not found.

Then count the findings that match no fault in the key: those about tests, and those about code.

Write your verdict as JSON to ${R}/${iid}/seed/judge2-${name}.json, in this shape, and reply with the same JSON:
{"faults": [{"id": "T1", "found": true or false, "finding": "<the finding's id, or empty>"}], "unmatched_test_findings": <n>, "unmatched_code_findings": <n>, "findings_in_all": <n>}`
const out = await parallel(args.tasks.flatMap(iid => ['P', 'Q'].map(name => () =>
  agent(J(iid, name), { model: 'opus', effort: 'medium', label: `rejudge ${iid} ${name}`, phase: 'Rejudge' }).then(r => ({ iid, name, ok: !!r })))))
return out.filter(Boolean).length
