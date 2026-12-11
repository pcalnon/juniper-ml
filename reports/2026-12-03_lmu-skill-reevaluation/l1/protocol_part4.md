# Line L1, part 4 -- how part 4 applies the pre-registration's v1.2 (written before any grade, build or screening change)

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L1, part 4)
**Author**: Paul Calnon
**Created**: 2026-12-10 (UTC), written before part 4 changed any grade, mapping, build rule, fetch tool or screening
decision and before any part-4 search or fetch; its sha256 and UTC are recorded in `tmp/reeval/l1/LOG.md`
**Status**: fixed before part 4's work; a choice made after it, or after seeing what a choice moves, is labeled post
hoc in `additions_part4.json` and in the literature review note
**Binds**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.2, sha256
`0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7` (PR-0.7 (18) and (21), PR-2.2, PR-2.3, PR-5.1 to
PR-5.6), which carries the Overtoad's rulings of 2026-12-08T04:30:09Z: R1 to R12, each adopted as its candidate A, and
PR-5.6's stopping rule scoped (`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; the candidate
texts in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`). `protocol.md`
(part 1) and `protocol_part3.md` (part 3, rules P3-1 to P3-9) stay in force where v1.2 did not change them; both are
unchanged. This file only turns what v1.2 adds to v1.1 into decision rules a second reader can apply to the same entry
and get the same result; where it seems to differ from v1.2, v1.2 governs.

Rule identifiers (P4-1 to P4-8) are cited by `additions_part4.json`, the build and the note. The catalog as part 3's
result review left it binds (the ruling of 2026-12-08T04:30:09Z that confirmed R7 to R10); part 3's counts as delivered
and as edited stay records.

## P4-1 R4: PR-2.2's tie-break among a source's effects at (h, kind)

- **Standing, as the build tells effects apart.** Part 3's build chooses a source's one effect per (h, kind) in
  `counted_effect` (`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`) by this order: a value PR-2.3 maps (`map_effect`
  returns `mapped`), then an (O1) lower bound (`bound: lower`), then an unmapped effect; within those, a headline
  (`headline: true`) before an effect that is not one; then the nearest setting class (`class_at`); then catalog order.
  Two effects have **the same standing** when they agree on the first two: both values (or both (O1) bounds, or both
  unmapped), and both headlines or both not headlines. A median over a source's specifications (`median_of_specs: true`)
  is not a headline and stands with the source's other effects that are not headlines. The build tells no population
  kind from fitted kind (`map_effect` marks every mapped value FITTED), so kind separates no standing.
- **The rule.** Among the candidates of the same standing and the same class at grid horizon h, the effect with the
  smallest r = max(H/h, h/H) counts, H its own horizon in sessions; where r ties, the effect listed first in the entry's
  `effects` list counts. The order is: standing, class, r, catalog order. Nothing else changes: an effect of a better
  standing still counts at a farther class, and the effect is chosen before its unit's screen is read (P3-1).
- **H**: the effect's `horizon_sessions`, recorded at cataloging by `protocol.md` section 1's table: a session or
  trading day 1, a week 5, a month 21, a quarter 63, a year 252, a stated number of trading days as that number (22
  trading days is 22), a calendar span at those rates (30 days a month, 21; 91 days a quarter, 63). New entries are
  recorded the same way.
- **Where it applies**: PR-2.2's pools (determinability), PR-5.4's rows and the effect tables' "counts" column. The
  build gains a function for it; part 3's `counted_effect` is kept for part 2's records and for part 3's as-edited
  counts, which the build reproduces beside v1.2's.

## P4-2 R5 and R9: a median over a source's specifications

- **R5**: the median is taken over the specifications' R2 values, each mapped by PR-2.3 first, with its sign (for an
  even count, the mean of the middle two R2 values).
- **Per statistic**: an R2 against the historical mean as reported maps to itself, so the recorded median stands; an
  R2 computed under ruling (h) or R3 is computed per specification first (P3-3 already did so for (h)); an R2 against a
  zero forecast is, per specification, an (O1) bound or unmapped (P3-4 as R12 words it), unchanged; a correlation-type
  statistic (a Pearson or rank IC, a mean of per-date ICs, a hit rate with or without its constant forecast's p0) is
  mapped per specification with its sign. With an odd count the two orders select the same specification (each of
  PR-2.3's mappings increases with its statistic), so the value stands; with an even count they differ, and the build
  reads each specification's statistic from the effect's `median_order_review3.specifications` or, for a part-4 entry,
  its `r5_specifications` ([{"spec", "value"}], with a locator). An even-count median of a correlation-type statistic
  without its per-specification values stops the build. A median any of whose specifications PR-2.3 does not map is not
  a value, as in part 3.
- **The catalog entries R5 changes**, in the catalog as part 3's review left it (its `median_order_review3` field and a
  scan of every effect with `median_of_specs: true`, which the build repeats and prints): `upa-median2-ic-d` (two
  registered daily rank ICs), `bl-median6-hr-d` (six hit rates against p0) and `pal-med4-hitp0-1d` (four hit rates
  against p0). Every other median effect is an R2 against the historical mean, computed per specification, unmapped,
  or of an odd count (`we-acc-median-w`, nine models).
- **R9**: a source that registers several primary hypotheses and names none as its headline counts the median over
  them, its registered hypotheses being the specifications the median is taken over (R1 and R5 apply to them); a
  hypothesis it later reports as replicated is not thereby its headline. P3-2's "a primary specification fixed before
  its test" covers a single named specification, never one chosen from a registered set; v1.2 governs. Part 3's review
  applied R9 to `upa-median2-ic-d`; part 4 applies it to new entries.

## P4-3 R3: an R2 against the historical mean from two R2 values against a common benchmark

- A VALUE, labeled computed (`computed_from_reported: true`, `computed_rule: "R3"`), only where the source reports, on
  the same rows (the same assets, dates and horizon), the out-of-sample R2 of the model, a, and of the historical-mean
  forecast, b, both against one common benchmark (for example a zero forecast). Then MSE_model / MSE_mean =
  (1 - a) / (1 - b), and the R2 against the historical mean is 1 - (1 - a) / (1 - b) = (a - b) / (1 - b), computed by the
  build in both forms, which must agree to 1e-12. The entry records `r3_arithmetic` {"benchmark", "model_r2",
  "mean_r2", "rows" (why the same rows), "locator"} and the range the printed inputs' rounding allows.
- Not where the two R2 values are against different benchmarks or come from different rows, nor where b is 1 or more.
- Where the source prints the model's and the historical mean's MSE, RMSE or SSE, P3-3 (ruling (h)) applies instead.
  A median over specifications computed by R3 is computed per specification first (P4-2).

## P4-4 R1, R2, R6 to R12 for a source new in part 4

Each is the decision rule part 4 applies to a new entry, with the part-3 rule it matches; where v1.2's words differ from
P3-n, v1.2 governs. The catalog's existing entries keep the grades part 3's review gave them.

- **R1** (matches P3-1's S2 bullet for a median): the S2 of a unit whose counted effect is a median over specifications
  is the worst grade (FAIL over UNCLEAR over PASS) among every specification the median is taken over.
- **R2** (P3-1's S1 and P3-5; v1.2 adds the per-forecast reading): S1 grades how a specification's architecture,
  hyperparameters, variables and seeds were chosen (P3-1); a model's or a paper's later release date alone is no S1
  failure. For a pretrained model re-trained or re-issued at dates inside the evaluation period, S2 reads each forecast:
  PASS only where every forecast's model state has a stated training cut-off or release before that forecast's target
  window begins; FAIL where some forecast's state was trained on data from its own target window or later; UNCLEAR where
  the states' cut-offs are not stated. A pretrained model fixed before the evaluation period: P3-5 as written.
- **R6** (new; P3-5 did not name it): a sentiment lexicon, dictionary or other scoring rule built by others from text
  (a pretrained text classifier included) is a pretrained model under ruling (i): S2 PASS only if it was published, or
  its corpus ends, before the evaluation period begins (before each forecast's target window, by R2, if it was re-issued
  inside the period); FAIL if its corpus or construction is stated to reach into that period; UNCLEAR if neither is
  stated. A lexicon the source builds itself from its own training data only is an ordinary fitted input (P3-1).
- **R7** (P3-1's S2, made stricter): an input is shown available at forecast time only when (i) its time stamp (its
  publication, release or observation time) precedes the forecast time, and (ii) any estimate it depends on (a
  principal component, a fitted conditional variance, a rolling beta, a filter or a factor loading) uses only data dated
  before the forecast date. A stated one-period lag alone (x at t - 1 predicting the return at t) shows neither. A
  stated publication-lag rule shows (i) only where it says the value was public by the forecast time. Not shown:
  UNCLEAR. Where P3-1's text reads PASS for "a stated lag rule", v1.2 governs: the rule must show (i), and (ii) where an
  estimate is involved.
- **R8** (P3-1's S3 by `protocol.md`'s definitions, made precise): individual stocks a source names or lists without a
  stated ex-ante selection rule, listed (alive) at its writing and evaluated over an earlier period, are survivors used
  back in time: FAIL. A set drawn from a stated source (an index, a database, an exchange) without a stated selection
  rule, its members not named: UNCLEAR. Point-in-time constituents, or delisted stocks included: PASS (`protocol.md`).
- **R9**: P4-2.
- **R10**: P4-6.
- **R11** (matches P3-2's "neither shown" case): a headline that is the best of the reported specifications on the
  evaluation results is widened by Bonferroni over P3-2's k unless the source shows, with an excerpt, that it was fixed
  before its test; P3-2's other cases unchanged.
- **R12** (P3-4, made stricter): an R2 against a zero forecast is an (O1) lower bound only where the source reports, in
  words or numbers with an excerpt, that the historical mean is the worse benchmark on the rows of the counted effect:
  the same assets, dates and horizon, or a statement that names a set of rows including them ("in every subsample and
  for every method"). A statement about another sample, or a reason given for using a zero benchmark (that the
  historical mean is noisy, say), does not cover them: the effect stays unmapped (`o1_lower_bound: false`, with the
  reason).
- **(g), (h), (i), (k2), (l), (m), (O1)**: P3-2 to P3-7 as written, read with the rules above.

## P4-5 PR-5.6's stopping rule, as v1.2 scopes it

- **(a) Bearing on E5 or PES**, decided by ONE build function (`bears_on_e5_or_pes`, new) for every cataloged source,
  re-derived for every source rounds 1 to 3 added and for every part-4 addition; part 3's `eligibility.bears_on_e5`
  flag is kept beside as a record. In order:
  1. a Q6 parameter source (`q6_check`) is outside the review and not counted;
  2. a review or survey (`discovery_only`) does not bear (PR-5.6: it never counts);
  3. a source bears when it has an equity return effect record: an effect whose kinds include own-ticker,
     cross-sectional or market-wide, whose `universe_type` is an equity type (`us_large_cap_stocks`, `us_all_stocks`,
     `dev_large_cap_stocks`, `other_stocks`, `us_index`, `index`, `portfolio`) and whose own horizon H satisfies
     1/4 <= H <= 252 sessions (within a factor 4 of a grid horizon: from a quarter of h 1 to four times h 63), whether or
     not PR-2.3 maps it and whatever its screen;
  4. otherwise its `oos_equity_return` record decides ({"value": true or false, "horizons_sessions": [H, ...],
     "basis": the claim id(s) or the reason}; a new field of part-4 entries; for an entry cataloged before part 4, P4-A's
     record in `tmp/reeval/l1/part4/oos_equity_return.json`, read by the build): it bears when value is true and some H
     lies in [1/4, 252]. Value true: the source itself evaluates out of sample (a held-out period, walk-forward, rolling
     or expanding re-estimation) forecasts of an equity return target: a stock's, a portfolio's or an index's (an index
     future's or index fund's included) return, excess return, direction, rank, or price at a future date (a price
     forecast of an asset whose current price is known is a forecast of its return: part 4's reading, the conservative
     one for the rule), whatever its statistic. Value false: no own out-of-sample evaluation (theory, simulation only,
     in-sample only, a tally of others' results), a target that is not an equity return (volatility, volume, a risk
     measure, a correlation, a fundamental, another asset class), or every horizon outside [1/4, 252] sessions. An
     intraday horizon converts at the market's regular session (390 minutes in the US, so a quarter session is 97.5
     minutes);
  5. a source that 3 does not decide and that has no `oos_equity_return` record stops the build.
- **(b) A round and its seeds**: P3-8 as written. A part-4 query that completes a round's seeds (a keyword-filtered
  forward set paged to its end inside its logged filter, a seed not yet run, a backward set's missing references under
  P4-7) belongs to that round; a record belongs to the round of the earliest round query, by logged UTC, that returned
  it. A source cataloged from round n's records is round n's addition and a seed of round n + 1, so a part-4 addition to
  round 1, 2 or 3 adds seeds to the next round, which stays incomplete until they are run. Round 4 snowballs backward
  and forward from round 3's additions (part 3's and part 4's). Database searches are not rounds; their additions seed
  the next round run after them.
- **(c) Complete**: every candidate of every seed of the round screened at title level, every record kept at title
  level assessed in full text (cataloged, or excluded with an FT code) or logged not retrievable with its routes, and no
  record budget-coded or kept and never sought. A backward set's candidates are every reference OpenAlex lists for the
  seed, checked under P4-7; a forward set's are every citer its query reports (OpenAlex's count at the query's time).
  **Complete within its stated keyword filters**: the same test, with each keyword-filtered forward set's candidates
  taken to be the citers matching the filter its logged query states, every one screened at title level (every page: a
  first page or a most-cited subset does not suffice) and the citers outside the filter left unscreened and counted. A
  forward set not paged to its end, or a backward set failing P4-7, leaves its round incomplete.
- **(d) Reviews and surveys** never count toward the rule, whether cataloged or coded D-REVIEW at title level and
  whatever another screen coded the same record; a record coded D-REVIEW at title level is not kept for full text, so it
  leaves its round's completeness unchanged; they are counted per round beside the rule.
- **(e) Budget codes**: part 4 assigns no E-PRIORITY or E-BUDGET code; a record it cannot reach stays kept and never
  sought. A round holding any E-PRIORITY or E-BUDGET code, or any kept record never sought, is incomplete.
- **(f) Met** only by two consecutive rounds, each complete or complete within its stated keyword filters, that add no
  eligible source bearing on E5 or PES by (a): an eligible addition is a source cataloged under PR-5.1 (any RQ) from the
  round's records; reviews never count (d). A budget stop is a budget stop.
- **(g) A record kept in two rounds** (the result review's C3-12): each record is counted once, in the round of the
  earliest round query that returned it (after the build's duplicate detection and key aliases); a record returned only
  by database searches is counted under them. The rounds' kept-never-sought counts plus the database searches' then sum
  to the deduplicated global count, which the build checks.
- **(h) The summary** states per round, with (a)'s flag: queries; kept records; kept and never sought; budget-coded;
  each keyword-filtered forward set's citers matching its filter and screened, and the in-filter unscreened count
  (matching less screened, the set's pages deduplicated; the result review's C3-6); citers outside the filters; the
  eligible additions, those bearing on E5 or PES, reviews apart; and completeness (yes, within its filters, or no with
  why).

## P4-6 R10: admitted routes and what each entry records

- **Admitted**: the publisher (open access), arXiv, a working-paper series, an institutional or open repository, an
  author's own page, and (R10) any location OpenAlex or RePEc lists for the work, even when it reposts a publisher's
  PDF. **Not admitted**: SSRN, a login, a challenge page, a TLS-verification bypass, a paywall workaround, a shadow
  library, an e-mail parameter, and any host that is none of the above (the report is logged not retrieved).
- **Recorded with every part-4 entry**: `provenance_v12`, the successor of part 3's `provenance_review3`:
  {"fetched_url", "serving_host", "host_owner" (as the host names itself, or "none named"), "route" (publisher,
  publisher open access, arXiv, working-paper series, repository, OpenAlex-listed location, RePEc-listed location or
  author's own page), "listed_by" (the saved OpenAlex record, the RePEc page or the author page's URL), "download_stamp"
  (the stamp's text as printed, at most 50 words, or "none seen"), "basis"}. Entries cataloged before part 4 keep
  `provenance_review3`.

## P4-7 Step 1: a backward set must not drop references silently

- `refs` reads the seed's `referenced_works` from OpenAlex, looks them up in batches of 50, and compares: every
  requested id the batches did not return is fetched singly (`/works/<id>`, following OpenAlex's redirect for a merged
  work), its outcome logged per id in the query's log entry (`refs_completeness`: returned under the same or a merged
  id, or the HTTP status), and every record returned singly joins the hit list that `screen` decides. The old batch
  function stays (it is not replaced); `refs` calls the new one.
- A backward set passes the check when every requested id was returned (in a batch or singly) or logged with its
  single-fetch outcome; an id OpenAlex cannot return singly is listed per round as unresolvable (no record to screen),
  and its round's completeness is stated with it.
- The backward sets part 3 ran through the old path are re-checked from their logs (the saved `referenced_works`
  against the logged hits); their missing ids are fetched singly under new query tags in the original set's round, and
  screened.

## P4-8 Other choices fixed here

- **Order of work** (the brief): sources that can bear on E5 or PES first (equity return effects in classes 0 to 3,
  above all class 0 or 1 at h 1 to 10, and comprehensive comparisons for the market-wide kind), then the other RQs;
  coverage reported for every RQ. A title-level triage by this order decides only the order of full-text assessment,
  never an exclusion: a kept record not reached stays kept and never sought.
- **Screening codes** as part 3's (`tmp/reeval/l1/part3/CONVENTIONS_P3.txt`), D-REVIEW for a review or survey; never
  E-PRIORITY or E-BUDGET. Re-screening part 1's E-PRIORITY records uses an overlay, as part 3's did.
- **New entries** are graded under P3-1 to P3-7 as P4-4 amends them, in the field `screen_v11` (its name kept; its
  grades read under v1.2), with `authors` (P3-6), `oos_equity_return` (P4-5 (a)), `provenance_v12` (P4-6) and
  "part": 4.
- **The build**: v1.2's reading is THE reading (R4 and R5 choose the counted effect and its value; R3 where an entry
  needs it). Part 3's as-edited reading (catalog order; the median of a statistic, then mapped) is kept beside as a
  record and compared cell by cell on part 3's catalog; what part 4's additions move is reported apart.
- **Counts only**: no median across sources, no PES value, no comparison with any SESOI or m_u, no E5 verdict. The
  values a PES median would take are listed per cell, never their median.
- **Records**: every change to an existing catalog entry is listed in its `part4_edits` ({by, utc, change, ruling,
  rule}) and in `additions_part4.json`; any made after a trial build had been read is labeled post hoc with its time.
