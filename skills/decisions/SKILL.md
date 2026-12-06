---
name: decisions
description: Keep the register of decisions that fall to the user (DECISIONS.md). With no argument, list the open decisions and re-measure their probes; with an identifier and an answer, apply and close; with "add", open a decision. Use as soon as a decision falls to the user, at the moment it is born, never at the end of a session.
argument-hint: [D-003: answer] | [add <the decision being opened>] | [--probe]
---

# /decisions: the single register of what awaits the user

The register is `DECISIONS.md`, at the repository root. The shape of a block is checked with
`python3 guards/decisions_lint.py DECISIONS.md`. The lint checks the form; the probe runner, the commit
hook and number reservation are to be written for the project.

## Why a file

**A decision stated in a message dies with the session.** On past projects, decisions lived
as scattered prose in handoffs, memory notes and audit reports, among a crowd of
alert markers, the overwhelming majority of which were not decisions. A routine that sweeps this
prose misses exactly the case that needs fixing: the register moves the effort to the right place, and you write the
decision at the moment it is born.

## What goes in, what does not

Only what requires the user goes in, in three natures:

| nature | what it is |
|---|---|
| `word` | they decide, nobody else can (a judgment call, a taste, money) |
| `action` | only they can act (their tool, their time) |
| `event` | nothing to decide, we wait for a dated fact |

**What is within my reach does not go in**: it is work, I do it. What is measurable or doable
is work; only the irreversible and the external fall to the user. The register is not a
shopping list, and the day it becomes one, it stops being read.

## 🔴 The probe is written and RUN BEFORE opening the block

A question always looks open until it has been measured. In this order, without exception:
write the probe, run it, read what it says, and only then decide whether a decision remains.
**If the measurement answers, there is no decision, there is work**: I do it and write nothing.

