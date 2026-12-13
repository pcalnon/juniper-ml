# Line L1, part 5 -- how part 5 applies the pre-registration's v1.3 (written before any grade, build or screening change)

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L1, part 5)
**Author**: Paul Calnon
**Created**: 2026-12-11 (UTC), written before part 5 changed any grade, mapping, build rule, fetch tool or screening
decision and before any part-5 search or fetch; its sha256 and UTC are recorded in `tmp/reeval/l1/LOG.md`
**Status**: fixed before part 5's work; a choice made after it, or after seeing what a choice moves, is labeled post
hoc in `additions_part5.json` and in the literature review note
**Binds**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.3, sha256
`05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b` (PR-0.7 (18), (21) and (22), PR-2.2, PR-2.3, PR-5.1
to PR-5.6), which carries the Overtoad's rulings of 2026-12-10T22:53:54Z: Q1 and Q2 adopted as their candidate A, Q3 to
Q6 confirmed, S1 to S10 adopted as recommended, and line L1's next step, "Bounded part 5, then L5"
(`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`; the candidate texts in
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` and, for S1 to S10,
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/proposed_prereg_note_part4.txt`).
`protocol.md` (part 1), `protocol_part3.md` (P3-1 to P3-9) and `protocol_part4.md` (P4-1 to P4-8) stay in force where
v1.3 did not change them; all three are unchanged. This file only turns what v1.3 adds to v1.2 into decision rules a
second reader can apply to the same entry and get the same result; where it seems to differ from v1.3, v1.3 governs.

Rule identifiers (P5-1 to P5-8) are cited by `additions_part5.json`, the build and the note. The catalog as part 4's
result review edited it binds (the ruling of 2026-12-10T22:53:54Z that confirmed Q3 to Q6); part 4's counts as
delivered (`determinability.json`, `review4_counts_both_ways`) and as edited stay records. Part 5 is the one bounded
part the ruling allows before L5's pre-registration (v1.3 PR-0.7 (22), PR-5.6's last bullet): what it does not reach is
reported as the limit of the coverage (P5-7), and L5's pre-registration proceeds whatever the stopping rule's state.

## P5-1 Q1 to Q6 for a source new in part 5

The catalog's existing entries keep the grades and codes part 4's result review gave them (Q3 to Q6 confirmed them).
For a NEW entry, each fork applies:

- **Q1, a mixed cross-section's class** (PR-2.2): a statistic computed over a cross-section that mixes individual stocks
  with portfolios, funds (ETFs included) or indexes takes the farthest class any member would take. In the build's terms
  (`class_at`, `util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`), such an effect is coded `universe_type: "portfolio"`
  (class 2 within a factor 2 of h, class 3 within a factor 4), with `universe_note` naming the mix and "(Q1)". Class 0
  or 1 (`us_large_cap_stocks`, `us_all_stocks`, `dev_large_cap_stocks`) is coded only where the source shows every
  member of the cross-section to be an individual stock of that class's universe; a cross-section whose members the
  source does not state is not shown to be individual stocks, and is coded by what the source does state (P5-2, S8).
- **Q2, a hit rate's p0** (PR-2.3): a hit rate is mapped as `hit_rate_with_p0` only with p0 = the hit rate, on the
  evaluation rows, of the constant a no-skill model fitted to the training data forecasts: the training mean's sign
  for a return target, the training majority class for a direction target. The entry records `p0`, `p0_basis` (which
  constant and why, with the training data's mean sign or majority class as the source shows it) and the excerpt. A
  printed share of the evaluation rows in that class is its hit rate. Where the source shows neither the training
  data's mean sign or majority class nor the evaluation rows' class shares, the hit rate is not mapped
  (`other_unmapped`, `unmapped_reason` "p0 not derivable (Q2)"), unless the source demeaned the target
  (`hit_rate_zero_mean`). Part 4's review's reading for Zhang's CSI 300 effect (its train-mean constant forecast) is
  the rule's case.
- **Q3, a headline at every horizon; the same standing** (PR-2.2 with R4): a source's headline specification is
  flagged `headline: true` on its effect at every horizon the source reports for it. R4's same standing compares a
  value with a value, an (O1) bound with a bound and a headline with a headline, whatever their kind (fitted or
  population). The build's standing (P4-1: mapped value, (O1) bound or unmapped; headline or not; kind separates
  nothing) is already this; P4-1 is confirmed.
