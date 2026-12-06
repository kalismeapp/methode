---
name: gate
description: Write an automatic guard that really holds, from its scope to its counter-test. Use as soon as a convention is settled and a check must enforce it on its own, or when an existing gate returns a suspicious verdict.
---

# /gate: build a guard that actually guards

A gate that exits 0 proves nothing until someone has checked that it knows how to exit 1.
On past projects, the dominant failure mode was not the undetected defect: it was the
**gate whose scope is narrower than its promise**, which returns a reassuring green.
This skill encodes the countermeasure in the order in which it works.

## Non-negotiable rule

**Every gate is a standalone script in `tools/` (or `guards/`), never a heredoc inside the preflight
script.** The preflight is the script that chains all the gates before a push. A check written
as a heredoc in the middle of the preflight is untestable by construction: `guards/gate_selftest.py`
can only run the `command` declared in the register, so an inline gate escapes the counter-test
forever, and nothing counts it as missing.

## The 5 steps, in this order

### 1. List the surfaces BEFORE writing a line

The question is not "where did the defect show up" but "who carries this content". Writing the
gate on the surface where the defect was seen is exactly what let it through the previous times.
List the surfaces that diverge silently: a data file and a copy hardcoded in the
code, the site pages, a shared configuration file, metadata published outside the repository,
a neighboring repository. Make the gate read the most FORGOTTEN surface, not the most obvious one.

### 2. Write the script

- It **reports**, it does not fix. Exit 0 if clean, 1 otherwise, with a message that names the
  file and the faulty value.
- If the script can also repair, **checking is the default behavior** and writing requires
  `--apply`. A repair script run without arguments that repairs exits 0 on an injected defect:
  it declares itself green after modifying the tree.
- It resolves its root with `Path(__file__).resolve().parent.parent`, which makes it testable
  in a temporary tree without another line.
- Do not write a gate that cries wolf. Before adding a detector, MEASURE its noise on the real
  tree: a check that is permanently red for zero defects ends up ignored.

### 3. Declare it in the register `tools/gates.json`

The real schema, the one `guards/gate_selftest.py` reads (template: `guards/gates.example.json`):
`name`, `command` (a list: program then arguments, run from the repository root),
`covers`, `does_not_cover`, and `counter_test`, which carries `file` (the file to which the
defect is appended) and `injection` (the text appended at the end of that file). The tool reads
`name`, `command`, `does_not_cover` and `counter_test`; `covers` is a note for the reader.

You may add documentary fields that the tool ignores: `rule` (the convention being
guarded), `preflight` (boolean: is the gate chained by the preflight script, which runs every
gate before a push?), `args`, `requires` (a LIST of repository paths), `depends_on` (a
dependency outside the repository: tool, remote access, another repository, as free text), `offline`,
`carries_its_counter_test`. A richer schema (several named injections, with an anchor to place
them) remains a possible evolution: as long as the tool does not read it, it guarantees nothing.

**`does_not_cover` is the most important field of the register.** It is the line that prevents
concluding "0 defects" when the gate only reads the repository and the defect lives in a page
published elsewhere. Write it first, before `covers`: what a gate ignores is easier to think
about cold than after a false green.

The tool copies the whole repository (except `.git`, `node_modules`, `__pycache__`, `.venv`) into
a temporary folder: the injection file must be there.

**Then ask, for the paths the gate reads: which ones are GITIGNORED?** (`git check-ignore -v <path>`) An ignored path is present here and absent
everywhere else: on the CI runner and on a clean clone. The gate will exit 77 there (check not
run), and the harness will return an ENVIRONMENT red that nothing distinguishes from a
compliance red. Declare `requires` and the reason for the absence in the same move as
the gate.

**If the gate lives in ANOTHER repository**, its `name` in the register is an identifier, not
a path from here, and `offline` receives, as text, the exact place where its counter-test
is run, command included. Without this field, the gate stays counted as a hole, and that is intended.
On past projects, gates in a neighboring repository declared their counter-test
without anything reading or running it, and retrospectives read that silence as so many
holes.

### 4. Write the injection case, and run it

The `counter_test` field carries the known defect that must turn the gate red: `file` and
`injection`. `guards/gate_selftest.py [tools/gates.json]` copies the repository into a temporary
folder, runs the `command` (the control run, which must exit 0), appends the injection at the end of
the file, then runs it again (it must exit non-zero). Verdicts: `healthy`, `blind` (green despite the
defect), `already red` (the control run fails before the injection: the counter-test then proves
nothing), `no counter-test` (incomplete field or missing file). A command that cannot be found or
that exceeds its timeout counts as a failure, never as a green: "I could not look" is not a
green. The tool exits 1 on any verdict other than `healthy`, `already red` included: a failing
control run gets fixed before anything else.

