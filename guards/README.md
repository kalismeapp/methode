# Guards

Eight small Python 3 scripts (one of them optional), no dependencies, for working with Claude Code without
trusting an unverified green. MIT license. None of them modifies the project's files:
`collision_probe.py` writes its claims inside `.git/`, `second_radar.py` and `taint_guard.py`
write their state in your home folder, `push_queue.py` pushes only when you run it.

## The guards

- `gate_selftest.py`: for each gate in `tools/gates.json`, checks that the command
  is green on a clean copy, then red once the defect is injected. Verdicts:
  healthy, blind, already red (missing command included), no counter-test.
  Exits 1 on any verdict other than healthy, 2 if the register is unreadable or empty. Format: see `gates.example.json`, to be
  copied to `tools/gates.json` (the register is read from `tools/`, and commands
  run from the repository root, its parent folder).
- `decisions_lint.py [DECISIONS.md]`: every open `## D-NNN · question` block carries
  `probe`, `reversible`, `default`, `my recommendation`; reversible: default with a
  DD-MM-YYYY deadline; irreversible: default "none".
- `lessons_lint.py [tasks/lessons.md]`: every lesson follows
  `[YYYY-MM-DD] | what went wrong | rule` and is filed under a `## ` heading.
- `hook_stop_report.py`: Stop hook. A report (a section heading "What I did" or
  "What remains") without the line "Capitalization:" is refused. In a project that
  installed the Second (below), the line "The Second:" is required too, and may not
  admit a finding "not handled".
- `collision_probe.py`: several sessions, one working tree. As a `PreToolUse` hook, a
  session that writes a file claims it; another session that tries to write the same
  file is refused while that file still has uncommitted changes. `check [session]`
  lists every modified file with the session that holds it; `mine <session>` gives the
  paths to pass to `git commit -- <paths>`; `release <session>` drops the claims after
  the commit. Claims expire after `CLAIM_TTL_MINUTES` (default 120) without a write.
  It only sees writes made through Claude Code's editing tools, and only protects files
  that git shows (tracked or untracked), not ignored ones.
- `push_queue.py`: a shared push queue for parallel sessions on one branch: the preflight
  runs outside the lock, in parallel, on the exact commit that will leave; under the lock,
  the push is re-checked only if the remote moved on our files or a local commit was added
  after the preflight. Every wait is logged. No hook to wire: run
  `PUSH_QUEUE_PREFLIGHT="<your check>" python3 guards/push_queue.py push`; the matching
  pre-push example is in `skills/push-queue/SKILL.md`.
- `taint_guard.py`: once a session has read third-party content (a web page, a search, any
  MCP tool unless you list it under `trusted_tools`, a `curl` or `gh` that reads a foreign
  host), a Bash command that reaches a host outside your list, to send or to read (`ssh`,
  `scp`, `rsync`, `curl`, `wget`, `nc`, `gh`, `git clone` or `push` to a URL...), is refused
  until you name that host in a message; so is a destination or a command built at run time,
  a script piped into a shell, and any change to the guard or the network settings. The
  command is read as a shell reads it, so a host quoted in a `grep` or written into a file
  passes. Your own hosts go in `guards/taint_guard.json`
  (`{"own_hosts": ["*.example.com", "10.0.0.*"]}`); each refusal is logged, without the
  command, in `~/.claude/taint-guard/refusals.jsonl`, to correct the list when one was wrong.
  The taint of a session is kept 30 days.
  A seatbelt against injected instructions, not a sandbox: what it does not see is listed at
  the top of the script.

## Wiring the hooks (`.claude/settings.json`)

```json
{
  "hooks": {
    "Stop": [
      { "hooks": [ { "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/guards/hook_stop_report.py\"" } ] }
    ],
    "PreToolUse": [
      { "matcher": "Edit|Write|MultiEdit|NotebookEdit",
        "hooks": [ { "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/guards/collision_probe.py\" hook" } ] },
      { "hooks": [ { "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/guards/taint_guard.py\" hook" } ] }
    ],
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command",
          "command": "python3 \"$CLAUDE_PROJECT_DIR/guards/taint_guard.py\" prompt" } ] }
    ]
  }
}
```

Keep only the hooks you use. The collision probe only sees writes made through Claude
Code's editing tools: a file written by a shell command shows up in `check` as
"Modified, claimed by nobody".

The Stop hook (`hook_stop_report.py`) reads `last_assistant_message` on stdin, or failing that the last message of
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

## Optional: the Second

For those who work alone with the assistant. The Second is an ally role: beyond the task, it
looks at what the request does not say (the money, a deadline, a half-formed idea, a tool
nobody used) and deals with it or brings it up. It is opinionated and worth trying only if
that is what you miss. To install it:

1. Copy `skills/second/` into `.claude/skills/second/`. From then on, `hook_stop_report.py`
   also requires the line "The Second:" in each report.
2. Optionally, wire `second_radar.py`. As a `UserPromptSubmit` hook it spots signals in the
   user's message (money, deadline, budding idea, a question the assistant should have
   anticipated, approval) and reminds the assistant to deal with them; as a `SessionStart`
   hook it replays the signals of the last 7 days for the same project. Its log, private to
   you and outside the repository, keeps an excerpt of each flagged message: read the
   script's header before using it. To use your own words, create
   `guards/second_radar.json` (same keys as the built-in lexicon). It is lexical: a stake worded differently is missed, and an
   everyday word can trigger it. Add these two keys inside the `hooks` object of
   `.claude/settings.json` (if `UserPromptSubmit` is already there for the taint guard, add
   the entry to its list):

```json
"UserPromptSubmit": [
  { "hooks": [ { "type": "command",
      "command": "python3 \"$CLAUDE_PROJECT_DIR/guards/second_radar.py\" message" } ] }
],
"SessionStart": [
  { "hooks": [ { "type": "command",
      "command": "python3 \"$CLAUDE_PROJECT_DIR/guards/second_radar.py\" session" } ] }
]
```