- **Q4, R5's scope** (PR-2.2): a median over an even number of specifications of a statistic PR-2.3 does not map to
  itself (a Pearson or rank IC, a mean of per-date ICs, a hit rate) records each specification's printed value in
  `r5_specifications` [{"spec", "value"}] with `table_cells` verbatim; an odd count, or an R2 against the historical
  mean, needs only the median's value. P4-2 is confirmed (an even-count median without its values stops the build).
- **Q5, R7's revised values and sample-wide filters** (PR-5.2's S2): an input whose value is a revised (current-vintage)
  value is shown available at forecast time only where the source shows the vintage used; otherwise its S2 is UNCLEAR.
  A filter, screen or normalization (min-max or z-score scaling, a winsorization bound, a universe screen on a
  sample-wide statistic) estimated over the sample is an estimate the input depends on: S2 FAIL where the source shows it
  estimated on data that include the evaluation period (for example scaling applied to the whole series before the
  split), UNCLEAR where it does not show over which rows it was estimated, PASS only where it uses data before each
  forecast date; the one exception is an affine rescaling that a regression with an intercept leaves without effect on
  its forecasts (a linear regression's forecasts, not a neural network's or a tree's). The other R7 bullets stand as P4-4
  words them.
- **Q6, class 1's broad universe** (PR-2.2): `us_all_stocks` is coded only for the broad universe itself (all listed US
  stocks, CRSP's universe, or a broad index's full membership over time, point in time); `us_large_cap_stocks` only for
  a large-capitalization index's full membership over time (S&P 500 constituents point in time, or delistings included)
  or the large-capitalization segment of the broad universe. A chosen subset (stocks with complete histories, the
  survivors listed today, a vendor's ranked list, a fixed sample of named stocks) is `other_stocks` (individual stocks of
  any universe: class 2 within a factor 4). A subset chosen on later data (complete histories over the sample, survivors)
  is also graded by S3 under R8 (FAIL for named survivors used back in time, UNCLEAR for an unnamed set drawn from a
  stated source without a stated rule). Step 1 applies Q6 to the catalog's entries coded `us_all_stocks` (P5-3).

## P5-2 S1 to S10 (PR-5.1 and PR-5.6), as the build and the forks apply them

