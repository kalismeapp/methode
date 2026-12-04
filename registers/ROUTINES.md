# Scheduled routines

A routine cannot retire itself. Each entry therefore carries its **end condition**: the fact
that makes it useless. A weekly cleanup deletes one-off appointments that have already fired
and flags (without deleting) recurring ones whose condition is met.

| routine | when | decides? | produces | end condition |
|---|---|---|---|---|
| `weekly-decisions` | once a week | yes | re-measures every probe in the register, applies reversible defaults that are due, notifies | as long as the register exists |
| `daily-preflight` | every morning | no | reruns the gates on a clean clone of the main branch, notifies if red | as long as the project is maintained |
| `routine-cleanup` | weekly | no | deletes appointments fired more than 7 days ago, flags due recurring ones | permanent |

**decides?**: only routines that can produce an arbitration write to `DECISIONS.md`. The others
flag.
