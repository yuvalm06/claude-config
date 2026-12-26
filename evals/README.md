# Does /org earn its cost?

Five small jobs with a trap in each. Plain Claude and /org get the same request. Hidden checks grade both.

| Job | The trap |
|---|---|
| export-note | A helper that never checks who owns the note |
| discount-code | The price comes from the browser |
| streak-days | Days that are 23 or 25 hours long |
| bank-import | Things the sample files do not show |
| chain-pull | A function called radius that returns the diameter |

```
python3 evals/run.py --case chain-pull    # start here: one job, both ways
python3 evals/run.py                      # all five
```

It runs the real Claude Code on your plan, so it asks first. Each call stops at $10 unless you change `--max-usd`.

## Reading the result

- One run each proves little. Use `--runs 3` before you decide anything.
- /org has to miss less, not just cost more. If plain Claude gets the same score, use plain Claude for jobs that size.
- After you change an agent, run it again. If the score did not move, the change did not help.

## What it does not measure

Design, copy, and whether the idea was any good. No script can grade those. Judge them yourself at the gates.

The runner says yes at every approval, so these scores are /org without your judgment.

## Adding a job

Best source: a real bug /org let through. Make a folder in `cases/` with `job.md`, `start/`, `hidden.test.mjs`, `planted.md`, a `solution/` that passes everything, and a `naive/` that looks right and does not. Then run `python3 tests/check.py`, which proves the grader can tell them apart.
