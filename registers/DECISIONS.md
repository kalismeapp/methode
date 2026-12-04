# Decision register

Only what requires the person in charge belongs here: what Claude can measure or do is work,
not a decision. Each decision is written when it arises, never only in the body of a message.
Usage: skill [`decisions`](../skills/decisions/SKILL.md). Format check:
`python3 guards/decisions_lint.py DECISIONS.md`.

Three natures:

| nature | what it is |
|---|---|
| `word` | the person in charge decides, nobody else can |
| `action` | only they can act (an account, a device, a signature) |
| `event` | nothing to decide, waiting for a dated fact |

Fictional example, to be replaced with your own:

## D-001 · Should the nightly backup go from 7 to 30 days of retention?

- **status**: open
- **nature**: word
- **opened**: 2026-01-12
- **source**: the January 12 check shows a restore requested on 9-day-old data, which is impossible
- **reversible**: yes, retention can be lowered at any time
- **default**: retention goes to 30 days if nothing is said before 26-01-2026
- **deadline**: 2026-01-26
- **blocks**: any restore beyond 7 days
- **my recommendation**: yes, 30 days; the stored volume is measured and stays within current storage
- **probe**: `python3 tools/decisions/probe_D001_retention.py`
- **measured**: 2026-01-12
- **verdict**: OPEN: retention read as 7 days in the configuration

**The question**: one sentence, put the way the person in charge would read it cold.

**What is measured**: the facts, with their source, measured BEFORE writing this block.

**What the answer triggers**: for each possible answer, what happens next.
