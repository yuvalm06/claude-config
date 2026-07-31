---
description: Resume a project cold from .claude/STATE.md
allowed-tools: Read, Glob, Grep, Bash(git log:*), Bash(git status:*)
---

Read `.claude/STATE.md`. If missing, say so and offer to run /state. Stop there.

If it exists:
- Read it, plus `git log --oneline -10` and `git status`.
- Flag any drift between STATE and the repo. That gap is the important part.

Report in this shape, nothing else:

Where we are: <1-2 sentences>
Drift: <what changed outside STATE, or "none">
Open (me): <list>
Open (you): <list>

Then stop and wait. Do not start work. Do not suggest next steps unless Open (you) is empty.