Also run it **where the environment is poorest**: a throwaway `git worktree add
--detach` does not carry the gitignored paths, so it reproduces the conditions of a clean clone.
If the self-test is green there as it is locally, the gate is portable; otherwise a
declaration is missing.

The worktree is not enough when the gate reads the LOCAL STATE of git (hooks, config): a
worktree shares the common repository. Then run a `git clone -q --depth 1 file://$PWD <tmp>`,
which is what CI and a nightly job see. And **a skip condition (77) goes into the
self-test as a case**: written without being run, it may be unreachable. On a past
project, a gate skipped only if a hooks folder was absent, yet the clone always creates it,
and the nightly check went red on its first night.

The method runs twice: first the **control run** (tree without the defect, the gate must be
green), then the injection (it must turn red). Without the control run, a gate that fails for an
unrelated reason, a file missing from the copy for example, would pass for a
successful detection.

### 5. Wire it into the preflight

Add a block to the preflight script (the one that chains all the gates), with `pass` or
`fail`. It runs in CI on every push: a guard that nothing runs guards nothing.

## Special case: a gate that lives in another repository

When the register and the launcher are one and the same thing (a deployment script,
for example):
- the gate is declared by plugging into it, with a **dated note about the real defect** right above it;
- **its counter-test comes AFTER it, never in an `elif`**: in an `elif`, a red gate skips its
  own counter-test, and you no longer know whether it still holds;
- **code 77 = check not run**, to be distinguished from a defect red. Mandatory as soon as the
  gate reads a file from ANOTHER repository: a clean clone does not have the neighboring repository, and a gate
  that goes red for lack of environment ends up unplugged;
- to run it without publishing: copy the launcher into a temporary tree without any
  publication command. Verdict on 3 signals: zero exit code, no failure line,
  `git status -s` unchanged afterwards.

### A dated batch check that becomes permanent takes its duplicate with it

A dated batch (`tools/<task>_YYYYMMDD/apply.py`) often carries its own `--verify`. The
day that check becomes a permanent gate, the `--verify` is dead code: it leaves
**in the same commit**, along with the functions and constants that only it used, and any
comment that cited it points to the gate.

## Special case: a guard carried by a harness hook

When the defect is born in the text of a session (an announcement, a report) and not in a
file, the gate becomes a hook (`Stop`, `PreToolUse`). The pattern:
- **measure the noise on a real log before wiring it in**: the arming condition is
  calibrated on the majority form measured, never on the one you believe you write;
- `judge(message)` separate from the transport, to be testable without a payload; anti-loop guard
  (`stop_hook_active`); an unreadable payload stays silent, a hook never breaks a turn;
- a log next to the script, **gitignored**, redirectable by environment variable so that
  the counter-test does not write into the real one;
- `--self-test` which also runs the TRANSPORT (the script launched as a subprocess, like the
  harness), then 2 or 3 mutations in a copy to prove that it is not empty;
- register: `"preflight": false` (outside the preflight script), `"carries_its_counter_test": true`; in
  `.claude/settings.json`, the command guarded by an existence test of the script, tried
  first through a pipe (`echo '<payload>' | bash -c "<command>"`), then the JSON validated.

## Special case: proving a gate you cannot make pass here

A session that is not allowed to write a shared file (another session holds it, or a build tool
rewrites it) leaves a red gate behind and has no way to show that it will pass. "It will pass when
the other session runs the applier" is not a measurement, it is an intention. Two pieces, and
neither touches the repository:

1. **A standalone applier, ADDITIVE and IDEMPOTENT**, in a scratch directory: one script that
   carries its payload hard-coded, never overwrites a value already present (it reports it), and
   re-checks the file it READS BACK after writing. A `--check` mode that writes nothing says what is
   missing. Second run: 0 writes, exit 0.
2. **A simulation tree that reproduces the RED, then the green.** When the gate computes its root
   from its own location, a fake root in the scratch directory with the same relative paths is
   enough. The tree must first return the SAME errors as the repository, then green after the
   applier. The red first is what makes the green readable: without it, you prove the instrument
   is blind, not that the defect is handled.

The gate's script is COPIED into the tree, never linked: resolving `__file__` follows symbolic
links, a linked script finds the REAL root and reads the real file, and the green is the
repository's, not the tree's. Data files can be linked or copied freely. What the tree does not
prove, and must be said: that the real file will be in that state when the applier runs (another
session may write in between). It proves that the applier, run on today's state, is enough.

## Known pitfalls

- **A script name cited in the preflight is not necessarily a gate.** It may appear
  there as a REPAIR command in a failure message. What identifies a gate is the
  structure `if ... then pass else fail`, not the presence of a name.
- **A ratchet whose ceiling lags behind the real count is silent tolerance**: the gate
  stays green while defects slip in under the ceiling. Only the counter-test
  exposes it.
