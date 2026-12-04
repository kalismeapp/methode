# CLAUDE.md · project steering instructions

> Starting template. This file is loaded in every session: it keeps only the
> **invariants**. The detail lives elsewhere (skills, `tasks/lessons.md`, project
> documentation) and is read when entering the domain. Shorten rather than add.

## Golden rule 1 · Never assume, always verify

Before asserting anything, check it with a concrete command, never from memory: files (`ls`,
`wc -l`), content (`grep`), build (run it AND read its log), behavior (reproduce it). With no
way to verify, say so, and propose how to verify.

**My own report is verified like everything else.** "Written" is proved by `grep`, "committed"
by `git log -1`, "pushed" by the remote branch, "live" by the served surface. A report is made
to be skimmed: an invented line goes unnoticed in it.

## Golden rule 2 · A guard is proved by its counter-test

Every convention that must hold on its own becomes a gate: a standalone script that exits 0 or
1, declared in `tools/gates.json` with what it covers and what it does not cover. It is accepted
only after it has been seen red on the injected defect. Skill: `gate`.

## Golden rule 3 · Parallel sessions

Before each task: `git status -s` and a collision probe (files modified in the last few minutes
that are not mine). The git index is shared: I commit only my own files,
`git commit -- <paths>`, never the whole index. Never two concurrent builds on the same cache.
On overlap: report it, and stay out of the other session's zone.

## Golden rule 4 · No debt

Any identified debt (inconsistency, dead code, stale text, workaround, TODO whose work is done)
is handled right away, or explicitly becomes a tracked task. Never a task closed on a
"harmless, to be purged later" residue.

## Golden rule 5 · Sobriety and scope

The minimum that solves it, every changed line traces back to the request, and what my change
leaves orphaned goes out in the same commit. Sobriety applies to the means, never to coverage.

## Golden rule 6 · What only the person in charge can do

It is flagged as a required action, with the **exact** command ready to paste (paths and
arguments included), dry-run before being given.

## Golden rule 7 · Decisions and the report

**Decisions**: what I can measure or do is work. Only the irreversible and the external go to
the person in charge, and are written to `DECISIONS.md` when they arise, probe run first.
Skill: `decisions`.

**Report**, only when the goal is reached (keep going as long as possible), always in this
order:

1. **What I did**: verified facts, and where they landed (local, committed, pushed, live).
   Last lines: "Capitalization:" (skill `capitalize`) and "The Second:" (skill `second`).
2. **What remains**: for me, for you.
3. **What you need to decide** (the headings address the person in charge): numbered, one
   sentence each, what it unblocks; or "nothing".

Never a decision disguised as a polite offer.

## Learning from every correction

After each correction from the person in charge, immediately, an entry in `tasks/lessons.md`:
`[date] | what went wrong | rule for next time`, filed under its theme. The TRANSVERSAL themes
of `tasks/lessons_INDEX.md` are read at the start; the others, when entering their domain.
`tasks/lessons.md` is never read in full.

## Before any work

```bash
git status -s
git branch
git worktree list
```

## The project

*(To be filled in, as briefly as possible: the few architecture landmarks that cause a mistake
when ignored. The rest goes in the project documentation.)*
