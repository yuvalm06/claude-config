---
description: Resume a project cold from .claude/STATE.md
allowed-tools: Read, Glob, Grep, Bash(git log:*), Bash(git status:*)
---

Read `.claude/STATE.md`. If missing, look for an open /org run: a `work/*/log.md` that does not end in `DONE`. Report that instead. If there is none either, say so and offer to run /state. Stop there.

If it exists:
- Read it, plus `git log --oneline -10`, `git status`, and the last lines of each `work/*/log.md`.
- Flag any drift between STATE and the repo. That gap is the important part.

Report in this shape, nothing else:

Where we are: <1-2 sentences>
Drift: <what changed outside STATE, or "none">
Org runs: <slug, stage, gate it is waiting on, or leave this line out>
Due: <any FOLLOW UP whose date has passed, or leave this line out>
Open (me): <list>
Open (you): <list>

Then stop and wait. Do not start work. Do not suggest next steps unless Open (you) is empty.