- **And its mirror: a ratchet exceeded by a NEW item is sorted before it is raised.** A ratchet that
  COUNTS does not aim at zero: going over it does not say "defect", it says "look". In order: list
  the counted occurrences, justify EACH new one on evidence, check that nothing else in the batch
  carries the banned form, then raise the ceiling to the exact count with a dated note saying WHY
  each newcomer is legitimate. Never the reverse: bending the content to fit under a ceiling, or
  raising the ceiling without the sorting (that is the silent tolerance of the previous point).
- **When a gate prints an instruction on every run, it is to be acted on, not read.**
  A warning displayed at every push and never followed is equivalent to an absent gate.
- **A hand-enumerated list of markers always undercounts.** Pair it with a structural
  detector before returning a "0 defects" verdict.
- **A refusal IN SESSION (hook) is measured on the transcripts, not on the repository.** Its "real
  tree" is what sessions actually ran: rerun the pattern on recent logs
  (`~/.claude/projects/<project>/**/*.jsonl`), count the refusals AND the sessions
  they would have stopped, then tighten until there is less than one false refusal per day. On a
  past project, the first draft of a guard would have produced a flood of refusals in a week;
  the form retained, almost none. Parse the command by segments and words (`;`, `&&`, `|`,
  quotes), never by regex on the whole text: an `ssh` word in a heredoc is not
  an `ssh`.
- **A gate that extracts delimited blocks counts the openings and compares them with the blocks
  read.** On a past project, a regex recognized only one terminator: the
  first block closed differently ran on to the next one, swallowing code, and the blocks
  after were never read. Green for weeks. Countermeasure: an "N opened,
  N read" check, and an injection case placed in the LAST block, run against the old version
  of the gate to prove that it missed it.
- **The injection file exists in the copy, and the injection touches a value that ONLY the
  targeted gate judges.** A file absent from the copy yields "no counter-test" (never a green).
  In an anchor schema (possible evolution, see above), the anchor must in addition be
  unique (`grep -c` = 1) in the file.
- **An anchor or an injection is NEVER placed on a value that changes over the life of the
  project**: the current version, a build number, today's date, the latest decision
  identifier. On a past project, at a major version bump, no anchor matched any more:
  the cases became "inconclusive" and the tool announced a mute gate even though the gate caught its
  defect. A harness red is therefore checked on evidence like a green (run the gate by hand).
  Countermeasure: carry the cases in the gate itself
  (`--self-test` + `carries_its_counter_test: true`), on FABRICATED texts, without depending on the
  state of the repository. Sign that an anchor is perishable: it contains a number or a date.
- **An injection case must inject ALL the conditions of the branch it targets**, never
  just one while counting on the state of the repository. A "flag true, description emptied" case
  only injected the empty description, because the flag was true in the file; the day
  the flag became false, the gate (which checks the description only if the
  flag is true) stopped seeing the defect. Countermeasure: read the gate's condition
  (`if a and b`) and set `a` AND `b` in the same injection, the anchor on the declaration
  alone, without its value. Sign: an `injected` text shorter than the gate's condition.
- **A gate can be the MODULE of other gates**: a dependency added to its import propagates
  to all its importers. Three gates that only took a constant from it saw their
  control run become "inconclusive", their temporary tree not containing the added module.
  Before adding an import: `grep -rl '<gate_name>' tools/`. If it has importers,
  load the dependency inside the function that uses it, then rerun the counter-test in
  full, never only the added case.
- **When wiring a shared list into a gate, measure the noise first, and fix the false positive
  in the list.** An expression that matched a legitimate derived word (a handful of false reds)
  is fixed in the common list, not by an exception in the gate.
- **Fixing where the gate cries is not fixing.** If a gate on one surface refuses what
  ANOTHER surface sends it, the data is born elsewhere: repair the source, otherwise you
  reinstall a mask that the next regeneration will tear off.
- **A gate that reads a NEIGHBORING REPOSITORY judges its HEAD, never its working copy.** The
  uncommitted draft of another session turned the preflight red and blocked every push; and a neighbor
  resolved by `ROOT.parent` is not found from a worktree (the gate exited 77, so
  looked at nothing). Countermeasure: a small module that reads the neighbor through `git` at its HEAD, absolute
  path, `GIT_*` variables removed (under a hook, `GIT_DIR` diverts `git -C <neighbor>`), and
  the limit written in `does_not_cover`: a neighbor defect is only seen once committed.
  Counter-test in two steps: the uncommitted defect stays green, the same defect committed
  goes red.
