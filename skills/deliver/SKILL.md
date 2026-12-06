---
name: deliver
description: The common ending of every delivery (application, site, content, internal tool, routine), after the surface work: zero lag on the remote branch, gates rerun, deployment through the surface's own tool, SERVED proof (fingerprint or real call, never "committed" for "live"), probe rerun, register reread and closed with the exact quote of the user, push. Use as soon as a piece of work is ready to ship, before saying "it's live", "it's delivered" or "the decision is closed", and in place of any improvised ending.
---

# /deliver: the common ending, after the surface skill

Origin: the delivery procedures of each surface each carried their own ending, and the endings are
where sessions tripped (push refused, decision called open when closed, probe that read the previous
state, "live" written on a mere commit). This skill does NOT COPY the surface procedures: it calls
them, then holds the 7 checks they have in common. A step that does not apply is stated in one line
("no deployment: internal tool"), it is not skipped silently.

## The 7 steps, in order

1. **Zero lag.** `git fetch -q origin && git rev-list --count HEAD..origin/<branch>` must return 0;
   otherwise merge (never rebase a pushed history). `git status -s` free of MY files (other
   sessions' files are not committed).
2. **Gates.** Those of the surface (its procedure names them), then the full preflight
   (`bash tools/preflight.sh`, to write for the project) when the push will run it anyway: a red
   seen here is fixed before reaching the other sessions. A red is read on evidence; a red that is
   someone else's is reported, not bypassed (`--no-verify` forbidden).
   **A test run is judged on its COUNTED failures, never on a verdict line read in passing.** A log
   can carry several verdicts (build phase, execution phase), and `grep | tail` lands on the wrong
   one: count every failure marker, each count must be 0. An isolated red is **rerun alone** before
   being blamed on my diff: green alone and red in parallel means a global state shared between
   suites, not my regression.
3. **Deployment**, through the surface's tool and only it. If the surface requires an explicit move
   from the user, stop here and ask them, with what goes out.
4. **Served proof**: what the public sees, not what I wrote. Page: fingerprint of the served file
   against that of the local file (`curl -s <url> | md5` against `md5 -q <file>`); API: a real call
   and its response; third-party service: reread through its API after writing; document: the
   downloaded file. "Committed and pushed" is not "live".
   **Follow redirects (`curl -sL`) and fetch the canonical host**: a bare domain that answers with a
   redirect gives an empty body, so a `grep -c` returning 0 measures NOTHING. A zero is
   counter-tested before any conclusion: the same count without the filter, or the size of the body
   (a few hundred bytes is a redirect, not a page). A false zero does more than lie: it can trigger a
   differential deployment that ships other sessions' unfinished commits.
   **End to end, if the delivery is large** (money, two links of a chain, opening a service): walk
   the chain like a user on a test environment, and fix each defect with its test. Otherwise: one
   line "no chain touched".
5. **Probe rerun.** Any published surface that a probe watches (block of `DECISIONS.md`, gate,
   routine): update the probe in the same step, then rerun it. If it reads the previous state, it
   is the probe that gets fixed before any verdict.
6. **Register reread, then closed.** Reread the block of each decision touched in `DECISIONS.md` and
   the log of the remote branch: never call a settled decision pending. A decision that the delivery
   fulfils is closed with the exact sentence of the user and the time; the line of the
   log of their lasting decisions (a file where they are written with their exact sentence) follows
   if it is one.
7. **Push**, after the targeted green commit (`git commit -- <paths>`, never `-A`), through the
   shared push queue if the project has one, otherwise directly. Then `git log --oneline -1
   origin/<branch>` must contain my commit. Never a force-push, never a second push while a first
   one is waiting.

## Then the report

For each deliverable, say where it landed: local, committed, pushed, **live** only after step 4.
The "Capitalization:" line says whether a surface revealed a step that was missing here (see
`capitalize`).

## Surface procedures come BEFORE this one

Each surface (application version, site, published content) keeps its own procedure; `/deliver`
never replaces it, it closes the delivery.