- **S1** (PR-5.1; replaces part 4's open reading p4-i): a rule fixed before the evaluation data, with no parameter
  estimated or chosen on them, evaluated on them, is an out-of-sample evaluation. A fork reads a source as out of sample
  under S1 when the rule's form and every parameter are stated as fixed before the evaluation data (a published rule
  with its published parameters, a convention such as a calendar effect or standard settings, or parameters estimated
  on earlier data), and nothing is estimated, tuned or chosen on the evaluation data. A grid of fixed rules evaluated on
  the same data is out of sample for each member reported; a member selected from the grid by its evaluation results is
  a headline chosen after the results were seen (PR-2.2, R11: widened by Bonferroni over the grid's size) and its S1 is
  graded on how it was chosen (P3-1: a choice made on the evaluation period is tuning on it, FAIL). A rule with a
  parameter estimated on the evaluation sample itself (an in-sample regression, a fitted threshold) stays FT-NOOOS. P4-5
  (a) 4's list of designs (held out, walk-forward, rolling, expanding) gains the fixed rule.
- **S2** (PR-5.6; replaces p4-j): a horizon the source never states is not shown within a factor 4 of a grid horizon.
  Such a source is cataloged with its claims (each with an excerpt), no effect record, and `oos_equity_return` {value
  true, horizons_sessions [], basis "S2: ..."}, so the ONE function (P4-5 (a)) reads it as not bearing. FT-HORIZON keeps
  its meaning: a stated horizon outside every grid horizon's factor-4 tolerance. A horizon is stated when the source
  states the forecast's step in time (next day, t+1 on data whose frequency it states, five days ahead); a data frequency
  alone, with the number of steps ahead never given, is not a stated horizon.
- **S3** (PR-5.6; confirms P4-5 (a) 4 and p4-a): an equity return target is a stock's, a portfolio's or an index's
  return, its direction, or its price at a future date or its high or low over a window, whatever the loss it is scored
  by.
- **S4** (PR-5.6; confirms P4-5 (a) 4 and p4-b): an intraday horizon is converted to sessions by the market's regular
  session length (390 minutes in the US, so a quarter session is 97.5 minutes; for another market, its exchange's
  regular trading minutes, recorded in the entry's `horizon_note`).
- **S5** (PR-5.6; confirms P4-5 (b) and (g), p4-c): a record belongs to the round of the earliest round query, by
  logged UTC, that returned it.
- **S6** (PR-5.6; confirms P4-5 (b), p4-d): round n + 1 snowballs from every source cataloged from round n's records
  (any RQ), a review or survey backward only; a part-5 addition to round n adds a seed to round n + 1, which stays
  incomplete until that seed is run.
- **S7** (confirms P4-5 (h), p4-e): a forward set's screened citers are counted as distinct OpenAlex ids over its pages'
  decisions.
- **S8** (PR-5.6; confirms p4-h): the equity return target must be shown by the source; an evaluation on assets the source
  does not state (an unnamed panel, simulated processes) is not shown to bear (`oos_equity_return` value false, basis
  "S8: assets not stated").
- **S9** (PR-5.6; confirms the build's post hoc corrections of part 4 and the review's C4-5): an addition belongs to the
  round of the earliest round query that returned the record it was cataloged from (the stem's own round used only where
  no kept decision carries its key); the build's key aliases (`KEPT_KEY_ALIASES`: one report kept under two keys is read
  as one) stand and part 5 adds a pair only on the same evidence (same identifiers or same normalized title and
  authors), each listed; a logged query that returned no record is not an unscreened query; a record kept at title
  level is assessed when a full-text decision resolves it as the same report as a cataloged source (FT-DUP or
  FT-SUPERSEDED), with or without a file of its own.
- **S10** (PR-5.6; the review's C4-6): a keyword-filtered forward set counts toward completeness within its filters only
  with the count of all its citers logged. For the ten sets that logged none (round 1's four, five of round 2's, one of
  round 4's: `prisma.json`, `stopping_rule.rounds`, `keyword_filtered_sets_without_all_citers`), part 5 logs one OpenAlex
  metadata query per set (`/works/<id>`, its `cited_by_count`, an admitted route), its UTC recorded under a `p5a_s10_*`
  tag. Part 5's choice, fixed here before any such query: that count is taken at part 5's time, not at the set's own
  query; it is recorded with both UTC times, and the outside-filter count is the later all-citer count less the
  matching count the set's own query logged, labeled "computed from counts taken at two times" (a negative or
  implausible difference is reported as such, never clipped). Read as RULINGS_NEEDED.txt's candidate A words it (a
  count "logged before the round is called complete"), the set then counts toward completeness within its filters; no
  round is complete for other reasons, so nothing moves (the ruling's own expectation).

## P5-3 Step 1: v1.3's catalog changes, before the forks screen

P5-A makes these, and shows by a rebuild what they move, before any part-5 record is screened (title level or full
text) by a fork:

1. **S1**: the Ichimoku rule (`oaw3123613927`, round 3) and the momentum-trend grid (`oaw7164999578`, round 2), excluded
   by part 4 as FT-NOOOS, are re-coded (a part-5 full-text line `catalogued`, rule S1) and cataloged under P3-1 to P3-7,
   P4-4 and P5-1; `oaw3027969370` (left not assessed by part 4: weekly portfolio sorts on past-only jump signals) is
   assessed under S1 and cataloged or excluded with a full-text code.
2. **S2**: the six records part 4 coded FT-HORIZON for a horizon never stated (`oaw7223175298`, `oaw7220389750`,
   `oaw4410885507`, `oaw4413866808`, `oaw4404149230`, `oaw7143280918`) are re-coded (`catalogued`, rule S2) and cataloged
   with their claims only, horizons none (P5-2, S2); `yan2025hstmamba`'s own entry gains `oos_equity_return` {value
   true, horizons_sessions [], basis S2}, which takes precedence over part 4's annotation (P4-5 (a) 4), so it no longer
   bears (the review's C4-7).
3. **Q6**: every catalog entry with an effect coded `us_all_stocks` is listed with its class under Q6, one line each
   (`additions_part5.json`, `q6_us_all_stocks`): kept where the universe is the broad universe itself, re-coded
   `other_stocks` (with `part5_edits`) where it is a chosen subset. A re-coding that moves a count is reported.
4. **S10**: the ten metadata queries (P5-2, S10).
5. **The rebuild**: a trial build on part 4's inputs as its result review left them (a snapshot of the build's inputs
   taken at 2026-12-11T12:18:44Z, before part 5 wrote anything: `tmp/reeval/l1/part5/snapshot_t0/`) plus step 1's own
   files alone, written under `tmp/reeval/l1/part5/step1_build/`; what it moves (per-round additions and bearing counts,
   the 24 cells, the eight PR-5.4 rows) is compared with part 4's counts as edited (the committed outputs) and recorded
   in `additions_part5.json` (`step1_moves`) and in `tmp/reeval/l1/LOG.md` before the forks screen. The forks may fetch
   (queries, full texts) before it, but record no screening or full-text decision and create no catalog entry until
   `tmp/reeval/l1/part5/STEP1_DONE.txt` exists.

## P5-4 The work and its rounds

- **Round 5** snowballs from round 4's eligible additions as counted after step 1 (PR-5.6, S6), in both directions, a
  review or survey backward only; its queries are logged in round 5 (each fork's `rounds.json`). A source cataloged
  from round 4's records during part 5 is a round-5 seed too; one not run is listed as a round-5 seed not run.
- **The seeds of rounds 2 to 4 not run in every direction** (`prisma.json`, `seeds_not_run`: 50, 109 and 17) are run in
  the round each belongs to, E5/PES-bearing seeds first; backward sets through `fetch refs` (P4-7's completeness check).
- **Keyword filters**: a forward set of more than 400 citers may be keyword-filtered; its filter is written in the fork's
  `rounds.json` before any citer is seen, the count of all citers logged by the same query or by a metadata query
  beside it (S10), and every page inside the filter screened (P4-5 (c)).
- **Rounds 6 and on** only if budget remains.
- **Screening codes** as part 4's (P4-8); never E-PRIORITY or E-BUDGET: a record not reached stays kept and never sought.

## P5-5 Triage of the kept records never sought (the ruling's "kept records that can bear on E5 or PES first")

- **Order only, never an exclusion** (P4-8): triage decides which kept records are assessed in full text first; a
  record not reached stays kept and never sought and is counted as such.
- **Triage classes**, from the record's title and, where the saved OpenAlex record carries one, its abstract (no new
  fetch is needed to triage): **T1** a forecast or prediction of an equity return target (S3) with an out-of-sample
  evaluation signaled (held-out test, walk-forward, rolling, backtest, out-of-sample) and a horizon stated or evident
  within [1/4, 252] sessions; **T1a**, the T1 records whose setting is individual US stocks (or a broad developed-market
  universe) at a daily to two-week horizon (class 0 or 1 at h 1 to 10 if confirmed), or a comprehensive comparison of
  market-return predictors; **T2** an equity return target with either the evaluation or the horizon unclear; **T3**
  nothing in the title or abstract points to an equity return target evaluated out of sample (another asset class, a
  volatility, risk or volume target, theory, a dataset, a review, a non-forecasting study). Each record's class and the
  words that decided it are written to the fork's `triage.tsv` before any of its full texts is read.
- **Order of full-text assessment**: T1a, then T1, then T2, each by round (5, 4, 3, 2, 1) and then by the triage file's
  order; T3 records are not sought in part 5 unless every T1 and T2 record of the fork's list is decided.
- A record assessed is cataloged (graded under P3-1 to P3-7, P4-4, P5-1, P5-2), excluded with a full-text code, coded
  discovery only (FT-REVIEW), resolved as the same report as a cataloged source (FT-DUP, FT-SUPERSEDED), or logged not
  retrievable with every route tried (P4-6).

## P5-6 The build under v1.3

- v1.3 adds no counting function: Q1 to Q6 act through the catalog's coding (P5-1, P5-3), and S1 to S10 through the
  bearing record, the full-text codes and the accounting (P5-2), which v1.2's functions already follow
  (`counted_effect_v12`, `determinability_v12`, `rounds_accounting_v12`). Every output computed in part 5 records
  v1.3's sha256 and says v1.3 where a label names the version an output is computed under (the version constant, not a
  literal); a label that records what part 4 computed under v1.2 stays as written; no output field is renamed.
- The build reads part 5's working files beside part 4's (`tmp/reeval/l1/part5/`: `rescreen.jsonl`,
  `fulltext_decisions.jsonl`, `not_retrieved.jsonl`, `route_keys.jsonl`, each process's `rounds.json` and
  `additions.jsonl`), counts part 5's queries apart (from part 5's start, 2026-12-11T12:14:50Z), places every record
  and addition by S5 and S9, and states round 5.