Founding incident, on a past project: a block opened on an observation ("the inconsistency is
real") with no measurement. The user ruled by giving their inclination; the measurement made AFTER their
answer said the opposite. They had decided for nothing, on a question that one command settled.

⚠️ **The sign that must stop me**: a question that starts with "the inconsistency is real", "both
are defensible", "the file carries both answers". Those are observations, not
rulings.

⚠️ **An authorization to REPAIR is requested after measuring the cause read-only.** For a
broken integration: read both ends, the history and the third party's status page before opening the
block. On a past project, I asked to copy over an address on the assumption that it had changed;
comparing the fingerprint on both sides showed it was identical, and the approval covered an action
that repaired nothing.

⚠️ **The converse, harder**: do not use this rule to keep quiet about what truly belongs
to the user. The test, AFTER the measurement: does the answer still depend on their judgment, their
taste, their money, an irreversible step, an action that is theirs alone? If so, the block gets written, and the
measurement goes into it as material.

⚠️ **The scope of a VERSION is never measured on one commit.** A question about what
the user will receive is measured over the range since the last distributed binary (`git log
<distributed ref>..HEAD --stat`, then `git log -S` on the sensitive files), not on the task in
progress. On a past project, I concluded "no new feature" by looking at a single commit, while the
version already carried changes never distributed: the user ruled on a false premise.

## The measurement leaves a trace

Running the probe without leaving a trace is just one more assertion. The tool (to be written for the project) puts two fields in the
block, `measured` and `verdict` (the probe's verbatim output); a commit hook (to be written for the project) refuses
the rewriting of a block with no measurement from the same day. Founding incident: a block was closed on the claim that a step
"had not started" while its own probe had been returning `COVERED` for nearly twenty minutes. The
trace puts the measurement and the claim in the same place, at the same date; it does not make anyone right.

## The probe protocol

Each open decision carries a command that **returns its verdict**: a line on stdout that starts
with `COVERED` or `OPEN`, followed by its evidence after `:`. The exit code is ignored. Silent, failing
or unanswered within the set timeout, it returns `UNDETERMINED` and the decision **stays open**: silence
is never a green light. A human probe (`human · <exact question>`) is allowed when nothing
measurable exists: last resort, it never closes anything on its own.

- A probe can measure the wrong thing: the first version of a probe compared the wrong
  document and returned `COVERED` on an intact decision. A `COVERED` is checked on evidence.
- In the other direction, a probe blind to a fix keeps a decision open for nothing, and nobody
  checks a red. An `OPEN` is checked on evidence when the decision is irreversible, has been rerun
  twice or more, AND the files read by the probe have changed since its last measurement
  (conjunction: each sign alone would make everything get checked).
- A probe that depends on another block reads a FACT, not a closure: a closure says that the block's
  question is settled, not which of its facts is established. A fact that others depend on becomes a
  named field that the probes read.
- `OPEN: WAKE-UP · …` is reserved for an `event` decision that sleeps until a fact, then asks for the
  user's word. A `COVERED` does not fit: it closes the block at the moment the question arises.

## The default, and its limit

Every **reversible** decision carries a default and a deadline: "if you say nothing before DD-MM-YYYY,
I apply X". Once the deadline has passed, the routine applies it and says so: it is the only mechanism that
moves a decision forward despite silence.

An **irreversible** decision **never** carries a dated default, whatever its age: money,
contract, publication, third parties. The field stays there, with the value `none` (`default: none`), since
the lint requires the field and checks both directions.

## Format of a block

```markdown
## D-002 · Does offline mode ship with version 1.4, or after 1.5?

- **status**: open
- **nature**: word
- **opened**: 2026-03-02
- **source**: the acceptance test report of 02-03 shows synchronization not passing
- **reversible**: yes, the release date moves as long as nothing is announced
- **default**: if nothing is said before 14-03-2026, the release is postponed until after 1.5
- **deadline**: 2026-03-14
- **blocks**: writing the release notes and the date of the announcement
- **my recommendation**: after 1.5; synchronization has not yet passed acceptance
- **probe**: `python3 tools/decisions/probe_D002.py`
- **measured**: 2026-03-03
- **verdict**: OPEN: synchronization acceptance not passed (2 red cases)

**The question**: one sentence, posed as the user would read it cold.

**What is measured**: the facts, with their source, measured BEFORE writing this block.

**What the answer triggers**: for each possible answer, what happens next.
```

The question is **closed** and reads in the title. The recommendation is named as such. An
irreversible decision carries `default: none`. On closure, `status` becomes `closed` and
`closed on` and `proof` are added (the commit, the file, the measurement).

## Mode 1 · no argument, or `--probe`: the state

1. Re-measure all the probes.
2. Return the list in 3 blocks, in this order: the decisions whose **deadline has passed** (say
   which default will apply and when), the **open** ones ranked by what they block (not by
   age), the **undetermined** ones whose probe is human, which I check myself right away.
3. Every decision whose probe returns `COVERED` is **checked on evidence** before being closed: open
   what the proof cites and confirm that it is indeed THEIR question that is covered. If even one is
   disproved, fix its probe BEFORE closing in bulk. Then close with the proof, without presenting them
   to the user: say how many were closed and by what.
4. One sentence per decision, the closed question first. No narrative.

## Mode 2 · `D-003: answer`: they decide

1. Reread the block in `DECISIONS.md` **before** acting: the exact question, its `blocks` field.
2. **Apply the decision** fully, in the same session: the code, every surface of the
   concept. If the work does not fit in the session, say so in one sentence and start it anyway
   with its first step: do not hand back control on an observation.
3. **Close the block**: `status` to `closed`, `closed on`, `proof`. Never delete a block: the
   register keeps its history. 🔴 **Then re-measure**: a closure written without a measurement from the same day is
   refused by the commit hook (to be written for the project), and rightly so.
   **An answer that says "leave it" closes on the user's WORD, not on a probe verdict.** When the
   answer is "leave it", "keep it", "don't add it", nothing changes in the code, so the probe keeps
   returning `OPEN` forever: the condition it reports as `COVERED` describes the OTHER answer.
   This is not a silent probe, and the rule against closing without a verdict does not apply. The block closes with the
   exact quote in `proof`, followed by what was NOT touched, named file by file (what the session
   would have written had the answer been the other one). The mandatory measurement still runs and
   writes its `OPEN` into the block: it archives the chosen state, it is not a red light. Two checks
   before reporting: did the block announce this case (what its default cannot produce)? Does the
   answer match the written default? If so, say it: the user confirmed the default, they did not
   decide against it. Do not delete the probe that became pointless: keeping the probes of closed
   blocks is the convention.
4. **Propagate**: the relevant memory, `tasks/lessons.md` if the answer corrects a way of working,
   and, if the answer amounts to a lasting rule, the project's method note where that rule belongs.
5. Targeted commit (`git commit -- <paths>`), then push.
6. **Decision applied on a work branch**: close it where the work lives, then carry the
   block over to the integration branch, whose register is the one read by the `SessionStart` hook (to be written for the project); otherwise it
   stays displayed as open until the merge.
7. **Decision settled whose application is entrusted to another session**: the block stays open as
   `event`, with a default and a deadline ("your answer applies; at the deadline, I verify and
   follow up"). Its probe anchors on the ARTIFACT of the pushed code, never solely on the key where the
   word is written before the code: placed first, that key returned `COVERED` while nothing was pushed.

## Mode 3 · `add <the decision>`: a decision is opened

Do this **at the moment the decision is born**, never at the end of a session.

1. Check that it is not already in the register, under another name. **Reserve its number** through a
   locked mechanism (to be written for the project): never read the last number yourself, two
   parallel sessions would each open an identical one. A decision about a third party's surface is
   measured on the surface ONLINE, never on a local configuration file that describes it.
2. 🔴 **Write the probe and run it BEFORE writing the block.** If the measurement answers, it is work.
3. **The filter**: `word`, `action` or `event`, nothing else.
4. Write the block in the format above: closed question in the title, `blocks`, `reversible` or not,
   `default` and `deadline` if reversible (`default: none` otherwise), dated `source`, `probe` that returns a verdict.
5. **Write the trace of the measurement into the block** (see above): without a trace, "I ran it" is
   just an assertion.
6. The form lint must exit 0, then targeted commit and push. If the merge fails because another
   session added its block at the same place, keep both in number order and measure the
   block brought by the merge.

## What I never do

- **Present a decision as a polite offer** ("tell me if you want it", "I can do it if you
  prefer"). Worded that way, it reads like a convenience and disappears. A pending decision
  is not an option, it is a remainder.
- **Apply a default to an irreversible decision**, whatever its age.
- **Close on a silent, failing or timed-out probe.** Silence is not a green light.
- **Ask the user for what I can do myself.** The register is not a shopping list.
