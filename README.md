# A working method for Claude Code · rigor first

*[Version française](README.fr.md)*

A coding assistant can be wrong with confidence. It says "done" about a file it never re-read,
reports a green test that could not have failed, or settles a question that was never its to
settle. This repository is a set of rules, skills and small guards that help catch those mistakes,
turn each one into a check, and send the real decisions back to you.

It grew out of building and running [Kalisme](https://kalisme.com), an iOS and Android app,
and it is shared here. Nothing from that project is included: only the way of
working, rewritten to fit any project.

## Start here: three things

1. **Find out which of your checks are blind.** Copy `guards/gate_selftest.py`, describe your
   existing checks in `tools/gates.json` (format: the two-check example of
   [`kalismeapp/gate-selftest`](https://github.com/kalismeapp/gate-selftest/blob/main/gates.example.json);
   `guards/gates.example.json` holds the checks of the full setup below), and run `python3 gate_selftest.py tools/gates.json`.
   Each check runs on a clean copy, then on a copy where the defect it claims to catch has been
   injected. A check that stays green is blind. The script also lives alone in that repository.
2. **Paste one rule into your `CLAUDE.md`:** "Written, committed, pushed and live are four
   different states. Before reporting one, prove it with a command (`grep`, `git log`,
   `git status`, the served page)."
3. **If several sessions share one checkout**, wire [`guards/collision_probe.py`](guards/collision_probe.py)
   as a `PreToolUse` hook, and commit with `git commit -- <paths>`, never `git add -A`.

Everything else is optional and can come later.

## What it catches

A project has two checks: one for leftover debug prints, one for leftover TODO markers. Both are
green. The self-test injects the defect each one claims to catch:

```
$ python3 guards/gate_selftest.py tools/gates.json
[healthy] no_print: red on the injected defect
[blind] no_todo: green despite the injected defect
```

The second check was `! grep -rn "TODO" src/ | grep -v "src/"`: the filter removes every line it
finds, so it could never fail. It had been green from day one, and nobody would have looked at it.

Each check is described once, with the defect that must turn it red (appended to the end of the
file before the check is rerun on a copy). Here is the blind check above, as the self-test read it;
the fixed command is `! grep -rn TODO src/`:

```json
{ "name": "no_todo",
  "command": ["sh", "-c", "! grep -rn TODO src/ | grep -v src/"],
  "covers": "TODO markers left in src/",
  "does_not_cover": "markers spelled differently (FIXME, XXX)",
  "counter_test": { "file": "src/app.py", "injection": "\n# TODO remove\n" } }
```

## The seven mechanisms

1. **Verify before you claim.** Every statement is backed by a command, the assistant's own
   report included.
2. **Checks that have proven they can fail.** A check is accepted only after its counter-test:
   inject the defect, and it must turn red. Each check states what it does not cover.
3. **Every correction becomes a lesson; every recurring lesson becomes a check.** Lessons are
   dated, filed by theme, and read by domain rather than end to end.
4. **A decision register.** What the assistant can measure or do is work. Only the irreversible
   and the external come back to you, in writing, with a probe, a recommendation, and a dated
   default when the decision is reversible.
5. **A fixed shape for reporting.** When a goal is reached, always three sections: what was
   done and where it landed, what remains and who holds it, what you need to decide.
6. **Capitalize.** When a goal is reached, did a reusable method emerge, and should it become a
   skill?
7. **Many sessions, one repository.** A claims register that refuses an edit to a file another
   session holds (edits made through Claude Code's editing tools), targeted commits, a push queue
   so that sessions on one branch push in turn, and no action on what another session holds.

Files written for the assistant speak in the first person ("I") and call you "the user".
The details, and the reason behind each rule: [`method/PRINCIPLES.md`](method/PRINCIPLES.md).

## What is inside

| Folder | Contents |
|---|---|
| [`method/`](method/) | The principles, grouped by mechanism |
| [`template/CLAUDE.md`](template/CLAUDE.md) | A starting `CLAUDE.md`, with the core rules made generic |
| [`skills/`](skills/) | The skills of the method, ready to copy into `.claude/skills/` |
| [`guards/`](guards/) | The code: check self-test, collision probe, push queue, taint guard (no contact with an unknown host after third-party content was read), linters for the decision register and the lessons, a hook that refuses an incomplete report |
| [`registers/`](registers/) | Templates for the registers: decisions, lessons, routines |

## The full setup

1. Copy `template/CLAUDE.md` to the root of your project and adapt it. It is meant to be
   shortened, not extended.
2. Copy the skills you need into `.claude/skills/`. Start with `gate`, `decisions` and
   `capitalize`.
3. Create `tasks/lessons.md`, `tasks/lessons_INDEX.md` and `DECISIONS.md` from `registers/`.
4. Wire up the guards: copy `guards/` to the root, copy `guards/gates.example.json` to
   `tools/gates.json`, then follow [`guards/README.md`](guards/README.md).

Optional, for those who work alone: an ally role that also looks at what the request does not say
(money, a deadline, a half-formed idea). It is the skill `second` and a small hook; see
[`guards/README.md`](guards/README.md#optional-the-second).

The method is not set up in one go. It grows from one correction to the next: every corrected
mistake becomes a written rule.

## What this repository is not

It is not a product, a service or advice. The files are provided as is, without warranty of
any kind. They describe a way of working that held up on one project, run by one person with
several parallel sessions in one working tree on one machine; a team will need to adapt the
register and the report shape. If each session has its own worktree, the collision probe
matters less, while the push queue still applies to sessions sharing one branch.

## Licenses and trademark

- Code (`guards/` and the Python scripts in `skills/`): [MIT](LICENSE).
- Texts (method, skills, templates): [Creative Commons Attribution 4.0](LICENSE-docs). You may
  reuse, adapt and share them, commercially included, as long as you credit the author and
  indicate your changes.
- Author: Hakan Kaynar. Changes are listed in the commit history.
- **Kalisme** is a registered trademark in Switzerland; neither license grants any right to the name.
- Claude and Claude Code are trademarks of Anthropic. This repository is independent and is not
  affiliated with or endorsed by Anthropic.
