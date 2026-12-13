---
name: push-queue
description: Push a shared branch from several parallel Claude Code sessions without refused pushes or serial waits. Use when more than one session pushes the same branch, when a push is refused after a long pre-push check ("cannot lock ref", "non-fast-forward"), or when sessions wait for each other's checks.
---

# Push queue

## When to use it

Several sessions (worktrees or the main checkout) push one branch, and a pre-push check takes
minutes. Without a queue, each push races the others and can be refused after its whole check. With
a plain lock, the refusals stop, but N sessions wait for N checks in a row. The queue runs the checks
in parallel and keeps only the push itself in order.

## How to push

```bash
PUSH_QUEUE_BRANCH=main PUSH_QUEUE_PREFLIGHT="bash scripts/preflight.sh" python3 guards/push_queue.py push
```

What happens, in order:
1. Fetch and merge the remote branch if it moved, then run the preflight on the exact commit that will
   leave, in a detached worktree. This runs outside the lock, in parallel with other sessions.
   Red: stop. Nothing is pushed.
2. Take your turn (first come, first served; a killed holder releases its turn).
3. Fetch again. Remote unchanged: push. Remote moved without touching your files: merge and push.
   Remote moved on your files, or a local commit was added after the preflight: merge, full
   preflight under the lock, push. Without `PUSH_QUEUE_PREFLIGHT`, nothing is marked verified and
   your own pre-push hook checks as usual.

Install a pre-push hook like this one (adapted to your check) so the push the queue makes does not run
the same check a second time. The skip holds for the verified sha only.

```bash
#!/bin/bash
# Example pre-push hook for guards/push_queue.py.
# The queue already ran the preflight on the exact commit it pushes, and says so with
# PUSH_QUEUE_VERIFIED=<sha>. Skip the check for that sha only; any other push is checked.
while read -r _local_ref local_sha _remote_ref _remote_sha; do
    if [ -n "${PUSH_QUEUE_VERIFIED:-}" ] && [ "$local_sha" = "$PUSH_QUEUE_VERIFIED" ]; then
        continue
    fi
    case "$local_sha" in 0000000000000000000000000000000000000000) continue ;; esac
    bash scripts/preflight.sh </dev/null || exit 1   # your own check
done
exit 0
```

## Reading a wait

`[queue] position 3 in the queue` means two sessions are ahead. `python3 guards/push_queue.py status`
names the holder. Every wait and push is in `<git-common-dir>/push-queue/log.jsonl`: measure the median
wait there before tuning anything.

## Rules that come with it

- Commit only your own paths (`git commit -- <paths>`): the index is shared by every session of a checkout.
- **Two sessions in the SAME file: `git commit -- <path>` takes their work too.** A path commits the
  WHOLE file of the working tree, including another session's uncommitted lines; a commit without
  paths takes the shared index, which may already hold their staged changes. Remedy: a PRIVATE index,
  which touches neither theirs nor the working tree.
  ```bash
  export GIT_INDEX_FILE=<scratch>/my_index      # never .git/index
  git read-tree HEAD
  git add -- <my whole files>
  git diff -U3 -- <shared file> > <scratch>/d.patch  # then keep ONLY my hunks (filter with a script)
  git apply --cached <scratch>/d.patch
  git diff --cached --stat                      # exactly my scope, nothing more
  git commit -F - <<'MSG'
  ...
  MSG
  unset GIT_INDEX_FILE
  ```
  Two steps afterwards, or a trap is left behind: (1) the shared index still holds the old HEAD for
  my paths, so another session's plain `git commit` would REVERT mine: put them back on HEAD with
  `git reset -q -- <my paths>` (it leaves the others' entries alone); (2) prove their hunk survived,
  by counting their marker in `git diff -U0 -- <shared file>`. Filter hunks with a script rather than
  by hand: a hunk kept by mistake does not show in a `--stat`.
- **An append-only register is the commonest merge conflict.** Every session adds its blocks at the
  end of the same file, so two simultaneous additions collide as text. When it is the ONLY file in
  conflict, do not resolve it by hand line by line: start from the remote version and replay only
  the blocks you added or changed (a block touched on both sides is merged line by line), then
  conclude the merge. Stop and decide by hand if the same line of a block changed on both sides
  (concurrent closing, a number taken twice), and never renumber a block that is already on the remote.
- Never force-push a shared branch. The queue refuses nothing for you: it only orders.
- The preflight runs in a detached worktree: no ignored files, installed dependencies or submodules.
  Your preflight command prepares what it needs. Requires git 2.31 or later.
- The "no shared file" shortcut cannot see an invariant that links two files, one changed on each side.
  Keep a scheduled full check of the branch (nightly), or set `PUSH_QUEUE_STRICT=1`.
