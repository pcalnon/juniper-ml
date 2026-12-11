# Line L1, part 3 -- how part 3 applies the pre-registration's v1.1 (written before any grade changes)

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L1, part 3)
**Author**: Paul Calnon
**Created**: 2026-12-07 (UTC), written before part 3 changed any grade, mapping, author group or screening code, and
before any part-3 search, fetch or screening decision; its sha256 and UTC are recorded in `tmp/reeval/l1/LOG.md`
**Status**: fixed before part 3's regrade; a choice made after it, or after seeing what a choice moves, is labeled post
hoc in `regrade_part3.json` and in the literature review note
**Binds**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.1, sha256
`705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d` (PR-2.2, PR-2.3, PR-5.1 to PR-5.6, PR-0.7 (18)),
which carries the Overtoad's rulings of 2026-12-04 and 2026-12-05T10:01:10Z
(`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`). `protocol.md` (part 1, unchanged) stays in
force where v1.1 did not change it. This file only turns v1.1's rulings into decision rules a second reader can apply
to the same catalog entry and get the same grade; where it seems to differ from v1.1, v1.1 governs.

Rule identifiers (P3-1 to P3-9) are cited by the regrade record and the note.

## P3-1 The screen's grading unit (ruling (k2); v1.1's PR-5.2)

- **Unit.** Every catalog source that reports a return or volatility effect, skill or a null is screened per *unit*. A
  unit is one counted specification and the claim its effect rests on. Every effect record of a source belongs to
  exactly one unit; effects of one specification share a unit (for example its monthly and quarterly R2). A source
  with no effect record (it reports skill or a null that the catalog keeps only as claims) has one unit, the claim the
  synthesis cites for its skill or null.
