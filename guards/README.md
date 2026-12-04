# Guards

Four small Python 3 scripts, no dependencies, for working with Claude Code without
trusting an unverified green. MIT license. All of them are read-only on the project.

## The guards

- `gate_selftest.py`: for each gate in `tools/gates.json`, checks that the command
  is green on a clean copy, then red once the defect is injected. Verdicts:
  healthy, blind, already red (missing command included), no counter-test.
  Exits 1 on any verdict other than healthy. Format: see `gates.example.json`, to be
  copied to `tools/gates.json` (the register is read from `tools/`, and commands
  run from the repository root, its parent folder).
- `decisions_lint.py [DECISIONS.md]`: every open `## D-NNN · question` block carries
  `probe`, `reversible`, `default`, `my recommendation`; reversible: default with a
  DD-MM-YYYY deadline; irreversible: default "none".
- `lessons_lint.py [tasks/lessons.md]`: every lesson follows
  `[YYYY-MM-DD] | what went wrong | rule` and is filed under a `## ` heading.
- `hook_stop_report.py`: Stop hook. A report (a section heading "What I did" or
  "What remains") without the lines "Capitalization:" and "The Second:", or whose
  "The Second:" line admits a finding "not handled", is refused.

## Wiring the hook (`.claude/settings.json`)

```json
{
  "hooks": {
    "Stop": [
      { "hooks": [ { "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/guards/hook_stop_report.py\"" } ] }
    ]
  }
}
```

The hook reads `last_assistant_message` on stdin, or failing that the last message of
`transcript_path`. It blocks only once (`stop_hook_active`).

## Preflight

The preflight is the script that chains all gates before a push. In its simplest form:

```bash
python3 guards/decisions_lint.py && python3 guards/lessons_lint.py \
  && python3 guards/gate_selftest.py tools/gates.json
```

## Tests

```bash
python3 -m unittest discover -s guards/tests -v
```

Each guard has a clean case (exit 0) and a faulty case (exit 1): that is its
counter-test.

## Limits

The guards read form, not truth: a probe or a recommendation that is present but
wrong passes. `gate_selftest.py` copies the whole repository (excluding `.git`, `node_modules`, `__pycache__` and `.venv`): keep the
repository light. Exit code 2 means the register is unreadable. An injection at the end of a file only proves a defect of that kind.
