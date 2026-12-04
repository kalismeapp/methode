---
name: external-audit
description: Triage an audit, an opinion or a list of recommendations produced elsewhere, by a tool or a consultant (site audit, opinion on a document, checklist on a vendor integration). Measure each claim against the real source, discard what is false or already done, apply what follows from a decision already made, and enter in the register whatever touches a fundamental decision. Use as soon as the person in charge pastes a document from elsewhere and asks whether we make these mistakes or what to take from it.
---

# /external-audit: an audit from elsewhere gets measured before it gets applied

On a past project, two successive audits of the same site, produced by the same tool a few days
apart, had the same shape: half the document described what already existed or assumed URLs, and the
only real defect was not where the audit looked. An outside author knows neither the real state of
the source, nor the decisions already made, nor the in-house names.

## 1 · Before reading the audit

Get up to date on the real state (`git fetch`, `git status`, latest commits of the repository
concerned), then read the domain's memory and the audits already triaged: what is measured there is
not rerun.

## 2 · Measure each claim, on the thing SERVED or in place

- **URLs or files cited**: they do not necessarily exist. Probe them (`curl -s -o /dev/null -w
  "%{http_code} %{url_effective}" -L <url>`), and measure the whole site map rather than a sample.
- **A product direction formula**: search for it in every served variant, in the HTML AND in the sources
  that generate it.
- **The STRUCTURE, not only the words**: a word gate does not see a repeated shape. Search for the
  words AND the structure.
- **Gates already in place**: rerun them before believing a gap exists.
- **Any text the product displays or generates is a surface**: an audit extends to it.
- **"Anti-bot block", "firewall", "access denied"**: it is almost always the auditor's reading tool.
  Prove it by user agent, on the pages cited.
- **An alert from a ROBOT (validator, Lighthouse, a site scanner) is not a compliance measurement**:
  its check is most often lexical and ignores the context that makes the flagged form correct.
  Measure the CONTEXT on the served page (`curl -sL`, never `curl -s`: without following redirects
  you measure the redirect page). Case paid for: an "image without ALT" warning on empty images all
  placed in an `aria-hidden="true"` container, where `alt=""` is the compliant form. Nothing to fix;
  writing the text that turns the report green without serving anyone is a phantom setting. When the
  alert is an accepted false positive, record it in the domain's memory with the prohibition to "fix"
  it, otherwise a later session reopens the subject.
- **"Missing" structured data**: count per page before believing it.
- **A recommendation that contradicts a chosen product direction**: confront it with the current plan
  before applying it.
- **A brief for a new feature is measured against the EXISTING features, name by name,** not only
  against the code it cites: a document written outside the repository asks again for what exists
  by renaming it. List the domain's features and look for the functional duplicate, otherwise we
  build a second system that contradicts the first.
- **A derived signal may work in only one case**, and the brief never says so: for any
  personalization taken from a third-party document, measure in which cases its input signal exists.

## 3 · Classify, then act

| verdict | action |
|---|---|
| false, or assumed URL | discard it, one line in the report |
| already done | cite the memory or the commit, redo nothing |
| follows from a decision already made | apply it everywhere, in the source if the page is generated |
| touches product direction, tone, URL architecture | `/decisions`, add mode, with my recommendation and a dated default if reversible |

## 4 · Apply and prove

1. Fix the **source**: a generated page is fixed in its generator, otherwise the next generation
   undoes the fix.
2. Preview, desktop AND mobile, every layout direction the project supports.
3. Rerun the gates, targeted commit (`git commit -- <files>`), deploy with a rollback point, and
   reread the served page with `curl`.

## 5 · An opinion on a DOCUMENT (contract, specification)

On a past project, an opinion was about an old rendering of the document: the source had changed
since.

**Check which version of the document the opinion read**: it names a file, find it, read its date,
compare it to the current source, then triage each point: in place, outdated, to postpone, or a
decision for the person in charge.

## 6 · An audit of the SETUP (infrastructure, backups, Claude configuration)

An audit that reads a document judges that document, not the setup: each figure gets reread at its
source.

1. **The alarming count is verified in the field that is authoritative.** An "N gates without
   counter-test" came from an instrument that read only one of the two forms of the register. Fix the
   instrument, then regenerate the document.
2. **A backup is proved by a restore**, never by a green log: restore a control file from EVERY
   destination, compare the fingerprint, then automate the test. Read the date of the last backup of
   each declared destination: a destination can stay listed without running.
3. **Claude's configuration is measured with the real function**: what the session sees of the skills
   list (display budget, truncated descriptions), not the number of files. A handoff is retired only
   after its citations have been counted.
4. **A zero usage is re-measured with a wider instrument** before concluding: a wiki seemed read by a
   few sessions when counting only the read tool, by many more when counting every tool call.
5. **"Restrict permissions" is confronted with its effects**: extending the guard (refusing
   destructive remote actions) sometimes protects as much without breaking the routines.
6. Classification as in § 3; a physical action by the person in charge goes to the register.

## 7 · Advice that proposes to produce

**Inventory what exists before producing**: most of the requested deliverables already exist, under
another name. Keep what MEASURES (a scoring grid, the faults revealed by a real case).

## 8 · A checklist of VERIFICATIONS on our integration of a vendor

A post listed ten mistakes to avoid with a third-party vendor; the code covered eight, the other two
did not live in the code, and half of my first draft of "what remains to be done" was wrong.

1. **Measure each point on the code, by a command, in the order of the list.** A covered point is
   proved by the file and the line. A point at zero occurrences is a real gap.
2. 🔴 **A point absent from the code is not necessarily a gap.** It may be covered by the **vendor's
   default**, or impossible without a paid option. Before writing "what remains to be done", read at
   the vendor: the current plan, what it does on its own, the conditions of the option.
3. **Separate from the start the three natures**: what the CODE can close alone (I do it), what lives
   only in the vendor's CONSOLE (dated document, with its counter-test), what is a commitment or an
   irreversible action (register).
4. **An invariant that must hold on all FUTURE occurrences is kept by a structural test,** not by a
   review: per file, compare the number of calls to the number of requests for the option. The needle
   is placed on the real call to the gateway, not on a method name the service shares, which yields a
   false red.

## Known pitfalls

- An event handler keys on what the helpers it calls read, not on the most visible field of the
  event: wrong key, no error, it runs green while never finding anything. An object's identifier is
  never written into another object's column.
- A code formatter rerun on an already non-conforming file overflows the scope: measure whether the
  file passed at HEAD (`git show HEAD:<f>`) before running it.
- An auditor had seen only a handful of URLs; half of their document described what already existed.
- A home-made crawler must respect `<base href>`, otherwise false 404s. Never GET a script URL.
- The audit listed folders as pages: they answer 403, no link cites them. Nothing to fix.
- "0 occurrences" of a formula, and yet a page taught it by its structure: search for the words AND
  the structure.
- A check was green while other surfaces said otherwise: once the defect is found in one place, sweep
  ALL surfaces (read-only batches, one per surface, with an inspector that tries to refuse).
- A GENERATED page is fixed in its source, then by its tool.
- Gitignored files (generated files) get backed up before deployment, then fingerprints compared.
- An audit produced by an answer engine announced "structured data 4/10" and "anti-bot block": both
  were false. Its substantive recommendations went against a chosen product direction.
- Deploying when the diff carries other sessions' commits: compare the fingerprint of each of their
  served files with the server's before publishing.
- A browser preview may open at a width that is already the mobile layout: fix the width to judge
  the desktop.
