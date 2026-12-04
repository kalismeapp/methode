# A working method for Claude Code · rigor first

*[Version française](README.fr.md)*

A coding assistant can be wrong with confidence. It says "done" about a file it never re-read,
reports a green test that could not have failed, or settles a question that was never its to
settle. This method makes sure that **every claim is
proven, every mistake becomes a safeguard, and every decision goes back to whoever has to make
it.**

It grew out of building and running [Kalisme](https://kalisme.com/?via=github), an iOS and
Android app, and it is shared here, free of charge. Nothing from the project itself is
included: only the way of working, rewritten to fit any project.

## The seven mechanisms

1. **Verify before you claim.** Every statement is backed by a command, including the
   assistant's own report: "written", "committed", "pushed" and "live" are four states, each
   with its own proof.
2. **Gates that have proven they can fail.** An automated check is accepted only after its
   counter-test: inject the defect, and it must turn red. Each gate states what it does not
   cover.
3. **Every correction becomes a lesson; every recurring lesson becomes a gate.** Lessons are
   dated, filed by theme, and read by domain rather than end to end.
4. **A decision register.** What the assistant can measure or do is work. Only the irreversible
   and the external go back to the person in charge, in writing, with a probe, a
   recommendation, and a dated default when the decision is reversible.
5. **A fixed shape for reporting.** When a goal is reached, always three sections: what was
   done and where it landed, what remains and who holds it, what must be decided.
6. **Capitalize, and look up.** Every goal reached raises two questions. Did a reusable method
   emerge, and should it become a skill? What lies beyond the request that the person in charge
   cannot see yet (the role of "the Second")?
7. **Many sessions, one repository.** A collision probe before each task, targeted commits, and
   no action on what another session holds.

Throughout the repository, **the person in charge** is whoever leads the project and owns its
decisions. Files written for the assistant speak in the first person ("I") and address the
person in charge ("you").

The details, and the reason behind each rule: [`method/PRINCIPLES.md`](method/PRINCIPLES.md).

## What is inside

| Folder | Contents |
|---|---|
| [`method/`](method/) | The principles, grouped by mechanism |
| [`template/CLAUDE.md`](template/CLAUDE.md) | A starting `CLAUDE.md`, with the core rules made generic |
| [`skills/`](skills/) | The skills of the method, ready to copy into `.claude/skills/` |
| [`guards/`](guards/) | The safeguard code: gate counter-tests, linters for the decision register and the lessons, a hook that refuses an incomplete report |
| [`registers/`](registers/) | Templates for the registers: decisions, lessons, routines |

## Getting started

1. Copy `template/CLAUDE.md` to the root of your project and adapt it. It is meant to be
   shortened, not extended.
2. Copy the skills you need into `.claude/skills/`. Start with `gate`, `decisions` and
   `capitalize`.
3. Create `tasks/lessons.md`, `tasks/lessons_INDEX.md` and `DECISIONS.md` from `registers/`.
4. Wire up the safeguards: copy `guards/` to the root, copy `guards/gates.example.json` to
   `tools/gates.json`, then follow [`guards/README.md`](guards/README.md).

The method is not set up in one go. It grows from one correction to the next, and that is the
point: every corrected mistake becomes a written rule.

## What this repository is not

It is not a product, a service or advice. The files are provided as is, without warranty of
any kind. They describe a way of working that held up on one project; they need to be adapted
to yours.

## Updates

The repository is updated when the method evolves. Each version is reviewed before it is
published.

## Licenses and trademark

- Code (`guards/` and the Python scripts in `skills/`): [MIT](LICENSE).
- Texts (method, skills, templates): [Creative Commons Attribution 4.0](LICENSE-docs). You may
  reuse, adapt and share them, commercially included, as long as you credit the author and
  indicate your changes.
- Author: Hakan Kaynar.
- **Kalisme** is a registered trademark in Switzerland. Neither license grants any right to the
  name: it may not be used to name a derived project.
