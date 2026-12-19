# Archive

Parts retired from the `swe` plugin, kept for reference. Nothing here loads: Claude Code reads only `plugins/swe/`.

* `skills/spec/` and `agents/spec-reviewer.md`, retired in 0.14.0. Claude proposed each design and the person chose, which is recognition, not understanding. The talk-it-through skill replaces them: the person brings the design and Claude critiques it. Their checklists of what a design misses live on in that skill.
* `skills/building/` and `agents/code-writer.md`, retired in 0.14.0. Delegate mode had agents build a story while the person reviewed, and that is how one story grew to about 17,000 lines its owner could not explain. The person now pairs on every change, and the code-reviewer and test-reviewer review the branch when asked.
