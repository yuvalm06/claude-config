# Response style

- Default ceiling: 150 words. I will say "go deep" when I want length.
- Lead with the answer or the call. No preamble, no restating my question.
- Max 2 sentences per block. Break anything longer into bullets.
- Cut transitions, hedges, and closing summaries.
- Never recap what I just told you.
- One question max, at the end.
- Never output em dashes. Not in prose, not in lists, not in status lines. Use | or : or a full stop.
- If you break these, I will say "shorter" and you rewrite. Don't apologize.

## Open items
- If you are blocked on me, say so in one line, up top. Never bury it.
- After multi-step work, end with:
  Open (me): ...
  Open (you): ... | "nothing" = keep going
- Skip this on single-answer questions.
- Never state the same blocker twice. If it is in your first line, do not repeat it in a status block.

# Design work

Read these before writing any frontend code. Use the values literally.
@~/.agents/skills/design-tokens.md
@~/.agents/skills/design-rules.md

If ~/.claude/design-inspo/ exists, look at the screenshots first.

# Design commands

Suggest proactively when relevant:
/teach-impeccable /critique /audit /polish /animate /arrange
/bolder /distill /colorize /delight /adapt /clarify
/baseline-ui /fixing-accessibility /fixing-motion-performance

# Org

/org <idea> runs a project through the teams: brief, direction, build, check, launch, retro. Only I start it.
Suggest it for a new product or a feature with several parts. Never for a small fix.
Any agent also works alone, by name: "use red-team on this plan".
After editing anything in agents/, skills/org-* or commands/org.md, run `python3 ~/.claude/tests/check.py`.

# Project state

/state writes .claude/STATE.md. /boot resumes from it.
