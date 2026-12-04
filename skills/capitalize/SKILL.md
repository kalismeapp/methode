---
name: capitalize
description: At each goal reached, assess whether what the session just accomplished contains a reusable method (approach, sequence, reasoning), then create the skill that keeps it or enrich the one that already exists. Also keeps successes: what the person in charge or an external measurement validated, with the ingredient that made the difference. Use before writing an end-of-goal report, when a skill followed along the way turned out wrong or incomplete, when the person in charge corrects a way of working, or when they validate a delivered result.
---

# /capitalize: what a session learned does not die with it

Principle: **memory** keeps small durable facts, a **skill** keeps longer procedures, loaded only
when a task calls for them. An existing skill gets **amended** rather than duplicated.

## 0 · The trigger is not my judgment

A reminder like "remember to capitalize when you're done" would fire at the exact moment I believe
I'm done, so never. The trigger has to live in the harness: a `Stop` hook
(`guards/hook_stop_report.py`) refuses an end-of-goal report that lacks a "Capitalization:" line.
Doing the assessment **before** writing the report avoids one more round.

The assessment covers the **whole goal**, from the person in charge's request, not just the last turn.

## 1 · The 3 signals of a method worth keeping

1. **A sequence of several steps in an order that matters**, which a later session would re-derive,
   and which will come back: a batch, a pass, a pipeline, an investigation, a port.
2. **A resolved dead end**: the path that works, found after attempts that did not. The failed
   attempts are half the value; they become the "Known pitfalls".
3. **A correction by the person in charge about a way of working** (not about a fact). The lesson
   goes into `tasks/lessons.md` anyway; if a skill describes the corrected way, it gets corrected too.

None of the 3: the line is "nothing", and it is the most frequent answer. A one-step goal, an
answer to a question, an isolated fix have no method to keep.

## 2 · The filter: where does what I learned go, if not a skill

| what I learned | where it goes |
|---|---|
| a durable fact (a path, an identifier, a state) | a memory |
| a trap, a correction | `tasks/lessons.md` |
| a settled convention that must hold on its own | a gate (`/gate`), if needed a `CLAUDE.md` rule |
| a decision that belongs to the person in charge | `/decisions` |
| a result validated by the person in charge or by an external measurement | a register of successes (§ 7) |
| **a procedure that will be rerun** | **a skill** |

One goal can feed several lines. Only the last one continues here.

## 3 · Search before creating: enriching is the default case

```bash
grep -il "<keyword>" .claude/skills/*/SKILL.md .claude/commands/*.md
```

- A skill whose `description` would have triggered on this task exists: **enrich it**, with a
  targeted amendment at the point of the procedure where the step was missing, or in "Known pitfalls", dated. Never a full rewrite for one addition.
- Only the **project's own** skills get enriched. An imported skill (plugin, user folder) is replaced
  on update: whatever is written there would disappear. The contribution goes into the project skill
  that calls it.
- Nothing covers the task: **create**.

## 4 · Creating: the form

- **Where**: `.claude/skills/<name>/SKILL.md` of the repository where the method is practiced,
  versioned and pushed. Short name, lowercase.
- **The `description` is the trigger**, the only part read before loading: what the skill does, then
  "Use as soon as …" in the words a session would use when approaching the task, not the words of the
  method.
- **The body**: title `# /<name>: <what it guarantees>`, one line of origin, the numbered steps with
  the EXACT commands (run in the session, never reconstructed from memory), then "Known pitfalls", each dated. Under 200 lines; detail goes in a neighboring file, cited.
- **Name it where the task passes**: in the project's skills table and in the document that task
  already goes through (a `tools/` folder README, a routine's procedure, a handoff). That is what gets
  it loaded.
- **Targeted commit, then push**: only the skill's files and the table that names it.

Creating or enriching a skill is reversible and internal: never a decision for the person in charge.

## 5 · The report line

Last bullet of the "What I did" section, always with the word "Capitalization:" (the hook reads it):

- `Capitalization: skill /<name> created, <what it encodes>, pushed.`
- `Capitalization: /<name> enriched, <what was added>, pushed.`
- `Capitalization: nothing, <why in a few words>.` (a single step, already covered by /x, a lesson and not a procedure)

"Pushed" gets probed before it is written: `git log --oneline -1 -- .claude/skills/<name>/` then
`git status -s`.

## 6 · Along the way, not only at the end

A skill followed during the task turned out wrong, outdated or incomplete (a command that no longer
works, a missing step, an unflagged trap): fix it **on the spot**, in the task where it is found
faulty. The line will say "enriched".

## 7 · A success is kept like an error

Lessons keep errors; without a symmetric register, the method is capitalized but not the result: we
know how we worked, not what was recognized as good.

**A success has proof that does not come from me.** The scale:

- **S1**: succeeded first time, no rework (counted, not written);
- **S2**: validated by the person in charge, their words dated;
- **S3**: validated from outside, a figure above its baseline;
- **S4**: rerun a 2nd time, the recipe becomes the default.

"I'm done", a green gate, an approved plan or silence are not successes.

**The trigger** is not my judgment: a lexical radar, to be written for the project, hears the
validation words ("bravo", "that's very good") and injects the instruction. It is lexical: it is up to
me to sort the delivered result from the approved plan.

**The gesture, before the end of the turn**:

1. One line in the register of successes (`tasks/successes.md`, to be created for the project):
   `[date] | S2 | what succeeded | "their words" | the ingredient | where to rerun it`.
2. **The ingredient is the field that counts**: 1 to 3 choices that made the difference, stated
   precisely enough to be redone ("real data rather than fabricated", not "polished"). If I cannot
   name it, I compare with the earlier version, the one that was not validated.
3. The recipe goes into the domain's skill, section "What worked" (counterpart of "Known
   pitfalls"), or a skill is born if nothing covers it and it will come back (§ 3 and § 4).
4. **S3 gets measured, not awaited**: take the outside measurement when it exists and edit the line.
   An old S2 without a measurement goes up in the weekly review.
5. **S4 changes the default**: the 2nd success of the same recipe is written into the `description`
   of its skill ("the default style").

The report line then says: `Capitalization: success S2 recorded, <the ingredient>`.

**Condition of life**: if, after a delay fixed at opening, no line of the register has been rerun
(no S4, no recipe reread before producing), the mechanism is retired.

## Known pitfalls

- **A safeguard whose trigger depends on the judgment it corrects never fires**: an end-of-task
  verification skill, left to my initiative alone, was not invoked in two weeks. Hence the hook of
  step 0.
- **A skill that nothing names is a dead skill**: the ones that get used are named in a procedure
  that is traversed.
- **Creating by reflex produces inactive skills.** One skill too many dilutes the ones that serve:
  enrich first.