- **The file that DEFINES the convention is also judged by that convention's gate.** The
  control run passes each file as an argument, so it also judges the definition file: tokens placed there
  turned the gate red, the control run became "inconclusive" and the pre-push
  blocked. Countermeasure: the definition carries the gate's waiver marker, and after
  any edit to the source file, run the gate in argument mode ON THAT FILE before
  committing.
- **A gate that compares a tool's OUTPUT byte for byte goes red at every update of
  the tool.** An update of the interpreter and of an image library changed the bytes of
  many images for the same rendering, and the gate blocked every deployment.
  For a lossy rendering (compressed image, PDF, rasterized font), compare the decoded thing
  with a tolerance, and CALIBRATE the threshold on three measurements: tool noise (two
  versions on the same source), the smallest real defect (a tiny retouch injected),
  and the gross defect. An average of the differences may not separate these cases, whereas a count
  of pixels above a threshold does. Write mode follows the same criterion, otherwise it
  rewrites everything at every version of the tool.
- **Tying a CODE to a DECLARATION written for humans, spread over several variants**
  (for example a configuration file spread per environment, with the same
  explanatory sentence in each). Three pieces, none sufficient alone: (1) a REGISTER in the
  script, which takes up the declaration term by term, and everything the code emits must appear in it
  (code-to-text direction); (2) the wording of each searched family looked up in each of
  the variants (text-to-code direction); (3) a FINGERPRINT of each variant's declarative sentence,
  to be re-pasted by hand after review: the gate cannot judge a rewording,
  but it can say that it moved. And
  the "N occurrences of the marker, N read" check finds more than the question asked: a
  counter that does not add up gets read, it does not get adjusted.
- **An injection case placed in the file of the CURRENT VERSION must be carried over at each
  version.** A gate that only judges the notes of the current version stops reading
  the injection left in the old file as soon as the new one exists: the tool returns
  "blind" and the pre-push blocks. Remedy: move the case's `file` to the
  new file in the same commit. To find this kind of cause:
  `git log -S"<old path>" -- tools/gates.json`.
- **A control run that reads a state OUTSIDE THE REPOSITORY is restricted to its own case.**
  The temporary tree copies the repository, but a gate that also reads the machine's home
  directory (`Path.home()`, `~/`, `expanduser`, an absolute path outside the root) judges the REAL disk:
  the orphan item created by another session made the control run "inconclusive" and caused
  the pushes of every session to be refused, over a defect that was not theirs. Countermeasure:
  an option that bounds the judgment to the injected item, declared in `args` in the register,
  while the preflight keeps judging everything; proven on a temporary tree in both
  directions. And if the defect is born from a tool action (a creation), also close it at the source
  with a `PreToolUse` hook.
- **Renaming or moving a file leaves the register pointing at nothing, and the red that follows
  does NOT look like a failing gate.** The `counter_test.file` of the case no longer exists, so the
  gate is reported without a counter-test: nothing is wrong with the gate itself, and looking for
  a broken one is a dead end. Two reflexes: every rename ends, in the SAME commit, with
  `grep -rn "<old name>" tools/gates.json tools/ tests/`; and a red of the counter-test run is read
  line by line, to separate a MISSING case (a path to fix in the register) from a case that LETS THE
  DEFECT THROUGH (a gate to repair).
- **When the register promises a failure that the code does not return, the CODE is wrong.** A
  `covers` field that promises a failure, over a script that only prints a warning, is a promise
  nobody keeps: the warning fires at every preflight, nobody reads it, and coverage recedes. The register is the public
  promise of the gate: close the gap by hardening the code, in the same commit that aligns `covers`
  and `does_not_cover` (which then names what stays a mere warning, and why). **Corollary:** when the
  defect cannot be injected into a file without being caught first by ANOTHER check of the same gate,
  the counter-test does not live in the register's `counter_test`, it lives in the script. Extract the DECISION into a
  function, give it a `--self-test` that checks both outcomes in memory, declare it
  `carries_its_counter_test`, and prove the self-test is not empty with a mutant: put the old verdict
  back in a copy outside the repository, it must go red and name the case.
- **A test that READS the source file can be counter-tested without rebuilding.** If it opens the
  source rather than instantiating the code, the test binary rereads the disk at each run: edit the
  source, rerun only that suite on the last test build, read the named red, then restore from a copy
  taken BEFORE. Never restore with `git checkout -- <file>` in a shared working tree: it erases what
  another session wrote in the same file.
- **A lock carried by a harness plugin is never proven in the session that installs it.** Its unit
  tests prove its pure functions; the engine path is proven only by a FRESH engine: a sandbox
  outside the repository, a test state, then a non-interactive run of the harness with the plugin
  loaded and the forbidden action as prompt, run in BOTH directions (refused, then allowed once
  the release marker is set). A session opened before the installation runs the old module, and a
  partial reload can disarm the locks entirely: neither the old nor the new module can be trusted
  in the session that installs.