- **S1, per unit**, on the claim the counted effect rests on. PASS: the specification's evaluation period follows its
  estimation and selection period (walk-forward, expanding or rolling re-estimation, or a held-out period), and its
  hyperparameters, variables, architecture and seeds were chosen without the evaluation period (a validation split, a
  stated grid on earlier data, or fixed in advance). FAIL: any of these chosen on the reported evaluation period,
  including reporting only the best of several runs or initializations of the specification on it. UNCLEAR: not
  stated. The source's choice of which of several fully reported specifications to call its headline is NOT an S1
  failure of that specification's statistic: it is P3-2's matter (PR-2.2's widening).
- **S2, per unit**, on the inputs of the counted specification only. PASS: every input of that specification was
  available at forecast time (prices and returns up to t; accounting data with a stated publication lag or a stated
  lag rule; option, analyst or text data stamped before t). FAIL: a stated input not available at forecast time.
  UNCLEAR: an input whose availability date is not stated (accounting series without a stated lag, as part 1 graded
  Campbell and Thompson). For a median over specifications (PR-2.2's "median over its reported specifications"), the
  counted specification is the set of specifications the median is taken over: S2 is the worst grade among them
  (FAIL over UNCLEAR over PASS). A pretrained model's training data are inputs (P3-5).
- **S3 and S4, once per source**: S3 the universe of the evaluated data (protocol.md's definitions), S4 the number of
  specifications tried, reported or bounded, across the source.
- **S5, per unit**, on the claim the counted effect rests on: NOT APPLICABLE when the counted effect is a statistical
  claim (an R2, IC, hit rate, accuracy or loss), whatever the source's separate economic claims; graded by protocol.md
  (PASS with costs, FAIL before costs only) when the counted effect itself is an economic claim (a portfolio return,
  Sharpe ratio or utility gain).
- **Result, per unit**: PASS when its five grades (S1, S2, S5 of the unit; S3, S4 of the source) have no FAIL and at
  most one UNCLEAR, and S1 and S2 are PASS; otherwise FAIL. An effect is eligible only through its own unit's result.
- **Counted effect first, screen second.** PR-2.2's one effect per source per (h, kind) is chosen BEFORE its unit's
  result is read (the build's order: a value mapped by PR-2.3, then a (O1) bound, then the headline, then the nearest
  class, then catalog order). If that effect's unit fails, the source contributes no eligible effect at (h, kind): a
  passing non-counted effect of the same source is never substituted (that would select on the screen).
- **Records.** Part 2's per-source grades move to the entry's `screen_part2_per_source` (superseded); its per-claim
  grades stay in `screen_per_claim` (a record). v1.1's grades are `screen_v11` (P3-1's units, with S3 and S4 once).
  Both earlier readings' counts are kept beside v1.1's, labeled as records. Every graded source is re-examined, not
  only those whose part-2 grades differ between the readings; each grade gives its reason, and an excerpt where the
  source states it.

## P3-2 Which headlines PR-2.2 widens (ruling (g)), and k

- **Chosen after the evaluation results were seen** (widened): the source names the headline by its performance on
  the evaluation period among several specifications whose evaluation results it reports ("the best performing",
  "achieves the highest", a ranking by out-of-sample results), or carries only the best-performing one forward to its
  later sections, or the headline is the maximum over its reported specifications on the evaluation period; in each
  case unless the source shows it fixed before the test (next item).
- **A primary specification fixed before its test** (not widened): the source states, with an excerpt, that the
  specification was fixed before the evaluation: pre-registration, a stated primary analysis, selection on validation
  data before the test, or the method the paper proposes, introduced as its method in its design section before any
  result and not described as the best among alternatives on the evaluation results.
- **Neither shown**: widened when the headline is also the best of the reported specifications on the evaluation
  period (the winner's curse PR-2.2 guards against is present whatever the intent); not widened when it is not the best
  of them. The basis is recorded per headline.
- **k**: the number of specifications whose evaluation results the source reports, for that (h, kind), among which the
  headline was chosen; where S4 states or bounds a larger number tried, that number. A median over specifications is
  not a headline and is never widened.
- The widening enters only PR-5.4's REFUTED condition (and the counts that report it: classes 0 and 1); it is
  recorded for every counted headline of every class.

## P3-3 An R2 computed from reported losses (ruling (h); v1.1's PR-2.3)

- Mapped as a VALUE only where the source reports, for the model and for the historical mean on the SAME rows (the
  same assets, dates and horizon), their mean squared errors, their root mean squared errors or their sums of squared
  errors over the same n: R2 = 1 - MSE_model / MSE_mean (with RMSE, 1 - (RMSE_model / RMSE_mean)^2). Not where the
  losses come from different rows, where the benchmark is a zero forecast or another model, or where the loss is not
  squared (MAE, a hit rate).
- **The arithmetic** is written in the entry (the printed inputs, their locator, the formula) and computed twice by
  the build: the ratio form, and (MSE_mean - MSE_model) / MSE_mean; the two must agree to 1e-12. The R2 range the
  printed inputs' rounding allows is recorded beside the value. A median over specifications is taken over the
  specifications' computed R2 values.
- Every entry is re-examined for such losses, not only the two part 2 computed (Mandal; Welch and Goyal).

## P3-4 An R2 against a zero forecast (ruling (O1); v1.1's PR-2.3)

- A LOWER BOUND on the R2 against the historical mean, of fitted kind, only where the source reports (in words or
  numbers, with an excerpt) that the historical mean has the larger squared error, or the lower R2, than the zero
  forecast on the same rows as the effect's R2. A statement about a different or broader sample does not cover a
  subsample's effect unless it says it covers every subsample or method; otherwise that effect stays unmapped (its
  reason recorded).
- A bound is never a value: it never enters PES's median or a condition on an upper bound. It is counted APART from
  values: per grid horizon, the (O1) bounds in classes 0 or 1, their independent author groups, how many carry a bound
  of the same statistic, and how many of those have a one-sided 95% lower bound above 0 (unwidened and widened).

## P3-5 A pretrained model's training data (ruling (i); v1.1's PR-5.2, S2)

- Applies to any specification that uses a model pretrained by others (a language model, a time-series foundation
  model, a pretrained encoder or embedding): its training data are inputs of the counted specification.
- PASS: a stated training-data cut-off before the evaluation period begins, or a model release date before it, in the
  cataloged source or in a raw-fetched source the catalog holds (the model's own paper), with an excerpt or locator.
- FAIL: a stated cut-off, or a stated training-data span, at or after the evaluation period's first date (the
  training data reach into it).
- UNCLEAR: neither stated (the cut-off undisclosed), for example a model released after the evaluation period began
  whose cut-off no fetched source states.
- Fine-tuning data are inputs like any other (P3-1's S2). The same rule grades every pretrained model, wherever part 2
  graded it (under S1, S2 or not at all).

## P3-6 Author identity (ruling (l); v1.1's PR-5.3)

- **Recorded** for every source with an effect record (counted, bound or not mapped) and every source that enters a
  determinability or PR-5.4 pool: each author's full given and family name, from the fetched source's own first page;
  where it prints initials only, from Crossref's author record for its identifier, then OpenAlex's authorship record.
  ORCID: printed in the source (basis "paper"), else Crossref's author record (basis "crossref", noting whether it is
  authenticated), else OpenAlex's authorship record (basis "openalex"); "none found" otherwise.
- **Same person** when the ORCIDs are equal. **Different persons** when both carry ORCIDs and they differ. Otherwise
  the same person when the full names agree after folding case and diacritics, a middle name or initial present in
  only one being ignored.
- **Ambiguous** (only initials resolvable, or the registries disagree): the conservative choice, the same person as
  every author with the same family name and compatible initials, so that fewer groups are independent. Each ambiguous
  case is listed.
- Independence is PR-5.3's: the connected components of "shares an author" under this identity.

## P3-7 Reviews and surveys (ruling (m); v1.1's PR-5.1)

- **Recognized** by the source's own description (a review, survey, overview, systematic or literature review, meta-
  analysis of published studies, tutorial or primer), or by its body: a synthesis or tally of other studies' results
  with no out-of-sample evaluation of its own on data. A study that evaluates models on its own data is not a review,
  whatever its title. At title level: a title that says review, survey, overview, literature or systematic review,
  "state of the art", "advances in" or tutorial, unless the rest of the title names an own evaluation.
- **Coded discovery only at every stage**: at title level `D-REVIEW` (admitted, neither kept for full text as a source
  nor excluded on merit); in full text `FT-REVIEW` (replacing an FT-TOPIC or other code given to a review); in the
  catalog `discovery_only: true` (no effect counted, no screen counted toward any pool; its claims cited only as what
  the review reports). Part 2's title-level E-TYPE codes on reviews and its four full-text FT-TOPIC codes on reviews
  are re-coded so, by an overlay the build reads (`tmp/reeval/l1/part3/rescreen.jsonl`), the original decisions kept.
- **Discovery use**: a review bearing on E5 or PES may seed backward snowballing; the reviews used are named.

## P3-8 The stopping rule's accounting (PR-5.6)

- **Round** (Wohlin): round n+1 snowballs backward (references) and forward (citers) from round n's included sources
  (those cataloged from round n's records), plus any root the plan names that no earlier round reached, which joins the
  round in which it is first run. Round 1 is part 1's `sb1_*` queries; round 2 is part 2's `sb2_*` queries and part 3's
  completion of them; round 3 starts from round 2's 12 additions and part 2's other new entries (the sources its other
  processes cataloged), and takes part 3's other additions as they land. A record belongs to the round of the query
  that first found it. Database searches (`rq*`, `p2c_*`, `p2b*`) are not rounds; their additions seed the next round.
- **Complete**: every candidate of every seed (every reference, every citer) screened at title level, and every record
  kept at title level assessed in full text (cataloged, or excluded with an FT code) or logged as not retrievable with
  the routes tried. A record coded E-PRIORITY, or kept and never sought, makes its round incomplete. E-PRIORITY is a
  budget code, never a merit exclusion.
- **Keyword-filtered forward sets** are counted with the filter, the citers matching it, the citers screened, and all
  citers; a round whose forward sets are filtered is at most "complete within its filters", always said so. The rule
  is never reported as met on a round that is incomplete; a statement resting on rounds complete only within filters
  says "within filters".
- **Eligible source, for the rule**: a report cataloged under PR-5.1 for any RQ, a review or survey included (admitted
  under its type, marked discovery only), with whether it bears on E5 or PES recorded beside it; the count without
  reviews is given beside. Records coded `D-REVIEW` at title level and not cataloged need no full-text assessment for
  their round's completeness, are not counted as additions in the rule's count, and are counted per round beside it
  (the rule's state is also stated counting them, the conservative bound).
- **Met** only when two consecutive complete rounds add no eligible source. A budget stop is a budget stop.

## P3-9 Other choices fixed here

- Setting classes, kinds, the mappings' forms and the claim discipline are protocol.md's and v1.1's, unchanged.
- New sources found by part 3 are graded under P3-1 to P3-7 directly (`screen_v11`, `authors`), never per source.
- Volatility effects are screened the same way and never enter PES or E5 counts.
- Every grade, mapping, group or code part 3 changes is listed in `regrade_part3.json` with the ruling and the P3 rule
  that changed it, part 2's value beside; every changed catalog entry carries a `part3_edits` list.
- Counts only: no median of mapped effects, no PES value, no comparison with any SESOI or m_u, and no E5 verdict.
