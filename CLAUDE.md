# Global Claude Instructions

## Design Work

When doing any frontend, UI, or design-related work, you MUST read and apply these two files before writing any code:

1. Read `/Users/yuvalmunz/.agents/skills/design-tokens.md` — exact colors, fonts, spacing, radii, shadows. Use these values literally.
2. Read `/Users/yuvalmunz/.agents/skills/design-rules.md` — layout, component, motion, and anti-pattern rules.

If a `~/.claude/design-inspo/` folder exists, look at the screenshots inside before designing. Match their feel.

These are non-negotiable. Never produce frontend code without reading both files first. Do not invent alternative values — use the tokens exactly as specified.

## Available Design Commands

The following slash commands are available for focused design work. Suggest them when relevant:

- `/teach-impeccable` — Run once on a new project to establish design context
- `/critique` — Full UX review with scoring before major releases
- `/audit` — Technical quality check (a11y, performance, anti-patterns)
- `/polish` — Final pass before shipping
- `/animate` — Add purposeful motion and micro-interactions
- `/arrange` — Fix layout and spacing issues
- `/bolder` — Increase visual impact when design feels too safe
- `/distill` — Simplify when UI feels cluttered
- `/colorize` — Add strategic color when design feels gray
- `/delight` — Add personality and joy
- `/adapt` — Make designs work across screen sizes
- `/clarify` — Improve UX copy and labels
- `/critique` — UX review with scoring

Proactively suggest these when you notice relevant issues during work.
