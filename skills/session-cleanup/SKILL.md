---
name: session-cleanup
description: Clean up finished Claude sessions and their worktrees (working folders under .claude/worktrees/) without breaking anything and without asking, through 3 measurements and then archiving the session, which is reversible. Use when disk or a backup is growing, when an inventory shows clean worktrees that are already merged, when the sidebar overflows with finished sessions, or before telling the person in charge "N worktrees remain".
---

# /session-cleanup: a finished worktree is put away through its session, without asking

I once submitted to the person in charge a cleanup whose lack of risk I had already measured; it was
work, not a decision. It gets done, then reported in one line.

## Why the folder is not removed through git

Each worktree is the folder of a sidebar session (observed in 2026, to be rechecked). `git worktree
remove` leaves a session pointing at nothing. The clean move is to **archive the session**: it goes
to the archived ones, reopens in one click, and the application recycles the folder itself. ⛔ Never
delete the session, never abandon a worktree that is kept, never `git worktree remove` or `rm -rf`
on a folder held by a session: these moves happen only on the request of the person in charge.

## The 3 measurements, all green, otherwise the session stays

List the non-archived sessions, `git worktree list`, the disk usage. Then, per worktree:

1. **Merged and clean.** `git fetch -q origin`, then `git merge-base --is-ancestor <worktree HEAD>
   origin/<integration branch>` (exit code 0), and `git -C <worktree> status --porcelain --ignored`
   empty. A file IGNORED by git counts: build, screenshots, archive, render; it exists only there.
   "Empty" is read after discarding what is NOT unique: the local configuration files present in
   every worktree and identical to those of the main repository (`cmp -s`), the caches and build
   folders that regenerate. Any other ignored path is compared file by file with the main
   repository: a single file missing or different there, and the session stays.
   If `--is-ancestor` fails, that is not yet "not merged": some branches show commits absent from
   origin but already taken over under another hash. `git cherry origin/<integration branch>
   <branch>`: no `+` line, the content is already there. A `+` line is real unmerged work: the
   session stays, and the branch is named to the person in charge.
2. **No process inside.** `lsof -a -d cwd -Fpn 2>/dev/null | grep -F <worktree>` empty, and no
   render, build or server launched from this folder.
3. **No pending turn.** The session is not running, is not waiting for an answer from the person in
   charge, and its last message does not ask them a question. A session waiting for their word is
   not finished, even clean and merged.

Never archive my own session, nor a parent or child session still at work.

## Reporting

One line: how many archived, how many kept and why (by family: pending question, ignored files, open
process, uncommitted or unmerged work). Name the sessions waiting for an answer from the person in
charge: that is the only point that concerns them.

The disk does not change right away (observed in 2026, to be rechecked): the folders go into the
application's reserve, which reuses or frees them on its own. Say so, rather than announcing space
returned.

## What is not mine

The "archive inactive sessions" setting is an application setting, so it belongs to the person in
charge: it changes only with their agreement. The application does not archive (observed in 2026, to
be rechecked) a running session, nor a worktree with uncommitted work: this cleanup remains useful
for what it leaves. Read the setting's value before mentioning it, and do not question it again
without new measurement.
