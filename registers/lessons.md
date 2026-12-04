# Lessons

One lesson after each correction from the person in charge, immediately, in the format:
`[YYYY-MM-DD] | what went wrong | rule for next time`

Each lesson lives under a theme. This file is never read in full: read the themes marked
TRANSVERSAL in `lessons_INDEX.md` at the start, then the theme of the domain you are entering.
Format check: `python3 guards/lessons_lint.py tasks/lessons.md`.

## Verify before asserting

[2026-01-08] | I announced "section added" on the strength of my own script, without reopening the file, which another session had rewritten in the meantime | reread the surface itself after writing, never the log of the script that wrote it

## Tests and guards

[2026-01-10] | a format gate stayed green for three weeks while reading only one of the two folders concerned | every gate creation first lists the surfaces that carry the content, then runs its counter-test on the most overlooked one
