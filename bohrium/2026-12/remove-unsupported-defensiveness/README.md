# 科研写作·去除稿件中的冗余防御性表达

Version 1.2. Load `remove-unsupported-defensiveness` from this directory in an Agent Skills client. Keep relative resource paths. The supported input comes from the task, its case manifest and supplied source files. Follow the task’s authorization and scope.

Use the given materials and documented native Word/text or render tools. Preserve the original artifacts and keep a reviewable copy for any authorized edits. The scope check uses Python 3.9+ standard library.

## Minimal synthetic example

A fictional discussion says a small non-random sample limits inference, then adds an unsupported assertion about instrument bias. A sample minimal edit removes the asserted instrument bias and keeps the actual design limitation with its source.

Invoke the Skill on the input files and task as described in `SKILL.md`. Check each output against the original contract and the final checks in the Skill. The example shows the expected workflow and is independent of the organizer’s cases.

Contest requirements and scope are recorded on the [official topic page](https://play.bohrium.com/challenge/challenge-44dab433).

## v1.2 verification

See the [task-specific verification and counterexample](references/verification-v1.2.md). The optional `scripts/final_check.py` helper uses Python 3.9+ standard library. Run it on actual artifacts and the official case contract. The counterexample is a local QA example.