- `additions_part5.json`: every source part 5 added or regraded, with the rule that decided it (P5-n and the v1.3
  ruling), step 1's moves, part 5's additions' moves on the cells and the PR-5.4 rows (counts only), and part 4's
  counts as edited (`review4_counts_both_ways`) carried beside as a record.

## P5-7 The limit statement (the stopping rule's report when the budget ends with the rule NOT MET)

`prisma.json` (`stopping_rule`, `coverage_limit_part5`) and the note's Part 1.3 give, per round (1 to 5):
the records kept and never sought (count, and how many of them part 5 triaged T1a, T1, T2 or T3, and how many were not
triaged); the seeds not run (each named, with its direction); the reports sought and not retrieved; the citers outside
each keyword filter as counted (exact where S10's count is logged, a lower bound where it is not, with the two UTC
times); the rounds not started (round 6 and on, and round 5 if it was not completed); and whether each round is
complete, complete within its filters, or incomplete with why. It states that E-BUDGET (or E-PRIORITY) leaves a round
incomplete, that part 5 assigned neither (a record not reached stays kept and never sought, which leaves its round
incomplete the same way), and that L5's pre-registration proceeds with this coverage as its limit (v1.3 PR-0.7 (22)).
A budget stop is never reported as the rule met.

## P5-8 Other choices fixed here

