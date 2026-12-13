# LMU skill-study reevaluation -- Phase-1 pre-registration

**Project**: juniper-ml (the reevaluation arc of juniper-recurrence's LMU equities skill study)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Version**: v1.5 -- the Phase-1 pre-registration of record: v1.4 (v1.3 (v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of 2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step) and checked by a one-lane fidelity review, pushed 2026-12-11) amended by the Overtoad's rulings of 2026-12-11T22:32:51Z (items R1 to R4 and A1 to A5 of the candidate texts ruled on) and checked by a one-lane fidelity review, pushed 2026-12-12) amended by the Overtoad's rulings of 2026-12-12T04:26:35Z (items S2 to S4 of the candidate texts ruled on, and items S1 and S9 confirmed with no text), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push (PR-0.3, PR-0.5). PR-1.3's Q6 table is ratified (PR-0.4), with c and U2's Sharpe ratios changed at 07:21:04Z and three row definitions (U1's metric, U2's and U3's thresholds) amended at 2026-12-05T10:01:10Z. Each change made after a result had been read is labeled post hoc where it is made (PR-0.5).
**sha256**: of these bytes, recorded outside them as v1.0's was (PR-0.3): in `preregistration_phase1.sha256` beside this file, in this version's row of the log (Part 10), in the plan's v0.11 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, v1.1's `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`, v1.2's `0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`, v1.3's `05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`, and v1.4's `03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed`.
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.5), cited as
"the plan"
**Study**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`, cited as "the study"
**Owner rulings**: Q1 to Q3, Q6 and Q7 (the plan's Part 13). Q6 and Q7 are verbatim in
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_lmu-skill-reevaluation-design-landed-phase1-preregistration-next.md`.
The rulings of 2026-12-04, 2026-12-05, 2026-12-08, 2026-12-10, 2026-12-11 and 2026-12-12 that this version carries are verbatim in the log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, 2026-12-10T22:53:54Z, 2026-12-11T22:32:51Z and 2026-12-12T04:26:35Z, whose words it carries, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`, in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt` (its items R1 to R4 and A1 to A5, labels distinct from the rulings R1 to R12 of 2026-12-08T04:30:09Z), and in `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt` (its items S1 to S4 and S9, labels distinct from the items S1 to S10 of 2026-12-10T22:53:54Z and from PR-5.2's grades S1 to S5).
**Review record**: round 1 (lanes PS, PF and PT on v0.1),
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_round1_record.md`; PS-n, PF-n and PT-n below are its
findings.

Rules are numbered (PR-x.y) so that reviews, scripts and line documents can cite them.

---

## 0. What this file binds, and how

- **PR-0.1 Scope.** Before any LD, L0 or L1 result is read, this file fixes:
  - (a) the decision rules of the plan's Parts 1.2, 10 and 11, which bind only as ratified here (the plan's status
    line); Parts 3 and 7, PR-2.4, PR-4.5, PR-4.6, PR-5.4, PR-5.5, PR-6.4 and PR-6.6 name the rules ratified (PR-3.8
    those ratified as written), and a decision rule of those Parts that none of them names does not bind;
  - (b) the rules, margins and tests of E0 (Part 4), E1 (Part 6) and E5 (Part 5);
  - (c) the rule that derives each smallest effect of interest (SESOI) and the literature's plausible effect size
    (Part 2);
  - (d) N8's statement-change rule (PR-6.5), LD's check tolerances and rulings (Part 4) and L0's verdict and grade
    definitions (Part 6);
  - (e) the plan's Part 11's factorial: its factors, cells, outcome and test (Part 7);
  - (f) the horizon grid (PR-1.2).
  It also carries Q6's use case by horizon table of metrics and thresholds (PR-1.3), which v1.0 proposed and the
  Overtoad ratified at 2026-12-04T01:35:00Z, its c and U2's Sharpe ratios changed at 07:21:04Z and its U1 metric and U2 and U3
  thresholds amended at 2026-12-05T10:01:10Z (post hoc: PR-0.5; Part 10).
- **PR-0.2 Left to L5's pre-registration** (Phase 2, written with LD, L0, L1 and L2 in hand; this file's Part 9 lists
  what it must fix beside, never instead of, what the plan's Part 10 requires): the test for each comparison (within
  the null and the routes PR-1.3 fixes for U2) and the Newey-West lag sets (after L2's D4 rulings, within PR-1.2e's rules), the Monte
  Carlo design, the parameters of E2, E3, E4, E6 and E7, and the SESOI and plausible-effect values that Part 2's rules
  yield.
- **PR-0.3 Integrity.** v1.0 is pushed as a signed commit after its review round. Its sha256 (of the committed bytes)
  is recorded in `preregistration_phase1.sha256` beside it, in the plan's next version and in the arc's running log
  (`tmp/reeval/RUNNING_LOG.md`). Every LD, L0 and L1 script holds the sha256 of the version it was written against as
  a constant, refuses to run when this file's sha256 differs from it, and records it, with the version, in every
  output. The ratification and deviation log (Part 10) is kept in `preregistration_phase1_log.md` beside this file,
  outside the hashed bytes, so that recording a ratification or a deviation does not change them; an amendment to
  Parts 0 to 9 is a new version (PR-0.5), and every script's constant moves to it in the same pull request. No LD,
  L0 or L1 result is read before the push.
- **PR-0.4 Ratification.** The review round ratifies Parts 0 to 9 except PR-1.3, and with them reviews the plan's v0.5
  changes (its Part 14.4: Q6's and Q7's consequences in its Parts 1.2, 1.3, 4.2 to 4.4, 10 and 11). The Overtoad
  ratifies PR-1.3's table, its parameter values and the grid's upper end (PR-1.2a) before v1.0 is pushed: L1's
  catalogue is read in Phase 1, so a threshold set later could be set knowing the effects it will judge. A value still
  open at the push binds as proposed wherever L1's effect sizes meet it (PES, E5), and a later change applies only to
  comparisons not yet computed, labelled post hoc (PR-0.5) for every L1 effect already catalogued. Otherwise a rule
  that needs a Q6 value is applied only with the ratified value, and nothing is read against a merely proposed one. A
  value the Overtoad changes is recorded in the log (Part 10) before any result is read against it. Phase 1's lines
  read no result against any Q6 value.
- **PR-0.5 Amendment.** A change after the push is a new version with its own sha256, logged in Part 10 with its UTC
  time, its reason, and the results (if any) that had been read. A rule changed after a result it governs was read
  is labelled post hoc wherever that result is used.
- **PR-0.6 Precedence.** Where this file and the plan differ, this file governs only where PR-0.7 lists the
  difference, and the plan's next version is aligned to it. An unlisted difference is an error: the plan governs
  until this file is corrected. A decision rule of the plan's Parts 1.2, 10 and 11 that no rule here names does not
  bind (PR-0.1(a)), so a rule here that replaces it is no difference.
- **PR-0.7 Departures from the plan**, each deliberate:
  - (1) a month in the grid is 21 sessions (252 / 12), not the 22 days the plan's T3.5 names (its lag probe ran at
    h 22; PR-1.2a);
  - (2) E4's presence is judged against SESOI_u,h, not the plan's "plausible effect size (L1)" (PR-2.4);
  - (3) where the plan's Parts 1.2 and 10 say "the plausible effect size" they mean SESOI_u,h here; PES_h,k is this
    file's literature value (Part 2), and the plan's Part 10's "SESOI of its own kind" is SESOI_u,h set against the
    pooled-design arm of that kind (PR-3.8);
  - (4) an A.6 change decides no share by itself, where the plan's E0 and E1 rows read one: it is reported beside the
    share (PR-3.3, PR-4.6), which is judged on theta+ (PR-3.1, PR-3.3); and a known-outcome change is E1's share for
    U4 (PR-6.6);
  - (5) literature effects are marked by setting class at their own horizon (PR-2.2, PR-2.3), not mapped to daily
    single-stock R2, and PES has a third signal kind, own-ticker time series, beside the plan's two;
  - (6) DOC-DEFECT rows do not block E1's REFUTED (PR-6.4), and E1 can be reported "present, low relevance", a
    value the plan's E1 row does not have;
  - (7) HAC inference on an overlapping target uses non-overlapping samples, Bartlett lags of at least 2h with fixed-b
    critical values, or PR-3.1's bootstrap, where the plan's T3.5 admits Newey-West lags of at least h (PR-1.2e);
  - (8) U2's threshold tests the fitted forecast's accuracy against the train mean's (a null of Giacomini and White's
    kind), a nested-model test reported beside it, where the plan's T3.1 leaves the test to L2 (PR-1.3);
  - (9) E5's share judges each standard predictor at its own floor and margin, the oracle's bound reported beside,
    where the plan's E5 row admits the pooled design's floor or its oracle's bound; and it is supported by equivalence
    (every predictor's upper bound below its m_u) and refuted only by a beat of at least m_u, replicated, where that
    row reads "do not beat the train mean / they do" (PR-5.5);
  - (10) U3's shares take their margin and floor from PR-2.1 (m_U3 = delta_3 q; F_U3 from the joint bootstrap's
    standard error), not from T1.2, which has no volatility arm, where the plan's Part 1.2 reads every share against
    T1.2's floor, the meaning it gives "floor" throughout, and a margin below the change T1.2 measures (PR-2.1,
    PR-2.4, PR-3.3);
  - (11) where LD's ruling drops a column, DATA's contrast is the ruled arm's minus a placebo arm's (PR-7.1; PR-4.7
    likewise), not the two-level main effect of the plan's Part 11 or its E0 row's "correcting or dropping the
    defect";
  - (12) N8's statement-change rule (PR-6.5) counts a single dataset's A.6 flip, or a sign change between consecutive
    d, only with (c)'s margin (a sign change also only where the study states its direction), and adds zero
    crossings, where the plan's N8 row lists "an A.6 outcome flips; a d trend's sign or argmax moves";
  - (13) E4's floor is read under A.6 as PR-3.9 computes it (the harness's lag and lag 15), the floor at the
    harness's lag alone reported beside, where the plan's E4 row reads it "through the actual protocol"; and lag 30
    decides nothing (PR-3.9), where the plan's Part 10 puts a verdict at the most conservative of several lags
    (PR-2.4);
  - (14) folds are embargoed by max(look-back, h) sessions, where the plan's T3.5 embargoes them "by the horizon"
    (PR-1.2e);
  - (15) E3's share is Part 3's verdict on the factorial's INPUT main effect (and ALIGNMENT's, where PR-7.5 credits
    it), its row's power-loss comparison (T1.2's raw-against-scale-free and O3 arms against SESOI_u,h) reported
    beside, where the plan's E3 row reads the share from that comparison (PR-3.8, PR-7.5);
  - (16) E0's share is also judged for U3, on the factorial's volatility rows, where the plan's E0 row reads it on
    the return target (PR-3.4, PR-4.6, PR-7.4);
  - (17) the Newey-West calibration of the plan's Part 10 resamples at PR-3.1's b and at 2b, where the plan asks a mean
    block length of at least the dependence length, h for an h-session target (PR-3.8);
  - (18) RQ9's screen grades each effect on its own grades, S1 and S5 on the claim the counted effect rests on and S2
    on the inputs of the counted specification (PR-5.2), where the plan's Part 6 has "a source reporting return or
    volatility skill" pass the screen before it bears on E5 and its E5 row reads "L1's sources that pass RQ9's
    screen"; post hoc (the Overtoad's ruling of 2026-12-04T07:21:04Z, as read at 2026-12-05T10:01:10Z);
  - (19) the readout's correction (L0's J6: the intercept-only fit when GCV prefers it) is a one-change arm of L5's
    design (Part 9), not a factor of the factorial (Part 7), where the plan's Part 11 crosses the corrections that
    act on the same cells in one 2^k factorial (k <= 4); post hoc (the Overtoad's ruling of 2026-12-04T01:35:00Z);
  - (20) U2's verdicts take one route per horizon, Bartlett weights at 2h lags with fixed-b critical values at h 1
    and non-overlapping samples at h 2 to 63, with the method-level test reported beside them (PR-1.3), where the
    plan's Part 10 has L5's pre-registration state a Newey-West lag rule of "several lags with the verdict at the
    most conservative, or a stationary block bootstrap"; post hoc (the Overtoad's ruling of 2026-12-05T10:01:10Z);
  - (21) snowballing stops after two consecutive rounds that add no eligible source bearing on E5 or PES, each round
    complete or complete within its stated keyword filters (PR-5.6), where the plan's Part 6 has snowballing stop
    "when two rounds add no eligible source"; post hoc (the Overtoad's ruling of 2026-12-08T04:30:09Z);
  - (22) line L1 runs one more budgeted part after its part 4 (about 4 hours: round 5's seeds and the kept records
    that can bear on E5 or PES first), and L5's pre-registration then proceeds whatever the stopping rule's state,
    with the coverage reported as a limit (PR-5.6), where the plan's Part 6 has snowballing stop when that rule is
    met; post hoc (the Overtoad's ruling of 2026-12-10T22:53:54Z).

---

## 1. Q6: use cases, horizons, metrics and thresholds

### 1.1 Use cases (Q6's order, highest priority first)

| Id | Use case (Q6's words) |
| --- | --- |
| U1 | Making "human supervised" trading decisions |
| U2 | Making and supporting rigorously validated research claims |
| U3 | Risk forecasts for equity positions |
| U4 | Model architecture and operation validation |
| U5 | Model performance evaluation |

### 1.2 The horizon grid (fixed by the review round; its upper end ratified by the Overtoad at 2026-12-04T01:35:00Z: PR-0.4)

- **PR-1.2a Grid.** h, in trading sessions, is one of 1, 2, 3 (days), 5, 10 (weeks), 21, 42 and 63 (months; a month
  is 21 sessions, 252 / 12, where the plan's T3.5 names 22: PR-0.7). Every measurement over the grid runs, and is
  reported, from the shortest horizon up (Q6: higher priority to shorter intervals). Q6's upper end, single-digit
  months, would reach 189 sessions. Over a 2015-2022 dataset an expanding cross-validation evaluates about 1,265 to
  1,295 dates per ticker at look-backs 64 and 32 (five of the six equal blocks `walk_forward_folds` cuts from a pool of
  1,522 to 1,554 windows; the study's A.6 counts these dates; the pool sizes were
  read from the archive's NPZs by review round 1's lane PT, PT-3), so h 63 leaves about 19 non-overlapping eval blocks per
  ticker (four in each of the first four folds, three in the last, whose final 62 rows PR-1.2b drops). The cap at 63 narrows Q6's
  single-digit months; the Overtoad ratified it with PR-1.3 at 2026-12-04T01:35:00Z (PR-0.4). Horizons beyond 63, if the Overtoad adds
  them, run after the grid under the same rules, and the Holm families PR-1.3 and PR-2.4 take over "the eight
  horizons" then count them too; any other change is a logged deviation (PR-0.5).
- **PR-1.2b Return target.** y_h(t) = y_1(t) + y_1(t+1) + ... + y_1(t+h-1), where y_1(t) is the study's target at
  window end t (the log ratio of the next session's close to t's: a price return, since `close` is not
  dividend-adjusted; LD4 checks it). So y_h(t) = log(close at session t+h / close at session t). A row whose sum would
  run past the end of its partition (for a cross-validation row its pool, train and val; for a held-out row its test
  partition) is dropped, never padded.
- **PR-1.2c Volatility targets** (U3): RV_h(t) = y_1(t)^2 + ... + y_1(t+h-1)^2 (realised variance from daily
  returns); at h 1 also |y_1(t)|, the study's positive-control target.
- **PR-1.2d The calendar.** Sessions are counted as recorded, with weekend and holiday gaps kept: Q6 names
  continuous equities data with inconsistent sampling rates as the primary condition. Each row's `target_dt` is the
  calendar span of its horizon. A horizon counted in calendar days is not in the grid.
- **PR-1.2e Overlap.** Folds are embargoed by max(look-back, h) sessions per ticker, so no eval row's target overlaps a
  training row's target and the study's own embargo is never shortened (`build_folds`' default embargo is one
  look-back, the study's A.2, and a smaller one lets an eval window's inputs overlap a train window's; with
  `target_dt` the horizon's calendar span, PR-1.2d, its label-availability filter also drops every training row whose
  target reaches the first eval day). Every HAC inference on an overlapping target uses non-overlapping samples (one
  row in h, the blocks starting at each fold's first eval row) with Student t critical values on the number of
  blocks, or Newey-West (Bartlett) lags of at least 2h with fixed-b critical values (Kiefer and Vogelsang 2005), or
  PR-3.1's bootstrap (PR-0.7 (7)). At lag h alone the Bartlett estimator converges to about 2/3 of an h-overlapping
  target's long-run variance: a one-sided 5% test has asymptotic size 0.09, and 0.09 (h 21) to 0.11 (h 63) at 1,080
  dates (review round 1's simulation, PS-10, run at v0.1's date count; PR-1.2a's are 1,265 to 1,295; non-overlapping
  t: 0.05). T1.2's floor at h is measured with the same
  overlap. L2's D4 ruling chooses the lag set within these rules.

### 1.3 The use case by horizon table (RATIFIED by the Overtoad at 2026-12-04T01:35:00Z; c and U2's Sharpe ratios changed at 07:21:04Z; U1's metric and U2's and U3's thresholds amended at 2026-12-05T10:01:10Z)

Each use case states its target, metric, baseline, the minimum acceptable threshold ("fit for purpose"), what
"maximised above the threshold" reports, and the smallest effect of interest (SESOI) the threshold implies (Part 2).
The table summarises U1 to U3; the row definitions under it state their metrics and thresholds in full and are part
of PR-1.3, ratified with it. The rationale follows them.

| Use case | Target and horizons | Metric | Baseline | Minimum acceptable threshold (fit for purpose) | Maximised above it, reported as | SESOI (Part 2) |
| --- | --- | --- | --- | --- | --- | --- |
| U1 trading | y_h, per ticker; every h, shortest first | net-of-cost return per h-block of a long/short sign rule, on demeaned returns (U1 metric) | the train mean, which takes no position and earns zero | that mean > 0, one-sided, replicated on C1 to C3, Holm over the grid (U1 threshold) | the same mean annualised; the hit rate on demeaned returns; a long/flat rule's net Sharpe ratio against buy-and-hold (raw returns) | SESOI_U1,h = (c p_h / m_h)^2, the break-even R2 (PR-2.1) |
| U2 research claims | y_h, per ticker and pooled; cross-sectionally demeaned y_h on pools | out-of-sample R2 against the fold's train mean (the study's pooled R2), the recursive historical mean beside it (T3.1) | the train mean | R2 > 0 by a test of the forecasts as made, Holm, replicated; absence also needs a floor and equivalence (U2 threshold) | R2 with its interval; the A.6 outcome as the study's comparator | SESOI_U2,h = DeltaS2_h / (1 + S_h^2 + DeltaS2_h), the economic-significance R2 (PR-2.1) |
| U3 risk forecasts | RV_h, per ticker; every h | QLIKE loss, Patton's normalised form (U3 metric); MSE on variance beside it | each of HAR (1-, 5- and 22-session averages) and GARCH(1,1) on the same folds (T3.2), and the per-ticker train mean | non-inferiority to HAR and to GARCH(1,1) by the ratio of mean QLIKE losses after the proxy's noise floor is removed, replicated, Holm (U3 threshold) | the noise-corrected QLIKE ratio (PR-2.1) and its interval; superiority where the bound falls below 1 | delta_3 = 0.02, a 2% margin on the ratio of mean QLIKE losses after the proxy's measured noise floor is removed (delta_3 q in Part 3's units: PR-2.1) |
| U4 architecture and operation | per benchmark (not the grid) | each benchmark's pre-registered metric: L0's N1 to N8, L4's C1 to C6, L5's T1.1 to T2.2 | the known outcome | each check's pre-registered pass criterion (the plan's Parts 5, 9 and 10; L5's file) | the measured error against its gate | each check's tolerance |
| U5 performance evaluation | every target and h above, on D, C1 to C3, C4 and the pooled design | the full panel of U1 to U3's metrics, the study's A.6 outcome beside them | as each use case's | the evaluation itself is fit for purpose at h only where its fitted-model floor is at or below SESOI_U5,h; otherwise that horizon is reported NOT MEASURABLE for the use case, never "no skill" | the floor at each h, and the panel | SESOI_U5,h = min(SESOI_U1,h, SESOI_U2,h) on return targets; delta_3 on volatility |

**Row definitions** (part of PR-1.3, ratified with the table):

- **U1 metric.** Each h-block's return is demeaned by the mean of the same ticker's later h-blocks in its fold, and each
  fold's last h-block is left out of the score, though it still enters those later-block means (per ticker and fold: a
  property of the target, not of the forecast). Each weight the statistic below puts on a block return is then fixed
  before that block starts, and the weights sum to zero in every fold, so the test is a valid no-skill test whenever
  the drift is constant within each fold: such a drift cancels exactly, and a constant position earns none of it (its score is zero in
  expectation, though not, as under v1.0's statistic, in every sample), so only timing is credited; a drift that
  changes within a fold is removed by neither statistic (line L2's proposal P1, option 2, in
  `notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`, its "For the Overtoad",
  cited below as the L2 note; the Overtoad's ruling of 2026-12-05T10:01:10Z, post hoc: PR-0.5). The statistic is the
  mean net-of-cost return per non-overlapping h-block (the blocks starting at each fold's first eval row) of a
  long/short rule on the sign of the forecast's deviation from the fold's train mean, summed per block over an
  equal-weight book of the dataset's tickers; costs c per round trip on every position change. v1.0's statistic, the
  same rule's mean net-of-cost return per block with each eval block's returns demeaned by their own mean and every
  block scored, is still computed and displayed beside U1's verdict with its measured size (line L2 measured 0.063 to 0.288
  at nominal 0.05 on its synthetic designs, at the gross no-skill boundary: the L2 note's P1, option 1), and the ratio of the amended statistic's standard
  error to v1.0's statistic's, on the same positions, is evaluated and displayed at every horizon of the grid (line L2
  measured 1.02 to 1.06 at h 1 to 5, 1.11 at h 10, 1.22 at h 21, 1.42 to 1.46 at h 42 and 1.65 to 1.73 at h 63: the L2 note's P1, option
  2; the Overtoad's ruling of 2026-12-05T10:01:10Z).
- **U1 threshold.** That mean > 0 at one-sided alpha 0.05 on at least two of C1 to C3 at one look-back (the study's
  replication rule, A.6; C3 as PR-3.9 reads it). Per horizon, the claim's p-value is the second smallest of the three
  sets' p-values at the look-back L5's pre-registration declares (both look-backs enter the family if both are tried),
  and Holm runs over all eight horizons of the grid (PR-1.2a), reported or not (Q6's priority: the notes below).
- **U2 threshold.** R2 > 0 at one-sided alpha 0.05 against the null that the fitted forecast is no more accurate than
  the train mean (a test of the forecasts as made, of Giacomini and White's kind, read at the forecast level: given each fold's fitted forecasts as made, they are
  no more accurate over the eval targets than the train mean (Giacomini and White's conditional null, test function
  1), tested by Bartlett weights at 2h lags with fixed-b critical values at h 1 and by PR-1.2e's non-overlapping
  samples at h 2 to 63 (the blocks inside each fold, Student t on B - 1); the method-level test, whether the
  forecasting method, re-fitted on new data, beats the train mean (the differential centered by its expectation at
  each fold position), is reported beside every U2 verdict with its measured size and decides nothing: Bartlett
  weights at b = 1 (T - 1 lags) with Kiefer and Vogelsang's fixed-b critical value 3.764 (line L2 measured 0.069 to 0.124
  at nominal 0.05, the largest over its synthetic designs at each horizon and readout; the L2 note's D4.1, D4.2 and P2; the Overtoad's ruling of 2026-12-05T10:01:10Z,
  post hoc: PR-0.5, reversing the last sentence of line L2's decision rule DR-10, under which the forecast-level series decided
  nothing); a nested-model test such as Clark
  and West's asks whether population coefficients are non-zero, is reported beside the forecast-level test and never decides this
  threshold: PR-0.7 (8)), family-wise (Holm) across the claim's pre-registered primary comparisons, replicated on at
  least two of C1 to C3 at one look-back (C3 as PR-3.9 reads it). A claim developed on the pooled design, which holds
  C1's and C2's tickers and dates (the plan's Part 10), is replicated instead by one of two routes, declared in L5's
  pre-registration before any pooled result is read: the pooled design's confirmation partition, its members'
  held-out `test` partitions (the dates after their pools, ending 2021-12-29, the 2015-2022
  datasets' last window end: the study's A.4), read once; or both C3 universes over
  C3's rows after 2023-12-27, the only rows new to every D dataset (the study's A.4). Of the first route's partitions,
  megacap5's and sector5's are C4 partitions the study read for its carried rows (its G.4), and their dates lie inside
  D's 2017-2024 pools, so for a row selected on D they are a re-reading (Part 1.4). A claim of absence additionally needs a
  fitted-model floor (T1.2, 80% power, under this test: PR-2.4) at or below SESOI_U2,h and an equivalence result: R2's
  one-sided 95% upper bound, read at the forecast level by the route U2's verdict takes at h, below m_U2 (PR-3.2) on the claim's configuration and dataset.
- **U3 metric.** QLIKE loss in Patton's normalised form, L = RV_h / f - ln(RV_h / f) - 1 for a variance forecast f
  (zero for a perfect forecast and never negative, so a ratio of means keeps its direction; the form ln f + RV_h / f
  is negative at daily scales, where such a ratio reads the better model as the worse). Rows whose proxy RV_h is 0 (a
  flat close: L is infinite) are dropped for every model alike and counted. Every forecast, the baselines' included,
  is floored at 1% of its fold's per-ticker train-mean proxy. A forecast g of the absolute return (the study's
  volatility cells) enters as k g^2, k the fold's train mean of y_1^2 over its train mean of g^2. MSE on variance is
  reported beside.
- **U3 threshold.** Non-inferiority to each of HAR and GARCH(1,1): the one-sided 95% upper bound of the ratio of mean
  QLIKE losses after the proxy's measured noise floor NF_h is removed from
  both (PR-2.1; ruling (d) on the noise-corrected scale as the L2 note's D4.3 reads it, by the Overtoad's ruling of 2026-12-05T10:01:10Z, post hoc: PR-0.5) (the model's mean less NF_h over the baseline's less NF_h on the same rows, never a mean of per-row ratios, whose
  denominators approach 0; PR-3.1's bootstrap) below 1 + delta_3, on at least two of C1 to C3 at one look-back (C3 as
  PR-3.9 reads it), Holm over the grid's eight horizons as for U1.

**Parameter values** (ratified by the Overtoad at 2026-12-04T01:35:00Z; c and U2's Sharpe ratios changed at
07:21:04Z after the source check below, post hoc for every L1 effect already cataloged: PR-0.4, PR-0.5): c = 5 basis
points per round trip (2.5 per side; a small trade's spread plus zero commission, with margin) for liquid
US large capitalisation stocks, with no short-borrow fee (at the realized loan fees the source check found, 0.03% to
0.19% a year in fee deciles 1 to 7 of 2004-2012 and 0.17% in 2000-2001, a short held 63 sessions pays about 1 to 5
bp, up to about c; v1.0's typical 0.25% to 0.5% for general collateral, a reviewer's estimate, is reached only by
Markit's indicative fee (buckets of 0.25% and 0.375% until 2018; 0.5% only as a 2016 mode), at which the same short
pays 6 to 9 bp at the buckets; so U1's
long horizons understate costs); the economic increment of U2 as an annualised Sharpe ratio rising from 0.40 to 0.45,
so Delta(S_a^2) = 0.0425 a year; delta_3 = 0.02; alpha = 0.05 one-sided; the replication rule A.6's (two of C1 to C3 at
one look-back); the grid's upper end, 63 sessions (PR-1.2a). Offered for the Overtoad's choice and not taken (the
ratification set no floor): a floor on
SESOI_U1,h at the R2 whose net annualised Sharpe ratio reaches a stated level, since the break-even alone falls to
about 0.000005 at h 63 (the illustration below), under any floor the study's data can reach, so U1 and U5 would be NOT
MEASURABLE there by construction (PS-27).

**Where this table departs from Q6's words** (readings the Overtoad ratified with the table at 2026-12-04T01:35:00Z;
the alternatives named below were not adopted):

- Q6's metric is "prediction accuracy"; U1 thresholds an economic value (a net-of-cost return), and the hit rate,
  an accuracy measure, is only reported. A hit-rate threshold, mapped by PR-2.3, is the alternative.
- Q6 asks to "maximize ... above the minimum, acceptable threshold"; here the maximisation is the selection
  objective on D (the column "Maximised above it" names the statistic each use case selects on) and S's
  recommendations; nothing above a threshold is itself thresholded.
- Q6 gives "higher priority ... to shorter time intervals"; here priority is the order of running and reporting
  (PR-1.2a) and of S's recommendations, while Holm treats the horizons alike. A weighted Holm, weights proportional
  to 1/h, carries the priority into the tests and is the alternative.
- U2's threshold is in substance the study's A.6 (R2 above the train mean's by a one-sided test, replicated on two
  of C1 to C3) carried to every horizon; SESOI_U2,h enters only a claim of absence. Requiring a claim of skill to
  reach R2 >= SESOI_U2,h is the alternative.
- "Human supervised" is read as a person deciding on the forecast's sign; U1 does not model the supervision.
- U5 is read as the evaluation's own fitness: whether its floor reaches the use cases' SESOI.
- Q6's order is "approximate"; here it orders presentation (PR-3.4) and never drops a use case.

**Reasoning for the values** (each checked against sources under L1's claim discipline in
`reports/2026-12-03_lmu-skill-reevaluation/l1/q6_values_check.md`, a check read only after the ratification of
01:35:00Z, a departure the log records, and shown to the Overtoad before the change of 07:21:04Z; transaction-cost
and Sharpe-ratio sources are not E5 or PES evidence,
so reading them reads no Phase-1 result):

- c, 5 basis points per round trip: v1.0 proposed 10 as the order of a round trip (half-spread, commission and impact at
  small size) in liquid US large capitalisation stocks; the source check found 10 HIGH for small trades (a spread of
  3 to 5 bp a round trip in 2014-2017, and no commission at most retail brokers from late 2019), the total unsourced
  before late 2019 and LOW against institutional round trips (17 to 22 bp in 1998-2011), and the Overtoad set 5: a
  small trade's spread plus zero commission, with margin.
- the Sharpe ratio rising from 0.40 to 0.45 a year: v1.0 proposed 0.50 as the order of a broad equity market's long-run
  Sharpe ratio, and 0.10 as the smallest rise a mean-variance investor would act on; the source check found 0.50 HIGH
  against the century-long samples (0.37 for 1871-2003, 0.42 for 1926-2015), though SUPPORTED for the 25- to
  30-year S&P 500 windows ending in 2014 and 2016 (0.45 to 0.52), and the rise of 0.10 HIGH against the smallest
  rises the sources call economically meaningful or significant (Delta(S^2) of 0.030 to 0.061 a year, monthly index
  timing), and the Overtoad set 0.40 rising to 0.45 (Delta(S^2) = 0.0425 a year).
- delta_3 = 0.02: a model 2% worse than HAR or GARCH(1,1) by mean QLIKE is taken as one a risk desk would not
  tell from them; it is set against the QLIKE differences L1's volatility sources report between those models. The
  source check found it SUPPORTED on realized-variance and noise-floor-removed ratios (close competitors 0% to 5%
  apart), and ruling (d) states it on the ratio after the proxy's measured noise floor is removed (PR-2.1).

**Rationale.**

- **U1** asks whether a trader following the forecast does better than one who does not. A signal that cannot pay
  for its own trades is of no interest to a trader, so the smallest effect of interest is the break-even effect. The
  returns are demeaned so that the drift is neither credited nor charged: in a rising market an always-positive
  forecast would "earn" the drift without any skill (the study's best row is the train mean: its C.1), and a rule
  judged against buy-and-hold would be charged the drift for every period it sits out. They are demeaned within the eval
  block, not by the fold's train mean: demeaned by the train mean, any forecast whose deviations lean one
  way earns the gap between the eval and train drifts, so that on stationary returns a constant long position passes
  the one-sided 5% test 8.2% of the time, and on C1 and C2, which share 2015-2022, both at once 4.4% of the time
  against 0.7% for independent sets (review round 1's simulation, PS-11). Within the
  eval block v1.0 demeaned by the block's own mean, but a position set later in the block from earlier returns is then
  scored against a mean that contains those returns: on line L2's synthetic designs the one-sided 5% block t test
  rejected a no-skill forecast at 0.063 to 0.288, against 0.042 to 0.062 with each h-block demeaned by the mean of
  the later h-blocks and each fold's last block left out of the score (scoring it too would credit a constant drift
  once per fold: the L2 note's D4.3 and P1; post hoc). Costs are charged on every position change.
  The break-even uses the sign-change rate p_h of the oracle forecast of the structure a verdict is judged on
  (PR-2.1), a property of the injected signal fixed before any result, and a change on half the blocks (independent
  signs) only where no structure applies, never one change per block. A SESOI above the break-even is not
  conservative here: a larger SESOI biases verdicts toward absence, since every use this file makes of a SESOI
  (REFUTED's margin and floor, E4's REFUTED, U5's measurability) is easier to pass with a larger one, and a memory
  readout over a theta-session window is persistent block to block at short h, where independent signs would
  overstate its break-even many times. The long/flat reading against buy-and-hold, on raw returns, is what a long-only trader sees; it
  is reported, not thresholded, because it mixes timing skill with the sample's drift.
- **U2**'s fit-for-purpose criterion is statistical validity: a pre-registered test with family-wise control,
  replicated out of sample. A null claim also needs power. Its SESOI is the effect a mean-variance investor would
  find economically material (the plan's Part 1.2's former economic fallback, now U2's).
- **U3** is fit for purpose if it is no worse than the standard risk models a risk desk would otherwise use. QLIKE
  and MSE on variance are two of the losses (Patton 2011's robust family) whose ranking a noisy variance proxy does
  not distort (a claim L1 verifies under its discipline and L2's D4 confirms before L5 uses it).
- **U4** inherits the plan's pre-registered checks; it has no horizon.
- **U5** asks whether the evaluation can see what matters. A horizon whose floor lies above every use case's SESOI
  cannot tell "no skill" from "not seen".
- **Magnitudes, illustrative only** (Gaussian returns with a daily standard deviation of 1.8%, so m_h = 0.018
  sqrt(2 h / pi), and Part 2's formulas; the values used are computed from the data by PR-2.1):

  | h | 1 | 5 | 21 | 63 |
  | --- | --- | --- | --- | --- |
  | SESOI_U1,h (c = 5 bp, p_h = 1/2) | 0.00030 | 0.000061 | 0.000014 | 0.0000048 |
  | SESOI_U2,h (S_a 0.40 to 0.45) | 0.00017 | 0.00084 | 0.0035 | 0.010 |

  U1's SESOI falls with h (costs shrink against the move) and U2's rises (fewer bets a year must each carry more).
  They cross between h 1 and h 2 (near h 1.3), so SESOI_U5,h is U2's at h 1 and U1's from h 2. At h 1, U1's SESOI
  (0.00030) lies below the R2 the study's oracle needs for 80% detection by A.6 on one ticker (about 0.006 shrunk to
  0.025 full scale) and below a five-ticker pool's (0.0013 to 0.006: its F.1 and I.1), and a fitted model
  needs more (its I.3 item 2): at these values a U1 verdict at h 1 would be NOT MEASURABLE on every design the study
  ran, and whether the pooled design (the plan's Part 10) reaches it is T1.2's to measure.

### 1.4 Datasets (Q6's "specified datasets")

The study's equities datasets with LD's rulings (gate G2): D for development and selection, C1 to C3 for
confirmation, C4, and the pooled design (20 tickers, the plan's Part 10). None is fresh: the study has read C1 to C4
already (its G.2 to G.4), four of C4's twelve partitions lie inside C3's pool (its A.4), and C4, read once by the
study's G.4, is here a second reading, never a held-out first one. The real trading calendar is kept in every one
(PR-1.2d).

---

## 2. The smallest effect of interest and the plausible effect size

This Part fixes the rules the plan's Part 1.2 leaves to this file. Two quantities are kept apart. **SESOI_u,h** is
the smallest effect that matters for use case u at horizon h, derived from u's threshold (Q6). **PES_h,k** is the
effect the literature supports as plausible, by signal kind k. A verdict states which one it uses. Where the plan's
Parts 1.2 and 10 say "the plausible effect size", they mean SESOI_u,h (PR-0.7 (3)); PES_h,k decides no verdict except
as PR-2.4 says.

- **PR-2.1 SESOI values.** Computed by these formulas from the ratified parameters and from data properties that do
  not depend on the result of any model under test (U3's scale q depends on the baselines and the proxy's measured noise floor alone: below), and recorded
  in L5's pre-registration before any T1.2 result is read:
  - SESOI_U1,h = rho^2 with rho = c p_h / m_h, p_h the probability that the sign of the oracle forecast of the structure the verdict is judged on (T1.2's in-span structure unless L5's pre-registration names another: PR-3.2) changes between consecutive h-blocks, fixed with that structure before any result, and 1/2 where no structure applies (E4's comparison, PR-5.4's literature effects: rho = c / (2 m_h)); m_h is the mean absolute deviation of y_h from the mean U1's
    metric demeans by (for each scored h-block, the mean of the same ticker's later h-blocks in its fold: PR-1.3), over the scored
    blocks' eval rows, pooled over the dataset's tickers (for E5,
    which has no dataset, the pooled design's). Derivation: for a forecast x and target y whose joint distribution is
    elliptical (the bivariate normal included) with correlation rho, E[y | x] is linear in x, so a long/short rule on
    the forecast's sign earns exactly rho m_h per block before costs (E[sign(x) y] = rho E|y|; treating |y_h| as
    independent of agreement, through Sheppard's p = 1/2 + arcsin(rho)/pi, would give (2/pi) arcsin(rho) m_h, about
    0.64 of it, and overstate the break-even R2 by about pi^2/4 = 2.47); a rule whose signs are independent across
    blocks changes position on half of them, paying c/2 per block, and breaks even at rho m_h = c/2; rho^2 is the
    optimal linear forecast's R2; a forecast whose sign changes on a fraction p_h of blocks pays c p_h per block and
    breaks even at rho m_h = c p_h, so independent signs (p_h 1/2) give c/2 and a persistent forecast breaks even
    lower (at p_h 0.144, (2 p_h)^2 = 0.083 of the independent-sign value). Assumptions stated with each value:
    ellipticity (for a near-Gaussian forecast and heavier-tailed returns the rule earns rho sd(y_h) sqrt(2/pi), more
    than rho m_h, so the value overstates the break-even R2 somewhat), and p_h (PR-1.3's rationale).
  - SESOI_U2,h = DeltaS2_h / (1 + S_h^2 + DeltaS2_h), with S_h = 0.40 sqrt(h/252) and DeltaS2_h = 0.0425 h/252 (PR-1.3's values, changed at 2026-12-04T07:21:04Z: post hoc, PR-0.5). It
    solves the identity in the plan's Part 1.2, DeltaS2 = R2 (1 + S^2) / (1 - R2), for R2. The identity's source is
    verified by L1 before S cites it; the formula is used here as an identity, not as a literature claim. Its
    assumptions, stated with each value: a mean-variance investor who knows the conditional mean (R2 is a population
    R2, the unit T1.2 injects in), unlimited leverage and no costs, a constant conditional variance, and independent
    non-overlapping h-session bets (S^2 and DeltaS2 scale with h/252). Costs and leverage limits raise the R2 a real
    investor needs, so the value is a lower bound: conservative for an absence or measurability claim. S^2 and DeltaS2 are the
    informed investor's average conditional squared Sharpe ratio, the units of Campbell and Thompson's identity; the realized squared Sharpe
    ratio of a strategy timing on a Gaussian forecast rises less, its increment's ratio to the identity's tending, as
    R2 tends to 0, to (1 - 3 S_h^2) / (1 + S_h^2), 0.997 at h 1, 0.987 at h 5, 0.947 at h 21 and 0.846 at h 63 at
    PR-1.3's values, so read on the realized ratio the value is a further lower bound (the identities table of line L1's
    note, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`;
    the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5).
  - SESOI_U3 = delta_3 on the ratio of mean QLIKE losses (PR-1.3) after the volatility proxy's measured noise floor
    NF_h is removed from both: (L_m - NF_h) / (L_b - NF_h), L_m and L_b the model's and the baseline's mean QLIKE on the
    same rows and NF_h the loss the proxy's noise adds alike to every forecast's mean QLIKE (the L2 note's F_h, not
    PR-2.4's fitted-model floor F_h). L5's pre-registration
    states how NF_h is measured and records its values before any U3 result is read (ruling (d) of
    2026-12-04T01:35:00Z; post hoc: PR-0.5). In Part 3's statistic (theta = 1 - r0, PR-3.1) it
    is the change delta_3 q, q the stronger baseline's (HAR's or GARCH(1,1)'s) mean QLIKE less NF_h over the train-mean
    forecast's mean QLIKE less NF_h (as in theta: PR-3.1) on the same rows, computed with theta from the baselines and NF_h alone. So m_U3 = delta_3 q, with no
    attenuation map (theta is the fitted model's own loss ratio, not an injected population effect), and U3's floor
    F_U3 is the change in theta that Part 3's test detects at 80% power: (z + 0.84) times the joint bootstrap's
    standard error of Delta, z the one-sided normal quantile at the Bonferroni level alpha / k, k the number of shares in U3's family (PR-3.4;
    Holm's first-step level, fixed by k before any result and never by the share's rank, which would give the
    last-ranked share, the REFUTED candidate, alpha itself: 2.49 at an unadjusted 0.05), compared with delta_3 q wherever Part 3 compares F with SESOI_U3. T1.2 injects no
    volatility signal and T1.3 injects no effect of a stated size, so neither can supply them. The |y| R2 of the
    study's positive control is reported beside, as T1.3 calibrates it, and decides no U3 verdict.
  - SESOI_U4: each check's tolerance. SESOI_U5,h = min(SESOI_U1,h, SESOI_U2,h).
- **PR-2.2 PES_h,k (the plausible effect size)**, for each h of the grid and each signal kind k (own-ticker time
  series, a ticker's own past predicting its return; cross-sectional, characteristics ranking stocks against one
  another on a date; market-wide, predictors of the market's or an index's return; a ticker's own past predicting its
  return is own-ticker whatever the instrument (a stock, an index, a fund), and an index's own past is market-wide as
  well (ruling R1 of 2026-12-11T22:32:51Z, post hoc: PR-0.5); an index's own past is its own lagged returns or prices,
  or signals computed from its own prices or volume; a realized variance or volatility used as a risk predictor is not
  (ruling S3 of 2026-12-12T04:26:35Z, post hoc: PR-0.5); a specification enters every kind its predictors belong to; a
  median over a source's specifications enters every kind any of them belongs to
  (ruling S2 of 2026-12-12T04:26:35Z, post hoc: PR-0.5); a statistic pooled over individual stocks and index funds,
  each member's own past its predictor, enters own-ticker and market-wide
  (ruling S4 of 2026-12-12T04:26:35Z, post hoc: PR-0.5); each kind's floor is T1.2's single-ticker in-span arm, its
  pooled idiosyncratic arm and its pooled common arm, in that order):
  - Eligible effects: L1 catalogue entries that pass RQ9's screen (PR-5.2) and report an out-of-sample statistic on
    an equity return target that PR-2.3 maps. One effect per source per (h, k): the source's headline out-of-sample
    specification, or the median over its reported specifications if it names no headline.
    A source that registers several primary hypotheses and names none as its headline counts the median over them; a
    hypothesis it later reports as replicated is not thereby its headline
    (ruling R9 of 2026-12-08T04:30:09Z, post hoc: PR-0.5), its registered hypotheses being the specifications that
    median is taken over (rulings R1 and R5).
    A source's median over its reported specifications is taken over the specifications' R2 values, each mapped by
    PR-2.3 first, with its sign (ruling R5 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).
    For an odd number of specifications, or a statistic PR-2.3 maps to itself, the median's value is the same in
    either order; an even-count median of another statistic needs each specification's value
    (ruling Q4 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
    Among a source's effects at (h, kind) of the same standing and class, the one whose own horizon H is nearest h
    (the smallest max(H/h, h/H)) counts; a remaining tie goes to the effect the catalog lists first
    (ruling R4 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).
    A source's headline specification is its headline at every horizon it reports; the same standing compares a value
    with a value, an (O1) bound with a bound, and a headline with a headline, whatever their kind
    (fitted or population: PR-2.3; ruling Q3 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
    A headline chosen among
    several specifications after the source's evaluation results were seen (a primary specification the source fixed before its
    test is not one; the Overtoad's ruling of 2026-12-05T10:01:10Z, post hoc: PR-0.5) enters PR-5.4's REFUTED condition only with its bounds widened by Bonferroni over the
    number of specifications the source reports or bounds (S4), since a source's best of several carries the
    winner's curse that PES's median avoids across sources.
    A headline that is the best of the reported specifications on the evaluation results is widened unless the source
    shows it fixed before its test (ruling R11 of 2026-12-08T04:30:09Z, post hoc: PR-0.5), so that, without that
    showing, it is read as a headline chosen after the results were seen.
  - Setting distance (nearer first): class 0, individual US large-capitalisation stocks at a horizon within a factor
    2 of h, sample overlapping 2005 to 2026; class 1, individual stocks of a broader universe (all US stocks, or
    developed-market large capitalisation stocks) at a horizon within a factor 2; class 2, portfolios or indexes at a
    horizon within a factor 2, or individual stocks within a factor 4; class 3, anything else that maps, at a horizon
    within a factor 4 (beyond it an effect is catalogued, not used). Other asset classes never enter.
    A statistic computed over a cross-section that mixes individual stocks with portfolios, funds or indexes takes the
    farthest class any of its members would take (class 2 within a factor 2, class 3 within a factor 4); class 0 or 1
    holds only for a cross-section shown to be individual stocks of that class's universe
    (ruling Q1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
    Class 1's "all US stocks" is the broad universe itself (all listed stocks, CRSP's universe, or a broad index's
    full membership over time); a chosen subset is individual stocks of any universe (class 2), and a subset chosen on
    later data is graded by S3 as well (ruling Q6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
    Class 0's stocks are a large-capitalization index's full membership over time or the broad universe's
    large-capitalization segment; a chosen subset of them is individual stocks of any universe (class 2;
    ruling R4 of 2026-12-11T22:32:51Z, post hoc: PR-0.5).
  - The statistic: the median of the mapped effects in the nearest class holding at least three effects from at
    least two independent author groups (no shared author), pooling classes outward until that holds and marking PES
    with the farthest class used. Effects at or below zero enter as reported (a PES at or below 0 is reported as such,
    and T1.2 injects no level for it). Never the maximum. Published effects are selected for significance, so even
    this median is an upper estimate of a setting's typical effect; S says so wherever it reports PES. No class
    holding enough: PES_h,k = UNDETERMINED.
- **PR-2.3 Mappings to the R2 of a return target** (closed-form identities only; each value states its assumption and
  its kind). A mapped correlation keeps its sign: its square takes the correlation's sign, so a correlation below 0
  (a specification worse than its constant forecast) maps to an R2 below 0, as PR-2.2's "Effects at or below zero
  enter as reported" needs (ruling (a) of 2026-12-04T01:35:00Z; post hoc for every effect cataloged before it:
  PR-0.5). A mapped statistic of a fitted model's forecasts is of FITTED kind and, in expectation, lies below the
  population R2 that SESOI and T1.2's levels are stated in (reported out-of-sample R2 <= the forecast's IC^2 <= the
  population R2: -0.005 and 0.0053 against 0.01 for 15 predictors on 1,000 rows: review round 1's simulation, PS-20). A
  fitted-kind value at or above a SESOI implies the population effect reaches it; one below does not imply the
  converse, and is read as "at most" (PR-2.4, PR-5.4):
  - out-of-sample R2 against the historical mean at a horizon inside the class's tolerance: as reported, or computed exactly from the mean squared errors the source reports for the model and for the
    historical mean on the same rows, R2 = 1 - MSE_model / MSE_mean (the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5),
    or computed from the R2 values against a common benchmark that the source reports for the model and for the
    historical mean on the same rows, from which the ratio of mean squared errors follows exactly, labeled computed
    (ruling R3 of 2026-12-08T04:30:09Z, post hoc: PR-0.5);
  - out-of-sample R2 against a zero forecast, where the source reports the historical mean to be the worse benchmark
    on the rows of the counted effect (a statement about another sample, or a reason given for using a zero benchmark,
    does not cover them; ruling R12 of 2026-12-08T04:30:09Z, post hoc: PR-0.5): a lower bound on the R2 against the
    historical mean (the mean's larger squared error makes that
    R2 the larger), of fitted kind; a bound, not a value, so it may meet PR-5.4's conditions on a lower bound and a
    point estimate (its REFUTED condition and SUPPORTED's last clause) but never enters PES's median or meets a
    condition on an upper bound (the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5);
  - a Pearson information coefficient rho: rho |rho|, rho^2 with rho's sign (rho^2 is the R2 of the fitted forecast optimally rescaled: an upper bound on
    that forecast's own R2, of fitted kind); for a mean of per-date cross-sectional ICs, (mean IC)^2 with the mean IC's sign, never the mean of
    IC^2, as the R2 of the cross-sectionally demeaned target (kind k cross-sectional), multiplied by the target's
    idiosyncratic share of variance (about 0.56 at the pooled design's mean pairwise correlation 0.44) before it meets
    a raw-return SESOI;
  - a rank information coefficient rho_s: rho = 2 sin(pi rho_s / 6) (bivariate normal), then squared with its sign;
  - a directional hit rate p on a zero-mean target: rho = sin(pi (p - 1/2)), then squared with its sign. A reported hit rate is on
    a zero-mean target only if the source demeaned it, or reports its constant forecast's hit rate p0 on the same rows
    (then p - p0 + 1/2 is mapped, an approximation stated with the value), the constant being the one a no-skill model
    fitted to the training data forecasts (the training mean's sign; for a direction target, its majority class); a
    printed share of the evaluation rows in that class is its hit rate
    (ruling Q2 of 2026-12-10T22:53:54Z, post hoc: PR-0.5); otherwise it is not mapped: on the study's
    drifting target its no-skill train-mean predictor scored 0.5261 (its C.1), which would map to R2 0.0067, forty
    times SESOI_U2,1.
    Where the source shows neither the training data's mean sign nor its majority class, no constant forecast's hit
    rate is p0 and the hit rate is not mapped unless the source demeaned the target
    (ruling R3 of 2026-12-11T22:32:51Z, post hoc: PR-0.5);
  - a Sharpe-ratio increment with its baseline Sharpe ratio S at the effect's horizon: the PR-2.1 identity; a
    utility (certainty-equivalent) increment only where the source states its risk aversion gamma, through
    Delta(S^2) = 2 gamma Delta(CER);
  - statistics without one of these forms (decile spreads, Fama-MacBeth slopes), and information ratios against the
    market or any other benchmark (ruling (c) of 2026-12-04T01:35:00Z; post hoc for every effect cataloged before it:
    PR-0.5): not mapped; catalogued, excluded from
    PES. No horizon conversion: an effect enters PES only at the grid horizons within its class's tolerance.
- **PR-2.4 How each verdict uses them** (refining the plan's Part 1.2):
  - share verdicts (Part 3) use SESOI_u,h: per use case U1 and U2 on return targets, U3 on volatility targets;
  - F is T1.2's 80%-power level under the decision rule it is read for, never another: for E4's presence, the study's
    protocol (A.6 on one dataset, its outcome as PR-3.9 computes it); for a use case's absence claim (PR-1.3) and for
    Part 3's REFUTED, that use case's own test as PR-1.3 states it (its alpha, its Holm level over the eight horizons,
    its replication rule, its lag rule; for U1, whose own test's null boundary is the break-even SESOI_U1,h itself, where it passes at about its size, so that its floor cannot fall below SESOI_U1,h, the same test on the gross, before-cost block return; for U5, the test of the use case whose SESOI_U5,h it takes; for U3, PR-2.1's F_U3), since a power measured for one test does not license an absence claim made
    with a less powerful one (for U3, F is PR-2.1's F_U3: PR-0.7 (10));
  - E4's presence, per use case: SUPPORTED for u at h when the fitted-model floor F_h (T1.2, 80% power, in-span
    structure; on each dataset the lowest floor among the study's own configurations as it ran them (its carried rows
    on return targets, the positive control on volatility targets) decides, the verdict given per dataset, its interval
    widened by Bonferroni over the K configurations compared, K stated; the others, every configuration L5 adds to T1.2
    (PR-3.2) and the floor at the harness's lag alone reported) exceeds
    SESOI_u,h with its bootstrap interval above it under PR-3.9's outcome and under the harness-lag outcome alone; REFUTED when the interval, under PR-3.9's outcome, lies at or below it; otherwise
    INCONCLUSIVE. F_h is also reported against PES_h,k, which decides nothing. This replaces the plan's E4 row's
    "plausible effect size (L1)": under Q6 the size that matters is the use case's (PR-0.7 (2));
  - E5's presence uses SESOI_u,h and the screened effects themselves, never PES_h,k (PR-5.4); PES is reported beside
    it;
  - T1.2's injected levels include every SESOI_u,h and every positive PES_h,k (PR-2.2), beside the plan's grid;
  - S reports for each (u, h) whether PES_h,k < SESOI_u,h, with PES's kind (PR-2.3): for a population-kind PES, the
    literature's typical effect would not meet the use case's threshold; for a fitted-kind PES, only that the
    literature's fitted models' effects did not.

---

## 3. Explanatory-share verdicts (ratifying the plan's Part 1.2)

- **PR-3.1 The statistic.** For a cause and a use case u, Delta is the cause's effect on a statistic theta per cell:
  on return targets (U1, U2), pooled R2 against the train mean; on volatility targets (U3), theta = 1 - r0, r0 the
  ratio of the model's mean QLIKE loss (PR-1.3) less the proxy's noise floor NF_h (PR-2.1: ruling (d) on the noise-corrected scale as the L2 note's D4.3 reads it, by the Overtoad's
  ruling of 2026-12-05T10:01:10Z, post hoc: PR-0.5) to that of the per-ticker train-mean variance forecast
  less NF_h (PR-1.3's third
  baseline, the volatility counterpart of the train mean) on the same rows, the study's |y| cells (the positive
  control, F.1's raw-input rows) included, their forecasts converted as PR-1.3's U3 metric converts them. Each enters
  as its skill part, theta+ = max(theta, 0), before any contrast is taken, so that a correction that only removes
  variance from a cell without skill (theta at or below 0 before and after) contributes 0 however large its change in
  theta (PR-3.3). Each share has one decisive Delta: where Part 7's factorial crosses the cause, its main effect there
  (PR-7.4); otherwise the paired change from the study's cells to the cells with that one correction, on the carried
  rows' cells that no other correction touches, decided on the confirmation cells as PR-7.4 decides (the development
  cells reported beside). A cell where two or more corrections apply (for example an N8 cell at d 24 or d 32 whose
  columns LD also corrects) enters the factorial if L5's pre-registration adds it, and is otherwise reported without a
  share (the plan's Part 1.2). Every other recomputation (LD's beyond the factorial, PR-4.4; N8's, PR-6.5) is
  reported beside the share with its interval and decides none. Delta's interval comes from a stationary block
  bootstrap over dates, applied jointly to all cells (the development datasets share dates; the study's A.4) over one
  frame, the union of the cells' eval dates in calendar order, each replicate scoring every cell on the rows it holds
  at the drawn dates (a cell's replicate size varies with its share of the frame: D's two windows, C1 and C2's
  2015-2022 and C3's later dates), with a mean block length fixed by rule, not chosen: b = max(2h, 15, b_PW), b_PW
  being Politis and White's automatic choice (with its 2009 correction) on the per-date loss differential of the
  as-run cells, computed before any corrected cell is read; the interval used is the wider of those at b and at 2b.
  B = 2,000 (10,000 where a Holm level, PR-3.4, needs a tail beyond the 1st percentile), percentile intervals. A mean
  block of h captures about 0.73 of an h-overlapping target's long-run variance, and a block of 7 only 0.13 to 0.46 of
  a loss differential with the study's volatility autocorrelation (two-component autoregressions fitted to its F.1:
  ACF(1) up to 0.68, ACF(20) 0.06 to 0.13; review round 1, PS-9), the dependence that took the positive control from
  20 of 20 datasets at lag 7 to 7 at lag 30.
- **PR-3.2 The margin and the floor.** For U1 and U2, m_u is T1.2's mean of theta+ over its repetitions at an
  injected effect of size SESOI_u,h minus its mean at an injected 0, and F is T1.2's 80%-power floor under the test
  PR-2.4 names; both are taken on the cell's as-run configuration and dataset (h = 1 for the study's cells, which all
  use the next-day target) and for the signal structure the cause would hide: the in-span linear structure for E0, E1
  and E3 (on LD's ruled columns for a corrected level, and for E3 at either DATA level: the plan's Part 10 reads
  E3's share only from T1.2's run on LD's ruled columns) unless L5's pre-registration names another for the cause
  before any T1.2 result is read, and for E5 each standard predictor's own (PR-5.5). For a Delta averaged over cells
  (Part 7), m_u and F are averaged over the same cells with the same weights, a censored floor (above T1.2's top level, PR-3.6) in any of them making the averaged F censored, at or above SESOI_u,h. Where m_u's Monte Carlo 95% interval
  reaches 0 (the fitted model does not respond to an effect of that size), PR-3.3 uses SESOI_u,h in place of m_u and
  takes F as above SESOI_u,h. Where T1.2 did not run a cell's configuration (for example the factorial's d 32 level,
  N8's sweep cells), m_u and F are unmeasured there: PR-3.3 uses SESOI_u,h in place of m_u, and the share can be only
  SUPPORTED or NOT MEASURABLE. L5's pre-registration adds to T1.2 every configuration whose share is to be judged (the
  factorial's carried rows at d 32 on N3's reference memory, gate G1; E5's standard predictors, PR-5.5). For U3, m_U3
  and F_U3 are PR-2.1's.
- **PR-3.3 The four values.**
  - SUPPORTED: the one-sided lower bound of Delta (on theta+, PR-3.1) at Holm's level (PR-3.4; 95% for a share alone
    in its family), in the direction that restores skill, exceeds 0 and its point estimate is at least m_u. A change that only moves theta
    toward 0 from below removes variance, not missing skill (the study's C.1: "it is entirely the removal of
    variance. It is not skill"): it is 0 on theta+, and its change in theta is reported beside the verdict as
    VARIANCE ONLY, never as a share. A change in an A.6 confirmation outcome (consistent skill on two of C1 to C3 at
    one look-back, PR-3.9), or in the use case's own fit-for-purpose outcome (PR-1.3), of a carried or re-selected row
    is also reported beside the verdict and decides nothing by itself: A.6 is no use case's threshold (Q6), a flip
    has no direction, target or size, and near the boundary it is a draw of noise (the study's row (a), on the volatility
    target |y| with raw inputs, passed A.6 on 9 of 12 D datasets at R2 +0.0001: its F.1).
  - REFUTED: two one-sided tests reject at Holm's level over the family PR-3.4 names (each share's TOST p-value the larger of its two one-sided p-values; alpha 0.05 for a share alone in its family), the 1 - 2 alpha_j interval of Delta (on theta+) lying within
    (-e_u, +e_u), where the margin e_u is the lower end of m_u's Monte Carlo 95% interval (for U3, m_U3 itself), below
    the change T1.2 measures as the plan's Part 1.2 asks; and F is measured and below SESOI_u,h.
  - INCONCLUSIVE: F is below SESOI_u,h and neither of the above holds.
  - NOT MEASURABLE: F is at or above SESOI_u,h or unmeasured, and the result is not SUPPORTED. An unchanged result is
    never REFUTED here.
- **PR-3.4 Per use case.** Each share verdict is given for U1 and U2 (or U3 for volatility), in Q6's order. Within a
  use case, the SUPPORTED bounds of every share Part 3 judges (E0, E1, E3 and their interactions) form one family,
  each taken at Holm's level (the bootstrap quantile at alpha / (k - j + 1) for the j-th smallest of k p-values): at
  h 1, where m_u is near 0 (SESOI_U2,1 is 0.00017), SUPPORTED is otherwise a nominal 5% significance test per cause.
  U5's verdict is computed by the same rules with SESOI_U5,h, the smaller of U1's and U2's, not chosen between their
  verdicts: the four values have no order of strictness, and a smaller SESOI makes SUPPORTED easier and REFUTED
  harder. U4's evidence is the known-outcome benchmarks, judged by their own criteria (E1's: PR-6.6).
- **PR-3.5 Presence is separate.** A cause can be present and explain nothing. Presence verdicts follow each row of
  the plan's Part 1.2 as Parts 4 to 6 and PR-3.8 make them computable.
- **PR-3.6 E6's ratio rule** (the plan's Part 1.2's E6 row) is ratified as written, with the censored case it leaves
  open: SUPPORTED when the fitted model's 80%-power R2 is at least 2 times the shrunk oracle's with the bootstrap
  interval excluding 2; REFUTED when at most 1.25 times with the interval excluding 1.25; otherwise INCONCLUSIVE.
  Where a floor lies above T1.2's top level (censored), the ratio is a bound: SUPPORTED when the shrunk oracle's floor
  is measured and the fitted model's is censored at a level at least twice it; otherwise, with either floor censored,
  NOT MEASURABLE.
- **PR-3.7 Conflicts.** Conflicting results are reported side by side, never averaged into a verdict (the plan's
  Part 11).
- **PR-3.8 Rules of the plan's Parts 1.2 and 10 ratified as written** (their values, tests and lag sets stay L5's:
  PR-0.2):
  - E2's and E7's presence and share rows, E3's presence row, and E4's and E6's share rows (E3's share is Part 3's:
    PR-0.7 (15)); their margins, E7's alpha and its drift size are L5's (this file's Part 9);
  - each row's stated default is the prior its verdict is read against (the plan's Parts 1.2 and 11);
  - where no design reachable in process brings the floor below SESOI_u,h, E4 and E5 are reported jointly for (u, h)
    as not separable with this data, and the recommendation is the one right under both (the plan's Part 1.2);
  - from the plan's Part 10: a negative control's pass rate is at most the test's size; the Newey-West machinery is
    calibrated on each configuration's centred, block-bootstrapped loss differential (mean block length at least its
    dependence length, h for an h-session target: a floor, met by PR-3.1's b, at least 2h, computed by PR-3.1's rule
    before the calibration runs; the calibration runs at b and again at 2b, because a block of only h keeps about 0.73
    of an h-overlapping target's long-run variance: PR-0.7 (17)) and rejects there, at b and at 2b,
    within Monte Carlo error of nominal; T1.2's known outcomes (the fitted model's power at most the shrunk oracle's;
    the null arm's rejection rate at most the nominal size plus three Monte Carlo standard errors; the oracle arm
    reproducing the study's `s04_power.json` on its seed); T1.3's outcome, the ratio of the model's mean R2 to the
    oracle's over the same series with a paired series-resampling bootstrap, never a mean of per-series ratios; T2.1's
    outcome, the paired K1-against-model difference set against the seeds' spread, with as many seeds as a
    two-one-sided-tests power calculation needs (at least three); T3.4's arm-by-arm reading; each pooled-design floor
    compared with the SESOI of its own kind (SESOI_u,h set against the arm of that kind: the idiosyncratic arm for
    cross-sectional effects, the common arm for market-wide ones, each arm's floor also reported against the PES_h,k
    of its kind, which decides nothing: PR-2.2, PR-2.4); no level, repetition or configuration added after a result is read
    except as a logged deviation; every run reported.
- **PR-3.9 A.6 outcomes.** Wherever this file reads an A.6 outcome (PR-2.4's floor for E4, PR-3.3, PR-4.6, PR-6.5,
  PR-7.4), `dm_t` is computed at the harness's Newey-West lag as the study ran it (7 on its cross-validation pools, 4
  on a 176-date held-out partition: its A.6), at lag 15 and at lag 30 (its F.1), and at h > 1 by PR-1.2e's rules. An
  outcome is skill only where it holds at the harness's lag and at lag 15, and a flip is a change in that outcome; the
  harness-lag outcome alone reproduces the study and is reported beside it, as is the lag-30 outcome (the study's J.1
  B1 and I.3 item 9: its positive control held at lag 7 on 8 of 8 confirmation sets, at lag 15 on 4). Wherever a rule
  asks for two of C1 to C3 (A.6, PR-1.3, PR-5.5), C3 holds two universes (its A.6) and counts only where both do, at
  the same look-back (for a p-value, the larger of the two universes').

---

## 4. E0 and LD: the dataset audit's rules

- **PR-4.1 Defect.** A failure of LD1 to LD6 on a column, or on the target, that a study cell used. Each defect is
  located by ticker, column and row range. LD7 and LD8 never fail: they go to S as caveats. A data finding of L2's D1
  bears on E0 only once LD's checks confirm it (the plan's E0 row names LD and L2).
- **PR-4.2 Check tolerances** (applied per archived dataset; every threshold is fixed here):
  - LD1: a fundamental column changing between consecutive rows by a factor of at least 1.2, or at most 1/1.2, is a
    step. A step is a split-adjustment defect when its factor is within 5% of the reciprocal, or of the ratio, of a
    split recorded for that ticker in the cache within the 130 sessions before it (the filing lag). A column computed
    from a share count, `market_cap` (`close` x `total_shares`: juniper-data 0.17.1's `generator.py` line 922, with
    `close` split-adjusted), is tested on its implied share count `market_cap / close`: its row-to-row factor divided
    by that row's `close` ratio, for the step and the 5% test alike, so that an ordinary price move is never a step;
    and it is also defective wherever the share count it is computed from is, its correction checked on the implied
    count (PR-4.3). Its raw steps carry their session's price move: of the plan's Part 3.3 steps (`total_shares` /
    `market_cap`: AAPL x3.976 / x3.754 on 2020-10-30, NEE x4.002 / x3.963, NVDA x4.013 / x4.219 and x9.972 / x9.762,
    AMZN x20.026 / x22.101, GOOGL x19.852 / x21.372), the raw `market_cap` factors of AAPL, NVDA 2021, AMZN and GOOGL
    lie 5.5% to 10.5% from their splits' ratios (implied moves -5.6%, +5.1%, +10.4% and +7.7%), so a raw test would
    list, not rule, four of juniper-data#562's six `market_cap` steps; the implied factors equal the share steps, all
    within 0.74% of their ratios, so LD1 rules all six steps in both columns. Distributions (spin-offs recorded as
    fractional splits, as for HON and MRK) never scale a share count. Other steps are listed, not ruled defects
    (issuance and buybacks are real).
  - LD2: a share count or market capitalisation at or below 0, or a share count below 100,000 (juniper-data's
    placeholder bound), is a defect, listed with its rows, as is a `days_since_report` of 0 on a row that no filing
    precedes (under `fundamentals_fill: zero`, juniper-data 0.17.1 zero-fills it on the same rows as the share count:
    `generator.py` lines 934 to 936). A filing-derived value repeated over more than 130 sessions is listed as stale;
    it is a defect only where the cache holds a later filing inside the run.
  - LD3: the meta is present and its `checksum` equals the registry's; every split LD1 locates is present in
    `split_ratio`; every dividend shown by a `close` against `adj_close` return difference above 1e-5 is present in
    `dividend` (the archive's non-dividend differences reach 1.005e-6, NVDA 2015-06-17, while ten NVDA dividends from
    2023-09-06 on, twelve cache rows over two files, differ by only 4.7e-5 to 9.2e-5: figures review round 1's lane PT measured by
    reading the study's archive in memory before this file was pushed, PT-6, so 1e-5 was set knowing them and LD4's
    `adj_close` leg is already known to pass at 5e-6 on every non-dividend row; LD3 recomputes both ranges and reports
    them beside its result). A missing action is a defect of that column.
  - LD4: the target recomputed from the cache equals the stored one within 1e-6 absolute (float32 stores a log return
    below 0.3 in magnitude to within about 2e-8). The `close` and `adj_close` log returns differ by at most 5e-6
    except on ex-dividend rows, which are the rows LD3 identifies (a difference above 1e-5), not the rows the
    dataset's own `dividend` column marks (else a dividend missing from that column, an LD3 column defect, would also
    fail LD4 and exclude the whole dataset); a row whose difference lies between 5e-6 and 1e-5 fails. The 5e-6
    tolerance's derivation (the cache's stored precision at its smallest split-adjusted price) is written with the
    check before it runs; if it gives a bound above 5e-6, LD4 does not run until a new version (PR-0.5) states the
    derived bound. OHLC consistency holds within one unit of the cache's last stored digit: high >= max(open,
    close), low <= min(open, close); every price and volume positive.
  - LD5: every gap of more than one business day between consecutive sessions is an exchange closure recorded in a
    calendar fixed before the check runs (the NYSE's holidays and unscheduled closures, committed with the check with
    its source and sha256), and no session is duplicated.
  - LD6: `days_since_report` >= 0 on every row. No value uses a row later than its own (each column recomputed from
    the cache with its stated window); the 52-week columns' warm-up rows (fewer than 252 sessions of history) and
    constant columns (`cost_basis`) are listed, not ruled defects.
- **PR-4.3 Rulings** (the plan's Part 5A, ratified):
  - a column is EXCLUDED where an LD1, LD2, LD3 or LD6 defect touches a train or eval block and no exact in-process
    correction exists;
  - it is CORRECTED where one exists and passes its own check (no LD1 step remains, and the corrected value is within
    2% of the next post-action filing);
  - it is USABLE otherwise;
  - a dataset is EXCLUDED where LD3's checksum, LD4 or LD5 fails;
  - rulings are written into the LD note before any recomputation is read.
- **PR-4.4 Recomputation.** Each touched cell is first reproduced bit for bit through the harness against its stored
  fold r2. A cell that does not reproduce is NOT REPRODUCED, reported and excluded from E0's share. Then it is
  recomputed with the corrected or dropped columns, with the same folds, readouts and seeds. Both runs keep each
  eval row's prediction and train mean, so that PR-3.1's bootstrap can be computed (the study stored no per-date
  losses: the plan's Part 7).
- **PR-4.5 E0's presence.** SUPPORTED when at least one defect (PR-4.1) exists; REFUTED when every audited column and
  the target pass LD1 to LD6.
- **PR-4.6 E0's share** follows Part 3 on one Delta (PR-3.1): the factorial's DATA main effect (Part 7) where the
  factorial crosses DATA, otherwise the paired change on the carried rows' cells LD recomputes; LD's other
  recomputations (PR-4.4) are reported beside it. The A.6 outcomes reported beside it (PR-3.3) are the carried rows'
  (re-selected on D if the correction changes D's ranking). A single development cell's A.6 flip is reported but
  decides nothing: the study ran 302 configurations on D, and only the confirmation sets correct for that (its A.6).
- **PR-4.7 Anomalies explained** (reported beside the share, not as it): C.3 mechanism 3 is explained when, with the
  correction, fold 2's r2 is at least -1 (no blow-up, as the plan's N8 row and PR-6.5 define it; the study gives no
  numeric definition, and mechanism 3's fold scored -10.8) and, unless the correction drops the column, the largest
  eval |z| of the `total_shares` memory columns falls by at least a factor of 10 (below 82.3; trend-driven covariate
  shift, the study's mechanism 2, can leave |z| above 10 without any defect: its d 2 probe reaches 71, 32 and 12 on
  `week52_low` and `days_since_week52_high` in folds 0, 1 and 3, though its largest, 86, is `market_cap` in fold 2,
  where AAPL's split step lies:
  `reports/2026-12-01_lmu-equities-skill-study/probes/gcv_abstention_aapl2017lb64_d2_thetaauto.json`); where the
  ruling drops the column, PR-7.1's placebo arm must instead leave fold 2's r2 below -1. F.1's megacap5 raw-input
  volatility failures (R2 -2.20 and -2.56) are explained when their corrected R2 against the train mean exceeds 0, and
  partly explained when it rises by at least half the distance to 0; where the correction drops a column, each
  condition must also hold of the ruled arm against PR-7.1's placebo arm (dropping a clean raw column also removes
  variance under linear/gcv).

---

## 5. E5 and L1: eligibility, the screen and the literature rules

- **PR-5.1 Eligibility** (fixed before searching). Admitted: peer-reviewed articles, preprints (arXiv, SSRN, NBER),
  documentation, competition reports, and books for L2's "textbook consensus" (never for E5 or PES). Only sources with
  an out-of-sample evaluation bear on E5 or PES. Blogs and vendor material are catalogued for discovery only. A review or survey is admitted under its type (an article or a preprint) and coded
  discovery only at every stage, title, full text or catalog: it finds primary sources and bears on E5 or PES only
  through them (the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5). Equities
  (stocks, portfolios, indexes) bear on E5 and PES; other asset classes are catalogued for RQ3 and RQ5 to RQ8 only,
  never for E5 or PES.
  A rule fixed before the evaluation data, with no parameter estimated or chosen on them, evaluated on them, is an
  out-of-sample evaluation (ruling S1 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
  A rule whose parameters the source does not state is not shown fixed before the evaluation data
  (ruling A2 of 2026-12-11T22:32:51Z, post hoc: PR-0.5).
- **PR-5.2 RQ9's screen.** Each effect a source reports (a return or volatility effect, skill or a null) is screened
  on its own grades, and passes when they have no
  FAIL and at most one UNCLEAR, and S1 and S2 are PASS. S1 and S5 grade the claim the counted effect rests on, S2 the
  inputs of the counted specification (S3 and S4 keep the source's one grade, as the counts the Overtoad was shown did: the Overtoad's ruling of 2026-12-05T10:01:10Z), so a source's separate trading claim does not fail its statistical
  effect (graded per claim, not per source: the Overtoad's ruling of 2026-12-04T07:21:04Z; post hoc for every effect cataloged
  before it: PR-0.5):
  - S1: the evaluation period follows the estimation and model-selection period (walk-forward or held out), with no
    tuning on it.
    S1 grades how a specification's architecture and settings were chosen; a later release date alone is not a failure
    (ruling R2 of 2026-12-08T04:30:09Z, post hoc: PR-0.5);
  - S2: point-in-time inputs (no value used before it was published; a pretrained model's training data are inputs,
    PASS only where they provably end before the evaluation period begins, through a stated cut-off or a release
    before it, FAIL where they reach into it, and UNCLEAR where the cut-off is undisclosed: the Overtoad's ruling of 2026-12-05T10:01:10Z,
    post hoc, PR-0.5).
    An input is shown available at forecast time only if its time stamp precedes the forecast time and any estimate it
    depends on (a principal component, a fitted conditional variance) uses data before the forecast date; a stated
    one-period lag alone shows neither; not shown is UNCLEAR (ruling R7 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).
    A revised (current-vintage) value of an input is not shown available at forecast time unless the source shows the
    vintage used; a filter, screen or normalization estimated over the sample is an estimate the input depends on,
    except an affine rescaling that a regression with an intercept leaves without effect on its forecasts
    (ruling Q5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
    The membership of the cross-section a predictor is computed from, however chosen, is not an estimate the input
    depends on (ruling R2 of 2026-12-11T22:32:51Z, post hoc: PR-0.5).
    Where PR-2.2 counts the median over a source's reported specifications, S2 grades every specification the median
    is taken over, and the worst grade (FAIL over UNCLEAR over PASS) is the unit's
    (ruling R1 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).
    A sentiment lexicon or other scoring rule built by others from text is a pretrained model: PASS only if it was
    published, or its corpus ends, before the evaluation period begins; UNCLEAR if neither is stated
    (ruling R6 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).
    For a pretrained model re-trained or re-issued at dates inside the evaluation period, the cut-off is read per
    forecast: each forecast's model state must have a stated cut-off before that forecast's target window
    (ruling R2 of 2026-12-08T04:30:09Z, post hoc: PR-0.5), so that for such a model (a lexicon re-issued inside the
    evaluation period included) ruling (i) and ruling R6 read each forecast's target window in place of the
    evaluation period;
  - S3: survivorship handled (a universe fixed ex ante, or delistings included).
    Individual stocks a source names without a stated ex-ante selection rule, listed at its writing and evaluated over
    an earlier period, are survivors used back in time: FAIL. A set drawn from a stated source without a stated rule,
    its members not named, is UNCLEAR (ruling R8 of 2026-12-08T04:30:09Z, post hoc: PR-0.5);
  - S4: the number of specifications tried is reported or bounded;
  - S5: an economic claim includes transaction costs (NOT APPLICABLE to a statistical claim, counted as neither FAIL
    nor UNCLEAR).
- **PR-5.3 Independence and replication.** Two effects are independent when their sources share no author; authors are identified by ORCID where the sources give one, otherwise by full name, given and
  family, so a shared family name alone is not a shared author (the Overtoad's ruling of 2026-12-05T10:01:10Z; post hoc: PR-0.5).
  Replicated means at least two independent effects.
- **PR-5.4 E5's presence**, per use case u in {U1, U2} and horizon h (E5 concerns return targets):
  - SUPPORTED for (u, h): at least two independent (PR-5.3) eligible screened effects in setting classes 0 or 1 at h,
    the standard REFUTED asks; their median below SESOI_u,h; at least one of them with a one-sided 95% upper bound, reported or
    derivable from a reported standard error or t statistic of that same statistic (never a nested-model test's t,
    which tests another null), below SESOI_u,h if it is of population kind, and, if it is of fitted kind (PR-2.3),
    below m_u on the pooled design at h (PR-3.2; the smallest over T1.2's configurations there whose m_u has a Monte Carlo 95% interval above 0, never SESOI_u,h in its place: where none has, no fitted-kind effect meets this condition), a well-powered null
    relative to the use case; and no eligible screened effect in classes 0 or 1 at h with a one-sided 95% lower bound above 0
    and a point estimate at or above SESOI_u,h;
  - REFUTED for (u, h): at least two independent eligible screened effects in classes 0 or 1 at h with one-sided 95% lower
    bounds above 0 and point estimates at or above SESOI_u,h;
  - UNDETERMINED otherwise, including when no eligible source exists.
  The verdict does not depend on PES, so the literature's median cannot decide E4. Its 95% bounds are one-sided, as
  PR-1.3's tests and PR-5.5's are (ruling (b) of 2026-12-04T01:35:00Z; post hoc for every effect cataloged before it:
  PR-0.5).
- **PR-5.5 E5's share** (measured by L5 in Phase 3) follows Part 3. Each standard predictor of T3.1, T3.3 and T3.4
  is judged at its own floor and its own m_u (T1.2 run for that predictor on the pooled design, PR-3.2), never the
  LMU's, and never at the oracle's bound, which is reported beside: it bounds every fitted model's floor from below,
  so it would license a null the predictor's own test cannot see (PR-2.4; PR-0.7 (9)). T3.3's rank IC is mapped to R2
  by PR-2.3 before its m_u applies. The predictors support E5 when every predictor's floor is below SESOI_u,h and
  every predictor's one-sided 95% upper bound of theta+ lies below its m_u (equivalence decides; no failed
  superiority test is needed, and Holm, which makes failing easier, has no part in it). E5's share is refuted when a
  predictor's one-sided 95% lower bound, at Holm's level across the predictors, exceeds 0 with a point estimate at
  least its m_u, replicated as U2's claims are (PR-1.3), the same practical margin supporting asks; or when
  replicated, screened skill in classes 0 or 1 at h (PR-5.4's REFUTED condition) is skill the model fails to reach on
  the same target (the plan's E5 row): the model's one-sided 95% upper bound of theta+ on the pooled design at h lies below the smaller of those effects' 95% lower bounds, mapped by PR-2.3, a fitted-kind effect compared with the model's theta+ and a population-kind one with T1.2's mean theta+ for the model at that injected level. Otherwise INCONCLUSIVE, or NOT MEASURABLE where a floor is at or above
  SESOI_u,h.
- **PR-5.6 Claim discipline** (the plan's Part 6, ratified): a source enters the bibliography only after a raw fetch
  (curl or an API), its sha256 and text extraction kept under `tmp/`; every claim carries a verbatim excerpt of at
  most 50 words with its locator; a script resolves every arXiv id and DOI exactly and fails on a mismatch of title,
  first author or year, or on an excerpt absent from its source's extraction; a claim without a verifiable excerpt is
  UNVERIFIED and cannot enter S.
  A copy at a location OpenAlex or RePEc lists, or on an author's own page, is an admitted route even when it reposts
  a publisher's PDF; its host, the host's owner and any download stamp are recorded with the entry
  (ruling R10 of 2026-12-08T04:30:09Z, post hoc: PR-0.5).
  The search log carries PRISMA 2020 counts; snowballing stops after two consecutive rounds that
  add no eligible source bearing on E5 or PES, each round complete or complete within its stated keyword filters (the
  Overtoad's ruling of 2026-12-08T04:30:09Z, which scopes the rule; post hoc: PR-0.5; PR-0.7 (21)):
  - Bearing on E5 or PES: an eligible source bears on E5 or PES when PR-5.1 lets it bear on them, that is when it
    reports its own out-of-sample evaluation of forecasts of an equity return target shown by the source (a stock's, a
    portfolio's or an index's return, its direction, or its price at a future date or its high or low over a window;
    rulings S3 and S8 of 2026-12-10T22:53:54Z, post hoc: PR-0.5) at a horizon within a factor 4 of a grid horizon
    (PR-2.2; H in sessions, an intraday horizon divided by the market's regular session length:
    ruling S4 of 2026-12-10T22:53:54Z, post hoc: PR-0.5), whether or not PR-2.3
    maps its statistic or PR-5.2's screen passes it; a source whose out-of-sample effects are all on volatility (E5
    and PES concern return targets: PR-2.2, PR-5.4) or on another asset class does not. It is line L1's protocol's
    rule from PR-5.1, "only equity sources (stocks, portfolios, indexes) with an out-of-sample evaluation"
    (`reports/2026-12-03_lmu-skill-reevaluation/l1/protocol.md`, section 1), with the return targets and horizons
    that PR-2.2 and PR-5.4 give E5 and PES. The catalog's `bears_on_e5` flag, which line L1's part 3 counted toward
    the rule (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`,
    Part 1.3; `reports/2026-12-03_lmu-skill-reevaluation/l1/prisma.json`, `stopping_rule`), does not follow this
    definition in round 3, where it marks 5 of the round's 17 additions and leaves out return studies whose
    statistics PR-2.3 does not map, so every addition is flagged under this definition before its round is counted.
    A horizon the source never states is not shown within a factor 4 of a grid horizon; the source is cataloged with
    its claims and does not bear on E5 or PES (ruling S2 of 2026-12-10T22:53:54Z, post hoc: PR-0.5);
  - Complete: a round counts toward the rule only when it is complete or complete within its stated keyword filters.
    It is complete when every candidate of each of its seeds (each reference and each citer; the round's seeds as line
    L1's part-3 protocol defines them: `reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md`, P3-8) has
    been screened at title level, and every record kept at title level has been assessed in full text (cataloged, or
    excluded with a full-text code) or logged as not retrievable with the routes tried, no record being left
    budget-coded (E-PRIORITY or E-BUDGET) or kept and never sought (P3-8).
    Round n + 1 snowballs from every source cataloged from round n's records, a review or survey backward only
    (ruling S6 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
    A record belongs to the round of the earliest round query that returned it
    (ruling S5 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
    An addition belongs to the round of the earliest round query that returned the record it was cataloged from
    (ruling S9 of 2026-12-10T22:53:54Z, post hoc: PR-0.5).
    A record kept at title level is assessed when a full-text decision resolves it as the same report as a cataloged
    source, with or without a file of its own (ruling S9 of 2026-12-10T22:53:54Z, post hoc: PR-0.5);
  - Complete within its stated keyword filters: a round meets the test above with each keyword-filtered forward set's
    candidates taken to be the citers that match the filter its logged query states, every one of them screened at
    title level (a first page or a most-cited subset of them does not suffice), and the citers outside the filter left
    unscreened (P3-8; line L1's note, Part 1.3).
    A keyword-filtered forward set counts toward completeness within its filters only with the count of all its citers
    logged at the time of its query (ruling S10 of 2026-12-10T22:53:54Z, post hoc: PR-0.5), or by a metadata query
    before its round is called complete, both times recorded and the outside count labeled an approximation
    (ruling A1 of 2026-12-11T22:32:51Z, post hoc: PR-0.5);
  - Reviews and surveys: a review or survey, coded discovery only (PR-5.1, ruling (m)), never counts toward the rule,
    whether it is cataloged or coded discovery only at title level and whatever another screen coded the same record:
    it bears on E5 or PES only through the primary sources it finds, which count when they are cataloged and bear on
    E5 or PES themselves, and a record coded discovery only at title level is not kept for full text, so it leaves
    its round's completeness unchanged;
  - Line L1's next step, after its part 4: one more budgeted part (about 4 hours: round 5's seeds and the kept records
    that can bear on E5 or PES first); then L5's pre-registration proceeds whatever the rule's state, with the
    coverage reported as a limit (the Overtoad's ruling of 2026-12-10T22:53:54Z, which amends the ruling of
    2026-12-08T04:30:09Z that L5's pre-registration waits for the scoped snowballing; post hoc: PR-0.5; PR-0.7 (22)).

---

## 6. E1 and L0: the implementation audit's rules

- **PR-6.1 Verdicts.**
  - FAITHFUL: the code computes what the clause states, within the numeric gates.
  - EXTENSION: the code adds what the paper lacks without changing what the paper defines, and the design record
    documents it.
  - DELIBERATE-OMISSION: the code omits a paper component, and a design-record citation makes the omission deliberate.
  - UNDOCUMENTED-DEVIATION: the code differs from the paper without such a citation, and is not wrong by its own
    documentation.
  - DEFECT: the code computes something other than its own documentation states, or other than the paper's
    mathematics where the code or its documentation claims the paper's behaviour for that item, or fails a numeric
    gate. A difference from the paper that the documentation states as the code's own convention, with no
    design-record citation, is an UNDOCUMENTED-DEVIATION.
  - DOC-DEFECT: a documentation statement is false while the code is not wrong.
- **PR-6.2 Skill relevance**, each grade stating its evidence:
  - HIGH: at the study's operating points, the difference changes the memory, the readout's inputs or outputs (its
    predictions) or the drive timing by more than N3's ADEQUATE gate (normwise or per column); or N8's rule (PR-6.5)
    finds a study statement changed; or it is an omission whose cost L4 or L5 must measure for E2 or E3.
  - MEDIUM: it changes those quantities by more than the FAITHFUL gate but within ADEQUATE at the study's operating
    points, or above ADEQUATE only outside them but inside a range the code documents as practical.
  - LOW: any other difference in what the code computes (for example one above the FAITHFUL gate only outside
    the study's operating points and within ADEQUATE in the documented range).
  - NONE: documentation only.
- **PR-6.3 Numeric gates** (the plan's Part 5, ratified):
  - N1: exact equality.
  - N2: equality in exact rational arithmetic for d 1 to 64, or a per-coefficient relative error of at most 1e-12 in
    float64; the theta' = 0 decoder checked at every order 0 to d.
  - N3: the normwise relative error of the step matrices against the extended-precision reference: at most 1e-12
    FAITHFUL, at most 1e-6 ADEQUATE, above 1e-6 DEFECT; where Ā underflows, the step's action is graded.
  - N4: the normwise and per-column signal-relative errors, against N3's gates. A column whose reference
    cross-window standard deviation is below 1e-8 of its feature's mean absolute level is reported as numerically
    constant, not graded. A cell's grade is the worst of its normwise and per-column grades over its inputs' columns.
  - N5: exact. The state at the readout is zero for an impulse at the readout step and non-zero for one at the step
    before; the gather equals the independent indexing exactly.
  - N6: the reference's error falls with d at fixed theta omega; the model's equals the reference's within N3's gates
    up to a d that is reported.
  - N7: descriptive tables.
- **PR-6.4 E1's presence.** SUPPORTED when a ledger row is a DEFECT graded HIGH, or a numeric check grades DEFECT at
  an operating point the study ran (N3 or N4 at a (d, theta, dt) of its cells), or one of L4's comparisons (C1 to C3)
  disagrees beyond N3's gates there, or one of L5's regression checks (T1.1, T1.4) fails its pre-registered tolerance
  (the plan's E1 row names L0, L4 and L5). Reported as "present, low relevance" when at least one
  DEFECT exists, every DEFECT is graded MEDIUM or LOW, and neither SUPPORTED nor REFUTED holds. REFUTED when every
  paper-clause row (P1 to P14) is FAITHFUL, EXTENSION or DELIBERATE-OMISSION, no
  DEFECT is graded above LOW, and every check and comparison passes its gate at every operating point the study ran
  (the plan's E1 row; DOC-DEFECT rows exempt: PR-0.7 (6)); otherwise, short of SUPPORTED, UNDETERMINED.
  DELIBERATE-OMISSION rows go to E2 (the plan's E1 row); an UNDOCUMENTED-DEVIATION goes to E2 where it omits or
  changes a component of the paper's architecture and to E3 where it changes the drive, the representation or the
  time units; O3 is credited as PR-7.5 says. None of them supports E1's presence.
- **PR-6.5 N8's statement-change rule** (fixed before any N8 number is read). Each cell is first reproduced bit for
  bit through the eigen route against its stored fold r2; one that does not reproduce is NOT REPRODUCED, reported and
  excluded. Both runs keep each eval row's prediction and train mean (PR-4.4). A study statement changes when any of
  these holds for the recomputation with the reference memory:
  - (a) an A.6 confirmation outcome (two of C1 to C3 at one look-back, PR-3.9) of a recomputed row flips; a single
    dataset's flip changes a stated count only when that cell also moves by (c)'s margin, a blow-up cell by the rule
    below (PR-4.6's reason: near the boundary `dm_t` crosses 2 for changes no rule would call material, and F.2's d 32
    cells average `dm_t` 2.67);
  - (b) for each d trend the study states (C.2's d sweep at RFF ridge 1.0 on returns; F.2's d sweep on volatility; the
    S4 and S4b d grids g04 and g05; S1's linear/gcv d sweep in g01, whose d 1 to 6 means its C.3 quotes), the
    12-dataset mean's argmax over d moves; or the sign of a difference between consecutive d values involving a
    recomputed d (24, 32, and any d N4's per-column grades add) changes, where the study states that difference's
    direction and the as-run and recomputed differences each exceed (c)'s margin (C.2's ridge-1.0 sweep is stated as
    "no monotone pattern": its consecutive differences are noise, and their signs carry no statement); or a stated
    comparison or count involving a recomputed d changes its count or direction (among them, F.2: "d 16 scores below
    the best of d 2 to 8 on 12 of 12 datasets"; "`dm_t` falls from +3.86 at d 1 to +2.67 at d 32"; "At d 32 AAPL drops
    to -0.0108 (2 of 4 datasets > 0)");
  - (c) a cell's cv_r2, or a 12-dataset mean, moves by more than max(0.005, 0.1 |cv_r2 as run|); pooled R2 against
    the train mean likewise; or any cv_r2, pooled R2 or 12-dataset mean crosses 0, reported with its size (the study's
    "none has cv_r2 > 0" and "approaches 0 from below and never crosses it": its C.1, C.2 and I.1).
  Cells with a C.3 blow-up (a fold r2 below -1) are compared by A.6 outcome and by the rank order of their fold r2,
  not by a cv_r2 difference: such a cell's statement changes when its A.6 outcome flips (PR-3.9), a fold crosses -1,
  or the five folds' rank order changes.
- **PR-6.6 E1's share** follows Part 3 on one Delta for U1 to U3 (PR-3.1): the factorial's MEMORY main effect
  (Part 7) and, where PR-7.5 credits it to E1, its ALIGNMENT main effect; N8's recomputations (PR-6.5) are reported
  beside it and decide no share. That share is judged against T1.2's floors in S (PR-3.2). A correction's change to a
  known-outcome result of L5 (T1.1, T1.4) beyond its pre-registered margin (the plan's E1 row) is E1's share for U4
  (PR-3.4), judged by L5's criteria.

---

## 7. The factorial (the plan's Part 11)

- **PR-7.1 Factors**, two levels each: DATA (as minted; LD-ruled: corrected or dropped columns; where a column is
  dropped, a placebo arm drops instead the USABLE column of the nearest level-to-spread ratio on the cell's train
  folds, and DATA's contrast is the ruled arm's minus the placebo arm's, since dropping any raw column also removes
  free directions, E6, and a large-scale input, E3); MEMORY (the eigen route; N3's reference memory); INPUT (raw
  levels; scale-free: the harness's `logrel` on return-target rows, `ret_range` on the positive-control row; `logrel`
  because it keeps all 15 columns, so that DATA's correction reaches the scale-free level, although the study's D
  found it worse than raw at linear/1000 and catastrophic under linear/gcv); ALIGNMENT (`previous`; `current`, as the
  harness implements it).
- **PR-7.2 Cells.** The carried rows (a), (c) and (d) (the study's G.1; (b) is (a)) and the positive-control row
  (`ret_range`, `current`, linear/gcv, target |y|), each on the 12 development datasets and the C1 to C3 datasets, at
  its own d (16) and at d 32; plus the anomaly cells (C.3 mechanism 3: AAPL 2017-2024, look-back 64, d 16, theta 21,
  linear/gcv; F.1's two megacap5 raw-input volatility cells: megacap5 2015-2022 look-back 32, R2 -2.201, and megacap5
  2017-2024 look-back 64, R2 -2.558, each linear/gcv, d 16, theta auto, `previous`, target |y|: the study's K26),
  which are crossed but enter no main effect: PR-4.7 reports them beside the share, not as it (the plan's E0 row: "Reported beside the share, not as it";
  they are named before any run, so leaving them out depends on no result of this arc). A factor that cannot act in a cell is
  dropped for that cell, and the cell's k is stated: DATA where LD rules every column the cell uses USABLE; MEMORY
  where the cell's eigen route is graded ADEQUATE or better by N3 and N4 on the cell's inputs (gate G1 already accepts
  such cells; at d 16 the eigen route's normwise error is near 2e-9, the plan's Part 3.3, above FAITHFUL's 1e-12, so
  the FAITHFUL test would keep MEMORY there and its near-zero contrasts would halve MEMORY's main effect by dilution
  alone).
- **PR-7.3 Outcome.** theta+ per cell (PR-3.1, primary), from pooled R2 against the train mean on the return-target
  rows and from 1 - r0 on the positive-control and other volatility rows, whose |y| forecasts enter QLIKE as PR-1.3
  converts them; return-target and volatility rows never enter one mean. cv_r2, R2 on |y|, `dm_t` and the A.6
  outcome are reported. Every run keeps its per-date losses, so that intervals can be bootstrapped.
- **PR-7.4 Estimation and test.** A factor's main effect is the mean, over the selected cells of one target kind
  (return targets for U1 and U2; volatility targets, the |y| rows included, for U3), of its level contrast on theta+
  (PR-3.1), averaged over the other factors' levels present in the cell, the mean running only over the cells in which
  the factor acts (a cell where it is dropped is listed and does not enter; the count of cells is stated). theta+ is
  bounded, so no catastrophic cell decides the mean: under linear/gcv the study found `logrel` catastrophic and
  `current` taking raw inputs' volatility cv_r2 from -0.934 to -11.70 (its D and F.2: both are PR-7.1 levels), and
  row (d)'s mean cv_r2 at -31,642 on `logrel` with `previous`, -113,106 on `logrel` with `current` and -295,856 on raw
  inputs with `current` (its D). A cell with a blow-up at either level (a fold r2 below -1) therefore enters with its
  theta+, which the blow-up makes 0 wherever it makes theta negative, and is not dropped, so that which cells enter
  never depends on their results; such cells are counted, and their A.6 outcomes and fold-r2 ranks (PR-6.5's rule)
  are reported beside the mean. Two-way interactions are reported, and higher ones when k >= 3. Intervals by PR-3.1's
  joint date-block bootstrap. Verdicts by Part 3, on the confirmation cells (C1 to C3); the development cells'
  contrasts are reported beside them, since row (a) and the positive control were chosen on D (among 302
  configurations and among its variants) and a contrast on the cells that selected them regresses toward their means
  (PR-4.6's reason).
- **PR-7.5 Credit.** DATA is E0's share, MEMORY E1's, INPUT E3's; ALIGNMENT is E1's if L0 grades O3 a DEFECT and E3's
  otherwise, never both; a cause credited with two factors has one share per factor, each judged by Part 3 on its
  own main effect and each in PR-3.4's family (PR-3.1's one decisive Delta, and PR-6.6's, is per factor). Interactions are joint shares, each judged by Part 3 on its own contrast with the larger of
  its two causes' m_u and credited to neither cause alone; PR-3.7's rule against averaging applies across lines and
  estimands, not to PR-7.4's pre-registered average over cells.
- **PR-7.6 Timing.** L5 runs the factorial in Phase 3, after gates G1 and G2; its numbers are duplicated (the plan's
  Part 4.4).

---

## 8. Script integrity for LD, L0 and L1

- **PR-8.1** Each LD, L0 and L1 script holds as a constant the sha256 of the version of this file it was written
  against (v1.0 first: PR-0.3), refuses to run on a mismatch, and records it, with the version, in every output.
- **PR-8.2** In-process runs activate the pinned environment first (`util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py`,
  checked against `reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json`; both are named here, since the
  plan's Part 4.3 names neither, and both lie outside this review). It does what the plan's Part 4.3 asks: the pinned
  0.6.0 model source (`tmp/reeval/pins/`) first on `sys.path`, and a refusal on any sha256 mismatch of the imported
  model files, of the juniper-recurrence 0.8.1 wheel's `_folds.py`, `routers/crossval.py` and `_readout.py`, and of
  the study harness. The runs use `JuniperCascor1` (Q7's Phase A) until Q7's Phase C parity check passes (the move is
  logged: Part 10), run with `PYTHONDONTWRITEBYTECODE=1` and `-B`, record their environment, and write the sha256 of
  every output.
- **PR-8.3** Phase 1 reads no result against a Q6 value (PR-0.4), and no LD, L0 or L1 result is read, by its own
  line or another, before this file is pushed (PR-0.3).

---

## 9. What L5's pre-registration must still fix (Phase 2)

By the rules above, before any L5 run, and beside (never instead of) what the plan's Part 10 requires of it (each
comparison's minimum detectable difference, the configurations fixed in advance or chosen on a named validation
split, the joint analysis of overlapping datasets, the duplication rule, the deviation log, and PR-3.8's rules): the
SESOI_u,h values (PR-2.1, from the ratified Q6 parameters) and the PES_h,k values (PR-2.2, from L1's catalogue); each
comparison's test, within the null and the routes PR-1.3 fixes for U2, and its Newey-West lag set (L2's D4 rulings within PR-1.2e);
U1's declared look-back and, for a claim on the pooled design, its replication route (PR-1.3); the Monte Carlo design
of T1.2 and T1.3 (levels including every SESOI and every positive PES, repetitions, seeds, stopping rule, budget),
with T1.2 extended to every configuration whose share is judged and to E5's standard predictors (PR-3.2, PR-5.5),
and any signal structure other than the in-span one that a cause is judged on (PR-3.2); the margins of E2, E3 and E7,
E7's alpha and drift size; the known outcomes and tolerances of tier 1 and tier 2; the multiplicity control across
the primary comparisons (Holm); the negative controls; the decision rules mapping L5's outcomes to the verdicts of E2,
E3, E4, E6 and E7, within Parts 2 and 3.

Added by v1.1, post hoc (PR-0.5): NF_h, the proxy's noise floor that SESOI_U3 removes, with its estimator and its
values per ticker, recorded before any U3 result is read (PR-2.1; ruling (d) of 2026-12-04T01:35:00Z); and, by the
Overtoad's ruling of the same time on L0's open points, the readout's correction (L0's J6: the intercept-only fit
when GCV prefers it) as a one-change arm of L5's design, labeled post hoc wherever its result is used (PR-0.7 (19)), its
result reported beside E1's share and not counted in it (PR-6.6 unchanged: the Overtoad's ruling of 2026-12-05T10:01:10Z), and E1's and E3's shares computed under both readings of L0's P4, for S to report both: the ledger's,
which is primary (P4 an UNDOCUMENTED-DEVIATION, so ALIGNMENT is E3's: PR-7.5), and the other (P4 a DEFECT, so
ALIGNMENT is E1's), reported beside it and deciding no share. PR-6.6 and PR-7.5 stand.

Carried by v1.2 for L5's pre-registration to fix, as carry items and not rulings (each found after the results it
comes from had been read; neither changes a rule here): which value an own-ticker median takes for an effect whose
mapped R2 is that of the cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them, the
value as mapped or that value multiplied by the target's idiosyncratic share, as PR-2.3 multiplies it before it meets
a raw-return SESOI (line L1's part-3 result review, C3-16:
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`, Part 5; no cell's
state moves through it); and, for T1.1, line L4's finding that Figure 3's rising error is the paper code's read
misalignment, so that a comparison of a fitted readout with the analytic decoder with C4's calibration reads each
delay at its sample's center (rho = (s + 0.5)/theta under equation (4)'s drive, (s - 0.5)/theta under the model's),
theta = T + 0.5 with rho = s/T being aligned at delay T alone
(`notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, Parts 6 and 11).

Widened by v1.5, as a carry item and not a ruling: C3-16's question also concerns a market-wide median holding such an
effect, Feng et al.'s three mean cross-sectional rank ICs being market-wide
(ruling S4 of 2026-12-12T04:26:35Z, post hoc: PR-0.5).

---

## 10. Deviation and ratification log

Kept in `preregistration_phase1_log.md` beside this file (PR-0.3), created when v1.0 is pushed, one row per entry:
UTC, version, change, and the results read before it. It starts empty.
