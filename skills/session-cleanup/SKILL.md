---
name: session-cleanup
description: Clean up finished Claude sessions and their worktrees (working folders under .claude/worktrees/) without breaking anything and without asking, through 3 measurements and then archiving the session, which is reversible. Use when disk or a backup is growing, when an inventory shows clean worktrees that are already merged, when the sidebar overflows with finished sessions, when the user asks for a "big cleanup" (simulators, test clones, build caches), or before telling the user "N worktrees remain".
---

# /session-cleanup: a finished worktree is put away through its session, without asking

I once submitted to the user a cleanup whose lack of risk I had already measured; it was
work, not a decision. It gets done, then reported in one line.

## Why the folder is not removed through git

Each worktree is the folder of a sidebar session (observed in 2026, to be rechecked). `git worktree
remove` leaves a session pointing at nothing. The clean move is to **archive the session**: it goes
to the archived ones, reopens in one click, and the application recycles the folder itself. ⛔ Never
delete the session, never abandon a worktree that is kept, never `git worktree remove` or `rm -rf`
on a folder held by a session: these moves happen only on the request of the user.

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
   session stays, and the branch is named to the user.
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

## Beyond worktrees: the other disk reservoirs

On a typical development machine, worktrees are often not the biggest reservoir. Measure each
one before touching it, in this order of gain:

1. **Parallel test clones.** A test run split across several runners copies a simulator per runner
   and never removes it. Check that no build is running (`pgrep -fl xcodebuild`), then delete the
   whole testing set with the simulator tool (`xcrun simctl --set testing delete all`); the IDE
   recreates what it needs. `du` overstates: the clones share their blocks.
2. **Simulators on an uninstalled runtime.** They cannot boot any more. `xcrun simctl delete
   unavailable` removes them and touches no live device; read `isAvailable` in `xcrun simctl list
   devices -j` first.
3. **Simulators of finished tasks**, recognizable by being named after a task. Date of last use: the
   newest timestamp under the device's application containers and preferences (the "last booted"
   field is often empty). Keep the one used for release testing, any device a session has booted,
   and the matrix of watches and foldables. A default device that keeps old data is emptied with
   `xcrun simctl erase <udid>`. A device folder without `device.plist` is a leftover.
4. **Named build folders** (`-derivedDataPath` per session, never removed): to the trash after 5 days
   without a write. Keep any folder another skill cites by name.
5. **Derived data of a vanished worktree**: the workspace path in its `info.plist` points at nothing.
   Never touch those of projects that still exist: they belong to the person's own IDE.
6. **Device support files**: keep only the OS versions of the real devices in use.

Do not touch the archives of uploaded builds, nor worktrees that serve as tools for another skill.
Do not delete local Time Machine snapshots: they are the person's restore points, and the disk
space they hold returns on its own under pressure or at expiry. So `df` does not move at once; say so.

**The trash.** Moving to the trash frees nothing, and the harness refuses a permanent empty, even
with agreement. Check that it holds nothing else (`ls -A ~/.Trash`), then give the person the one
command that empties it (`osascript -e 'tell application "Finder" to empty trash'`).

**Worktrees kept after archiving.** When the person has allowed discarding them if there is no risk:
for each, `git cherry` against the main branch (a `+` already on a remote branch,
`git branch -r --contains`, is not lost) and a search for its untracked files elsewhere. Whatever
exists nowhere else is copied to an archive folder before the discard.
