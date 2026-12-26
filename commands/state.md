---
description: Write current project state to .claude/STATE.md
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(git log:*), Bash(git status:*), Bash(git diff:*)
---

Write or update `.claude/STATE.md` in the current project root.

Rules:
- This file is disposable. Rewrite it fully every time.
- Facts only. No plans Yuval did not agree to. No filler.
- Never record decisions here. TODO.md owns the decision log.
- If a section is empty, write "none". Do not invent items.
- Keep the file under 25 lines.

Structure:

# STATE

Updated: <date>

## Where we are
2 sentences max. What we are trying to do and why. Never list files, paths, or file counts: git status already covers that.
If a `work/*/log.md` does not end in `DONE`, an /org run is open. Name it, its stage, and any gate it is waiting on.

## Open (me)
What is blocked on Yuval.

## Open (you)
What the agent should pick up next. "nothing" = no queued work.

Check `git log --oneline -10`, `git status`, and the last lines of each `work/*/log.md` for anything this session did not cover.
If you notice a decision worth recording, say so in one line and let Yuval add it to TODO.md himself. Do not write to TODO.md.
Confirm in one line when written. Do not summarize the file back.
