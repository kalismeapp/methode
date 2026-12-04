---
name: retro-implement
description: Implement the proposals of a periodic retrospective that the person in charge has just approved, starting by checking the PREMISE of each one against the real code before writing a line, then wiring every guard into the preflight and the gate register. Use whenever the person in charge says "implement the retro proposals", approves a proposal from a retrospective report, or asks to apply the follow-ups of an internal audit.
---

# /retro-implement: a retro proposal is verified before it is implemented

A retrospective routine proposes changes; this skill handles the step after approval. Its edge comes
from a real case: an approved proposal **rested on a false premise** (it asked to add to the nightly
run a check that had been there for months, quoting an exact line number).

## 1 · First the premise of EACH proposal, never the implementation

A retro proposal is written by a routine that read logs, not the code. It therefore asserts the
state of the code, and it can be wrong while quoting a precise line. Before the first line is
written, for each one:

```bash
# what the proposal says exists / does not exist: measure it, broadly
grep -rn "<what it says is absent>" tools/ .claude/ | head -20
sed -n '<quoted line>,+40p' <the file it cites>   # and 100 lines further too
```

Possible verdicts, written plainly before coding: **to do**; **already done** (then nothing, and say
so in the commit with the measurement); **to do differently** (the premise is false but the need is
real).

A proposal that is "already done" is not implemented "just in case": a second identical check would
weigh down every night to measure what is already measured (keep the scope sober).

## 2 · The means the proposal names is not necessarily the right one

The retro proposes a means from what it read, not from the machine. Measure it. Example: it
proposed reading a free-pages counter before a batch of tests; under memory compression that counter
does not show pressure, and the logs cited as evidence were expressed as a percentage of another
indicator, already read by a project tool with an already calibrated threshold.
General rule: **reuse the threshold, probe or register that exists** rather than adding a second
one that will drift.

## 3 · A new guard exists only once wired (3 steps, not 1)

Writing the script is not enough. In the same commit or the next:

```bash
# 1 · list the check identifiers already taken in the preflight script
# 2 · the register entry, with covers / does_not_cover / counter_test / args
python3 -c "import json;d=json.load(open('tools/gates.json'));print(len(d['gates']))"
# 3 · the block in the preflight, then
bash -n tools/preflight.sh
```

Pitfall paid for: the preflight identifiers were already taken at several ranks; the first free one
is found by inventory, not by guessing.

And any count declared by a test harness gets its version raised in the same step: without that, a
removed test goes unnoticed.

## 4 · One commit per proposal, named by its number

`git commit -F <message> -- <paths>`, never `-A` or `git add` (the index is shared). The title
carries "(no. X of the retro of DD-MM)", and the body says what was MEASURED, not what was decided.
A NEW file cannot be taken by `git commit -- <path>`: declare it first without its content,
`git add -N <the one new file>`, then commit.

Pre-existing debt found along the way goes in a **separate, named** commit.

## 5 · Measure the detector on history BEFORE wiring it

Any proposal that adds a warning or a block on MY own outputs (`Stop` hook, radar, guard) is
rerun on the real corpus of sessions before being installed, and the rate goes in the commit:

```bash
# rerun over session logs, N days (tool to write for the project)
python3 tools/<tool>/<rerun>.py --days 35
```

Target: under 2% of turn endings for a warning. Above that, it cries wolf and ends up disabled. A
block can be calibrated higher, since it cannot be bypassed.

## Known pitfalls

- A typing or check script that exits with a missing-environment code (type 77) is not a green:
  provide its dependencies, then rerun it.
- A nonexistent option is sometimes silently ignored and the whole harness runs: read the tool's
  help before relying on it, and run in the background whatever takes long.
- In a hook that judges a shell command, only the **command position** counts: a `cd` to a
  directory computed by command substitution, or a variable set in front of the command, are
  ordinary forms. A naive split on `(` breaks the substitution and gives a false positive.
- A gate whose exemption is a dated trace (a document that quotes a past state) is named WITH its
  reason in the exemptions file, and the real remainder (the surface online that is still stale) is
  explicitly sent back to the procedure that owns it.