- **Routes** (P4-6, R10 unchanged in v1.3): admitted and not admitted as P4-6 words them; every new entry records
  `provenance_v12` (the field keeps its part-4 name, as R10 is unchanged). NBER's five reports in maintenance during
  part 4 are retried at NBER and at every OpenAlex-listed location; `lin2025chart`'s failed route (a TLS failure,
  never bypassed) is replaced by another admitted route or the report is logged not retrieved.
- **Ownership**: forks own disjoint catalog keys, raw keys and search tags (`tmp/reeval/l1/part5/CONVENTIONS_P5.txt`;
  the claim registry `tmp/reeval/l1/part5/claims_registry.jsonl`, append-only under flock). Only P5-A runs the build
  and `verify ... run`, and edits an existing catalog entry.
- **New entries**: `"part": 5`, `added_by`, `origin`, `round` (the stem's; the build's S9 placement governs),
  `oos_equity_return`, `provenance_v12`, `authors` (P3-6), `screen_v11` (its name kept; grades read under v1.3), and
  `bears_on_e5_or_pes` decided by the ONE function at `add` time.
- **Counts only**: no PES value, no median across sources, no comparison with any SESOI or m_u, and no E5 verdict; the
  values a median would take are listed per cell, never their median.
- **Records**: every change to an existing catalog entry carries `part5_edits` ({by, utc, change, ruling, rule}) and
  is listed in `additions_part5.json`; any made after a trial build had been read is labeled post hoc with its time.
