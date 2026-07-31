---
description: Write current project state to .claude/STATE.md
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(git log:*), Bash(git status:*), Bash(git diff:*)
---

Write or update `.claude/STATE.md` in the current project root.

Rules:
- Rewrite Where we are, Open (me), Open (you). These reflect NOW.
- APPEND to Decisions. Never edit or delete an existing decision line.
- Facts only. No plans I did not agree to. No filler.
- If a section is empty, write "none". Do not invent items.
- Keep the whole file under 60 lines. Prune stale open items, not decisions.

Structure:

# STATE

Updated: <date>

## Where we are
2 sentences max.

## Open (me)
What is blocked on Yuval.

## Open (you)
What the agent should pick up next. "nothing" = no queued work.

## Decisions
- <date> | <decision> | <one-line why>

Check `git log --oneline -10` and `git status` for anything I did outside this session.
Confirm in one line when written. Do not summarize the file back to me.
