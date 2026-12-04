---
name: harness-news
description: Evaluate what a new Claude Code feature or session tool (hook, plugin, imported skill, connector, mode, new model) would add to the existing setup, and turn it into a proposal that can be decided. Use when the person in charge asks what a new feature is good for, whether to adopt it, or when an announcement offers a mechanism that overlaps an existing guard.
---

# /harness-news: measure a new feature against the setup before adding it

The earlier case without a method: a third-party skill was tried out without measurement and never
invoked again. A setup made of hooks, gates, routines, a decision register, lessons and a memory
grows quickly. A feature added without knowing what it replaces only lengthens the list the person
in charge has to understand.

## 1 · Understand the feature on this machine, not from its docs

1. Load its official docs. For every capability you plan to cite, find it again in the type file or
   the schema, never from memory.
2. **Make it work once here**, in a throwaway folder, with its own validation tool. A capability
   that has not run on this machine does not go into the proposal.
3. Note its stability (early access? versioned?) and its failure mode (does it block or let things
   through when it crashes).
4. **A third-party skill that ships scripts goes through a skill scanner before any trial** (pick
   one for the project). Read every high-severity finding on its own line: the overall verdict is
   worthless alone. Then run the trial **restricted**: pinned commit, throwaway `HOME`, `env -i`, no
   key, no access to the browser or the keychain.

## 2 · Inventory what exists, in layers, with a sub-agent

A read-only sub-agent, figures obtained by command, bounded report: hooks (`.claude/settings.json`
and the machine settings), git hooks, preflight and `tools/gates.json`, CI, `ROUTINES.md`,
`DECISIONS.md`, lessons, memory, skills and agents, and a section "overlaps and mechanisms
triggered by nothing".

Sort the result into **5 layers** (the action in session · the commit and the push · the preflight ·
the nightly runs and routines · the registers), each with its moment, its owner and its failure
mode. A new feature usually replaces only one layer: say which.

## 3 · Put every use case through the same filter

One table, one case per row: **what it closes** (a dated gap from an audit, an open decision, a
script), **value**, **risk** with its countermeasure, **verdict** (do it, at which stage · study
later · rejected). Rejected cases are listed with their reason, so nobody reopens them.

## 4 · Propose in stages, from non-blocking to blocking

- Stage 1: observe (nothing is refused, everything is visible).
- Stage 2: protect (refusal in session), after a period at stage 1.
- Stage 3: replace the existing mechanism, after a period at stage 2, and only what held up.

Each stage is reversible with `git revert`, and the new mechanism gets its preflight gate
(revalidated at every engine update) before any session loads it.

## 5 · What the study found along the way is fixed the same day

A mechanism "triggered by nothing" that the inventory turns up is debt: the gate, routine or comment
is fixed in a separate, named commit, not left as a "to do" line in the study.

## 6 · The decision

A single block in the register (`/decisions`, add mode), reversible, with stage 1 as the dated
default and the blocking stages waiting for the agreement of the person in charge: they change what
the session refuses. The study lives in `tools/setup_audits/<date>_<subject>.md`, in 7 sections:
key points · what it is · the setup in layers · the use cases · the proposal · autonomy and
security · limits.

## 7 · The case of a new MODEL

A new model is not trialed, it is already there: the question becomes "which of our instructions
have become wrong or useless".

1. **Read the provider's pages, not a summary**: the model's prompt guide, release notes, migration
   guide, and the Claude Code default effort. A third-party summary (video, answer engine) is judged
   point by point against those pages: on the original project, one such summary mixed accurate
   points, distorted points, points taken from the general guide, and one point that said the
   opposite of the guide.
2. **Check what the harness already carries**: Claude Code builds part of the text the guide
   recommends into its own system prompt. Pasting it again into `CLAUDE.md` duplicates the
   instruction (observed in 2026, to be rechecked).
3. **Measure our instructions**: a script to write for the project counts the absolutes per file,
   the delegation instructions, the agents that inherit the model, the model identifiers in the
   code.
4. **Change only what is observed**: an instruction is never added as a precaution, one change at a
   time, measured. The internal model-choice documentation is updated the same day.

## Known pitfalls

- **Citing a capability read in the docs without having seen it in the type file**: the landing
  page promises, the schema says what is actually allowed.
- **Trusting the inventory on an orphan**: a script looked triggered by nothing, yet it was the
  probe of a decision, rerun every week. Search `DECISIONS.md` before writing "orphan".
- **Doing the inventory yourself**: it fits in a light sub-agent; doing it in the main session
  clutters the context that must keep the synthesis.
- **Believing a scanner's verdict in either direction**: a top score could come from a development
  script and defensive instructions, while the real risk (cookie reading) sat in lower-ranked
  findings.
- **Promising a network trial from a cloud container**: it does not always reach the target
  services. The tool is run in simulation there; the real trial happens on the machine, and the
  decision says so.
