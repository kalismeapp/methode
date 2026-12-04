---
name: verify-sources
description: Verify at the source the research claims of a text meant for publication (article, documentation, presentation): each cited author classed Studied, Inspiration or Resonance, each reference opened through its DOI, each "has shown" judged against meta-analyses and their counterweights, then honestly reworded. Use whenever a public text cites science, before publishing or correcting a passage that claims a confirmation.
---

# /verify-sources: one false reference ruins a whole page

On the original project, a public text cited research work without verified sources. Some passages
claimed a confirmation that the research did not give.

## The procedure, in this order

1. **Extract the exact text**, never from memory: a script on the published source (frozen source
   file, served page). Keep it as JSON, it is the input of the workflow.
2. **Two-stage workflow, in batches of 4** (the machine is shared):
   - **Research** (mid-tier model, medium effort), one agent per unit: each author, their family,
     1 to 3 references with a DOI resolved by the agent itself, the verdict on the sentence, a
     rewording if it overclaims.
   - **Cross-check** (strongest model, high effort), one adversarial reviewer per unit: refute each
     DOI, each attribution, each verdict, add the published counterweights, return the complete
     final result (not a diff). Both prompts carry the exact text of the unit and the rules below,
     and forbid any file modification. On the first pass of the original project, the adversarial
     reviewer found errors the first stage had not seen.
3. **Crossref check independent of the agents**: `python3 crossref_check.py results.json
   crossref_report.json`. First author and year, compared to the citation (print year, online year and issue
   year). A mismatch is corrected in the citation, never ignored.
4. **Write the table** by hand: the synthesis and the wordings to decide first, the generated detail
   in an appendix, the raw data alongside.
5. **The published text belongs only to the person in charge**: any correction that one of their
   decisions does not already cover goes to the register (`/decisions`), irreversible, with no
   default.

## The schema rules

- **Families**: Empirical (peer-reviewed research), Conceptual (theory, argument, seminal
  text), Popular (informal or practice-based sources with no research base). Popular sources are
  named separately, never left out.
- **No reference is opened without a DOI (or PMID) resolved by the agent**; a monograph or a seminal text
  is cited by ISBN or edition.
- **Figures read in the abstract, otherwise no figure.** The reviewer caught an effect size that no
  abstract carried.
- **When in doubt, lean toward "our own working hypothesis"**: when the cited research covers only part and
  the text's own assembly remains to be demonstrated, that is the right level. Then present the
  level per component (what is empirical, conceptual, popular), not the same label everywhere.
- **Prefer meta-analyses and systematic reviews**, cite the counterweights when they exist
  (replication failures, effects reduced after bias correction, retractions, published critiques),
  without assuming them: the agent verifies them itself.
- **A doubt goes under "doubts"**, never into a reference.

## Known pitfalls

- **PubMed (eutils) may not answer from the machine**: everything goes through the DOI and
  Crossref; do not promise a PMID.
- **Crossref returns 500 errors and transient delays**: some "not found" DOIs on the first pass
  resolved on retry. The script retries 5 times; one still not found after that is checked by hand,
  it is not declared false.
- **A Crossref year may be the print year, another the online year**: compare against all three
  dates.
- **The agents' rewordings are right in substance, not in voice**: reread them before proposing
  them, shorten, keep the register of the text (a sentence in the conditional everywhere weakens the
  text without making it truer).
- **A quotation from a classic is verified by its passage, not reread second-hand**: write it
  within the limits of the table.
- **Correct a note without renumbering** when datasets or pages carry the call numbers: reuse an
  orphaned note slot rather than shifting.
