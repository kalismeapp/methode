---
name: blast-radius
description: Find, before writing the first line, everything a code change can break ELSEWHERE than in the diff (other build targets, data persisted on users' devices, UI tests, external services), then prove by a real execution the single fact that makes the change safe. Use as soon as the user asks for a change (rename, remove, move, change a behavior, a key, a label, an identifier), when a brief asserts something about existing code ("X already handles Y"), before a bug fix or a refactor, and before saying "this breaks nothing".
---

# /blast-radius: what a change breaks elsewhere is found beforehand, and proved

Method inspired by `michael-denyer/pstack-claude` (MIT license), text rewritten; the survey in § 3
is adapted from a past project.
The need, as stated by the user: *"when I ask you for a change, identify everything
that could be broken"*. Before this skill, the step lived scattered across lessons.

**Listing the callers is not the work**: `grep` returns them. The work is the breakage that `grep`
does not show, and an impact report that "sounds right" is worth nothing: it sounds right whether
it is true or false.

## 1 · Read the change, including what the diff does not say

The symbols added, modified, deleted, and what the code now does differently. When the request
asserts a fact about the existing code, that assertion is a **hypothesis**: the survey of consumers
decides the design, not the assertion.

## 2 · Find THE fact that makes the change safe

A change that looks risky is almost always safe thanks to a single fact ("this key is read only by
this file", "this label is never compared"). Name it in one sentence. If it holds, most risks fall
at once: the work goes here, not into a long list of "maybes".

## 3 · Look where the `grep` of the symbol stops

Each line with the command that measures it. Keep only the lines the change can touch, and **say
which were discarded and why**.

| Surface the symbol does not show | What breaks silently | How to measure it |
|---|---|---|
| **Other build targets** (extensions, widgets, clients on another platform) that REDECLARE constants by hand | one target writes a key the other no longer reads | `grep -rn "<literal value>"` in those targets' folders: the VALUE, not the symbol name |
| **Data persisted on users' devices** (storage keys, preferences, local database) | renaming or changing the type of a key erases a setting or a history on update | `grep -rn '"<key>"'` then look for a migration; without a migration, it is not a rename, it is data loss |
| **A string read as an identifier**: a label that also serves as a dictionary key, a raw value, a compared value | rewriting the text breaks a lookup | `grep -rn "<whole string>"`: the WHOLE string, not the word |
| **Files indexed by a text key** (per-platform variants, frozen lists in `tools/`) | a reworded key becomes a phantom there: a gate turns red later, far from the change | `grep -rlF "<old key>" tools` before committing. To REWRITE such a file, keep **the indentation it already has** and replace the key **in place** without re-sorting: a changed indentation, or a rewrite that re-sorts the keys, reformats the whole file, a guaranteed conflict in a repository shared by several sessions |
| **UI tests**: they mostly tap on visible TEXT | a reworded label turns a test red, or worse makes it pass on another screen | `grep -rn "<label>\|<identifier>"` in the tests folder |
| **Port to another platform** | a construct accepted by the main compiler is refused or crashes elsewhere | build the target concerned; green on one says nothing about the other |
| **Outside the repository**: servers, site, public listing, server notifications | the contract (JSON, header, version) changes on one side only | read the code of the DEPLOYED service, never the memory of its contract |
| **When the code runs**: main actor, detached task, view lifecycle, background | the order changes, not the text | read the caller AND the moment of the call |

A change of a term in the project's vocabulary does not go through this table: it is searched on
every surface that states it.

## 4 · Say how far each fact is proved

For the fact of § 2 and for each risk retained, go down this ladder as low as reasonably possible,
and **write where you stopped**:

1. I assert it. Worth nothing alone.
2. I show the line: a real `file:line`, or the library's source.
3. I show that the bad case cannot happen: the failure followed step by step does not arrive.
4. I ran it: a test or a script that calls the real code and fails loudly if I am wrong.
5. I reproduced it in the running application (simulator, UI test, device).

Level 4 is most often a unit test of a few lines. Running a build alongside the user's
corrupts a shared cache: let them confirm in their own environment, with the exact command. A red is
read like a green: it is the expected disagreement that proves, not the color (an exception prints
red too).

## 5 · What gets returned, before coding

- **What the change does**, including the non-obvious.
- **The fact that makes it safe**, its level on the ladder, the proof pasted; otherwise "not proved".
- **Risks retained**: how it breaks, `file:line`, real probability and severity, how to check it.
- **Discarded**: what was looked at and why it is sound. A `grep` that returns nothing is an answer,
  provided the instrument sees every form (positive control first).
- **Before delivering**: the simplest test or reproduction that would catch the real defect.

One line is enough for a one-file change whose safe fact is at level 4.

## 6 · The two procedures that rest on it

**Bug fix.** (1) Reproduce it yourself on the surface where it occurs, before any hypothesis; if it
does not reproduce, instrument until it does. (2) Pose hypotheses and eliminate them by the cut that
removes the most unknown, on execution proof. (3) The smallest change the proof justifies: a "just in
case" belt is a hypothesis, it does not ship; a refuted hypothesis gets undone. (4) The original
reproduction passes, on the same surface: "inconclusive" is not a green. (5) The failing test enters
the history BEFORE the fix. At the 2nd failed fix, test the premise before writing a 3rd.

**Refactor.** Pin the behavior BEFORE moving the structure (characterization test, capture, recorded
output: compiling is not a pin). Remove before adding. Migrate all callers and delete the old API in
the same wave, with no compatibility layer. Verify each rename in the real files: usages are always
missing in strings and prose.

## Known pitfalls

- "Dead code since version N" is not proved in the repository alone: an OLD installed binary may
  still write the key that the current code reads, then update itself. An old installed binary can
  still write the key long after the code that wrote it was removed. Measure in production
  data the last activity per major version and the update paths, BEFORE removing a reader of a
  persisted key.
- The VALUE of a shared constant may be written by hand in several targets where the constant's name
  does not exist: a `grep` of the name returns 0 there and would lead to a wrong conclusion.
- Green on one platform says nothing about another: an entry written twice in a dictionary literal
  compiled on one, then crashed on the other.
- A rewritten label served as a lookup key and lived in users' storage: touch only the display, leave
  the identifier.
