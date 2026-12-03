# LMU skill-study reevaluation -- Phase-1 pre-registration

**Project**: juniper-ml (the reevaluation arc of juniper-recurrence's LMU equities skill study)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Version**: v0.1 -- DRAFT for its review round; nothing here binds until v1.0 is pushed (Part 0)
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.5), cited as
"the plan"
**Study**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`, cited as "the study"
**Owner rulings**: Q1 to Q3, Q6 and Q7 (the plan's Part 13). Q6 and Q7 are verbatim in
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_lmu-skill-reevaluation-design-landed-phase1-preregistration-next.md`.

Rules are numbered (PR-x.y) so that reviews, scripts and line documents can cite them.

---

## 0. What this file binds, and how

- **PR-0.1 Scope.** Before any LD, L0 or L1 result is read, this file fixes:
  - (a) the decision rules of the plan's Parts 1.2, 10 and 11, which bind only as ratified here (the plan's status
    line);
  - (b) the rules, margins and tests of E0 (Part 4), E1 (Part 6) and E5 (Part 5);
  - (c) the rule that derives each smallest effect of interest (SESOI) and the literature's plausible effect size
    (Part 2);
  - (d) N8's statement-change rule (PR-6.5), LD's check tolerances and rulings (Part 4) and L0's verdict and grade
    definitions (Part 6);
  - (e) Part 11's factorial: its factors, cells, outcome and test (Part 7);
  - (f) the horizon grid (PR-1.2).
  It also proposes Q6's use case by horizon table of metrics and thresholds (PR-1.3), for the Overtoad to ratify.
- **PR-0.2 Left to L5's pre-registration** (Phase 2, written with LD, L0, L1 and L2 in hand; Part 9 lists what it
  must fix): the test for each comparison and the Newey-West lag sets (after L2's D4 rulings, within PR-1.2's floor),
  the Monte Carlo design, the parameters of E2, E3, E4, E6 and E7, and the SESOI and plausible-effect values that
  Part 2's rules yield.
- **PR-0.3 Integrity.** v1.0 is pushed as a signed commit after its review round. Its sha256 (of the committed bytes)
  is recorded in `preregistration_phase1.sha256` beside it, in the plan's next version and in the arc's running log.
  Every LD, L0 and L1 script holds that sha256 as a constant, refuses to run when this file's sha256 differs, and
  records it in every output. No LD, L0 or L1 result is read before the push.
- **PR-0.4 Ratification.** The review round ratifies Parts 2 to 8. The Overtoad ratifies PR-1.3's table. A rule that
  needs a Q6 value is applied only with the ratified value; nothing is read against a proposed value. A value the
  Overtoad changes is recorded in Part 10 before any result is read against it. Phase 1's lines read no result
  against any Q6 value.
- **PR-0.5 Amendment.** A change after the push is a new version with its own sha256, logged in Part 10 with its UTC
  time, its reason, and the results (if any) that had been read. A rule changed after a result it governs was read
  is labelled post hoc wherever that result is used.
- **PR-0.6 Precedence.** Where this file and the plan differ, this file governs, and the plan's next version is
  aligned to it.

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

### 1.2 The horizon grid (fixed)

- **PR-1.2a Grid.** h, in trading sessions, is one of 1, 2, 3 (days), 5, 10 (weeks), 21, 42 and 63 (months). Every
  measurement over the grid runs, and is reported, from the shortest horizon up (Q6: higher priority to shorter
  intervals). Q6's upper end, single-digit months, would reach 189 sessions. Over a 2015-2022 dataset an expanding
  cross-validation leaves about 1,080 eval dates per ticker, so h 63 already leaves about 17 non-overlapping eval
  blocks per ticker. Horizons beyond 63 enter only as a logged deviation (PR-0.5).
- **PR-1.2b Return target.** y_h(t) = y_1(t) + y_1(t+1) + ... + y_1(t+h-1), where y_1(t) is the study's target at
  window end t (the log ratio of the next session's close to t's: a price return, since `close` is not
  dividend-adjusted; LD4 checks it). So y_h(t) = log(close at session t+h / close at session t). A row whose sum would
  run past the end of its partition is dropped, never padded.
- **PR-1.2c Volatility targets** (U3): RV_h(t) = y_1(t)^2 + ... + y_1(t+h-1)^2 (realised variance from daily
  returns); at h 1 also |y_1(t)|, the study's positive-control target.
- **PR-1.2d The calendar.** Sessions are counted as recorded, with weekend and holiday gaps kept: Q6 names
  continuous equities data with inconsistent sampling rates as the primary condition. Each row's `target_dt` is the
  calendar span of its horizon. A horizon counted in calendar days is not in the grid.
- **PR-1.2e Overlap.** Folds are embargoed by h sessions, so no eval row's target overlaps a training row's target.
  Every HAC inference on an overlapping target uses Newey-West lags of at least h, or non-overlapping samples (one row
  in h). T1.2's floor at h is measured with the same overlap. L2's D4 ruling chooses the lag set within this floor.

### 1.3 The use case by horizon table (PROPOSED: the Overtoad ratifies or changes each value)

Each use case states its target, metric, baseline, the minimum acceptable threshold ("fit for purpose"), what
"maximised above the threshold" reports, and the smallest effect of interest (SESOI) the threshold implies (Part 2).
The rationale follows the table.

| Use case | Target and horizons | Metric | Baseline | Minimum acceptable threshold (fit for purpose) | Maximised above it, reported as | SESOI (Part 2) |
| --- | --- | --- | --- | --- | --- | --- |
| U1 trading | y_h, per ticker; every h, shortest first | on returns demeaned by the fold's train mean, the mean net-of-cost return per non-overlapping h-block of a long/short rule on the sign of the forecast's deviation from that mean; costs c per round trip on every position change | the train mean, which takes no position and earns zero | that mean > 0 at one-sided alpha 0.05 on at least two of C1 to C3 at one look-back (the study's replication rule, A.6), Holm across the horizons tried | the same mean annualised; the hit rate on demeaned returns; a long/flat rule's net Sharpe ratio against buy-and-hold (raw returns) | SESOI_U1,h = sin^2(pi c / (2 m_h)), the break-even R2 (PR-2.1) |
| U2 research claims | y_h, per ticker and pooled; cross-sectionally demeaned y_h on pools | out-of-sample R2 against the fold's train mean (the study's pooled R2), the recursive historical mean reported beside it (T3.1) | the train mean | R2 > 0 at one-sided alpha 0.05, family-wise (Holm) across the claim's pre-registered primary comparisons, replicated on at least two of C1 to C3 at one look-back or on the pooled design's confirmation partition; a claim of absence additionally needs a fitted-model floor (T1.2, 80% power) at or below SESOI_U2,h | R2 with its interval; the A.6 outcome as the study's comparator | SESOI_U2,h = DeltaS2_h / (1 + S_h^2 + DeltaS2_h), the economic-significance R2 (PR-2.1) |
| U3 risk forecasts | RV_h, per ticker; every h | QLIKE loss (MSE on variance beside it); forecasts floored at a stated positive minimum | each of HAR (1-, 5- and 22-session averages) and GARCH(1,1) on the same folds (T3.2), and the per-ticker train mean | non-inferiority to each of HAR and GARCH(1,1): the one-sided 95% upper bound of the mean QLIKE ratio (model over baseline) below 1 + delta_3, on at least two of C1 to C3 at one look-back | the QLIKE ratio and its interval; superiority where the bound falls below 1 | delta_3 = 0.02 (a 2% QLIKE ratio margin) |
| U4 architecture and operation | per benchmark (not the grid) | each benchmark's pre-registered metric: L0's N1 to N8, L4's C1 to C6, L5's T1.1 to T2.2 | the known outcome | each check's pre-registered pass criterion (the plan's Parts 5, 9 and 10; L5's file) | the measured error against its gate | each check's tolerance |
| U5 performance evaluation | every target and h above, on D, C1 to C3, C4 and the pooled design | the full panel of U1 to U3's metrics, the study's A.6 outcome beside them | as each use case's | the evaluation itself is fit for purpose at h only where its fitted-model floor is at or below SESOI_U5,h; otherwise that horizon is reported NOT MEASURABLE for the use case, never "no skill" | the floor at each h, and the panel | SESOI_U5,h = min(SESOI_U1,h, SESOI_U2,h) on return targets; delta_3 on volatility |

**Proposed parameter values** (the Overtoad's to set): c = 10 basis points per round trip (5 per side) for liquid
US large capitalisation stocks; the economic increment of U2 as an annualised Sharpe ratio rising from 0.50 to 0.60,
so Delta(S_a^2) = 0.11 a year; delta_3 = 0.02; alpha = 0.05 one-sided; the replication rule A.6's (two of C1 to C3 at
one look-back); the grid of PR-1.2a.

**Rationale.**

- **U1** asks whether a trader following the forecast does better than one who does not. A signal that cannot pay
  for its own trades is of no interest to a trader, so the smallest effect of interest is the break-even effect. The
  returns are demeaned by the train mean so that the drift is neither credited nor charged: in a rising market an
  always-positive forecast would "earn" the drift without any skill (the study's best row is the train mean: its
  C.1), and a rule judged against buy-and-hold would be charged the drift for every period it sits out. Costs are
  charged on every position change, and the break-even assumes one change per block, which overstates costs for a
  persistent forecast (a conservative SESOI). The long/flat reading against buy-and-hold, on raw returns, is what a
  long-only trader sees; it is reported, not thresholded, because it mixes timing skill with the sample's drift.
- **U2**'s fit-for-purpose criterion is statistical validity: a pre-registered test with family-wise control,
  replicated out of sample. A null claim also needs power. Its SESOI is the effect a mean-variance investor would
  find economically material (Part 1.2's former economic fallback, now U2's).
- **U3** is fit for purpose if it is no worse than the standard risk models a risk desk would otherwise use. QLIKE
  and MSE on variance are the losses whose ranking a noisy variance proxy does not distort (a claim L1 verifies under
  its discipline and L2's D4 confirms before L5 uses it).
- **U4** inherits the plan's pre-registered checks; it has no horizon.
- **U5** asks whether the evaluation can see what matters. A horizon whose floor lies above every use case's SESOI
  cannot tell "no skill" from "not seen".
- **Magnitudes, illustrative only** (Gaussian returns with a daily standard deviation of 1.8%, Part 2's formulas; the
  values used are computed from the data by PR-2.1):

  | h | 1 | 5 | 21 | 63 |
  | --- | --- | --- | --- | --- |
  | SESOI_U1,h (c = 10 bp) | 0.0119 | 0.0024 | 0.00057 | 0.00019 |
  | SESOI_U2,h (S_a 0.50 to 0.60) | 0.00044 | 0.0022 | 0.0089 | 0.025 |

  U1's SESOI falls with h (costs shrink against the move) and U2's rises (fewer bets a year must each carry more).
  They cross near h 5. At h 1, U1's SESOI lies inside the range the study's oracle could detect on one ticker (R2
  0.006 to 0.025 at 80% power: its I.1).

### 1.4 Datasets (Q6's "specified datasets")

The study's equities datasets with LD's rulings (gate G2): D for development and selection, C1 to C3 for
confirmation, C4 read once, and the pooled design (20 tickers, the plan's Part 10). The real trading calendar is kept
in every one (PR-1.2d).

---

## 2. The smallest effect of interest and the plausible effect size

This Part fixes the rules the plan's Part 1.2 leaves to this file. Two quantities are kept apart. **SESOI_u,h** is
the smallest effect that matters for use case u at horizon h, derived from u's threshold (Q6). **PES_h,k** is the
effect the literature supports as plausible, by signal kind k. A verdict states which one it uses.

- **PR-2.1 SESOI values.** Computed by these formulas from the ratified parameters and from data properties that do
  not depend on any model's result, and recorded in L5's pre-registration before any T1.2 result is read:
  - SESOI_U1,h = rho^2 with rho = sin(pi c / (2 m_h)), where m_h is the mean absolute deviation of y_h from its fold
    train mean over the eval rows, pooled over the dataset's tickers. Derivation: for a zero-mean bivariate normal
    forecast and target with correlation rho, the sign agreement rate is p = 1/2 + arcsin(rho)/pi (Sheppard's
    formula); a sign rule earns about m_h (2p - 1) per block before costs (treating |y_h| as independent of
    agreement: an approximation, stated with each value), which breaks even at 2p - 1 = c / m_h; and rho^2 is the
    optimal linear forecast's R2.
  - SESOI_U2,h = DeltaS2_h / (1 + S_h^2 + DeltaS2_h), with S_h = 0.50 sqrt(h/252) and DeltaS2_h = 0.11 h/252. It
    solves the identity in the plan's Part 1.2, DeltaS2 = R2 (1 + S^2) / (1 - R2), for R2. The identity's source is
    verified by L1 before S cites it; the formula is used here as an identity, not as a literature claim.
  - SESOI_U3 = delta_3 (a QLIKE ratio); its counterpart in the |y| R2 statistic of the study's positive control is
    calibrated by T1.3, not mapped by formula.
  - SESOI_U4: each check's tolerance. SESOI_U5,h = min(SESOI_U1,h, SESOI_U2,h).
- **PR-2.2 PES_h,k (the plausible effect size)**, for each h of the grid and each signal kind k (own-ticker time
  series; cross-sectional; market-wide):
  - Eligible effects: L1 catalogue entries that pass RQ9's screen (PR-5.2) and report an out-of-sample statistic on
    an equity return target that PR-2.3 maps. One effect per source per (h, k): the source's headline out-of-sample
    specification, or the median over its reported specifications if it names no headline.
  - Setting distance (nearer first): class 0, individual US large-capitalisation stocks at a horizon within a factor
    2 of h, sample overlapping 2005 to 2026; class 1, individual stocks of a broader universe (all US stocks, or
    developed-market large capitalisation stocks) at a horizon within a factor 2; class 2, portfolios or indexes at a
    horizon within a factor 2, or individual stocks within a factor 4; class 3, anything else that maps. Other asset
    classes never enter.
  - The statistic: the median of the mapped effects in the nearest class holding at least three effects from at
    least two independent author groups (no shared author), pooling classes outward until that holds and marking PES
    with the farthest class used. Effects at or below zero enter as reported. Never the maximum. No class holding
    enough: PES_h,k = UNDETERMINED.
- **PR-2.3 Mappings to the R2 of a return target** (closed-form identities only; each value states its assumption):
  - out-of-sample R2 against the historical mean at a horizon inside the class's tolerance: as reported;
  - a Pearson information coefficient rho: rho^2 (the optimal linear forecast's R2, an upper bound on a fitted one's);
  - a rank information coefficient rho_s: rho = 2 sin(pi rho_s / 6) (bivariate normal), then squared;
  - a directional hit rate p on a zero-mean target: rho = sin(pi (p - 1/2)), then squared;
  - a Sharpe-ratio or utility increment: the PR-2.1 identity;
  - statistics without one of these forms (decile spreads, Fama-MacBeth slopes): not mapped; catalogued, excluded from
    PES. No horizon conversion: an effect enters PES only at the grid horizons within its class's tolerance.
- **PR-2.4 How each verdict uses them** (refining Part 1.2):
  - share verdicts (Part 3) use SESOI_u,h: per use case U1 and U2 on return targets, U3 on volatility targets;
  - E4's presence, per use case: present for u at h when the fitted-model floor F_h (T1.2, 80% power) exceeds
    SESOI_u,h with its bootstrap interval above it; absent when the interval lies at or below it; otherwise
    INCONCLUSIVE. F_h is also reported against PES_h,k, which decides nothing. This replaces the plan's E4 row's
    "plausible effect size (L1)": under Q6 the size that matters is the use case's;
  - E5's presence uses both (PR-5.4);
  - T1.2's injected levels include every SESOI_u,h and every PES_h,k, beside the plan's grid;
  - S reports for each (u, h) whether PES_h,k < SESOI_u,h: the literature's typical effect would not meet the use
    case's threshold.

---

## 3. Explanatory-share verdicts (ratifying Part 1.2)

- **PR-3.1 The statistic.** For a cause and a use case u, Delta is the cause's effect on a statistic theta: pooled
  R2 against the train mean per cell on return targets (U1, U2), the QLIKE ratio on volatility targets (U3). Where
  Part 7's factorial covers the cells, Delta is the cause's main effect there; elsewhere it is the paired change from
  the study's cells to the corrected cells. Its interval comes from a stationary block bootstrap over dates, applied
  jointly to all cells (the development datasets share dates; the study's A.4), with mean block length at least
  max(h, 7) (7 is the study's Newey-West lag on its pools), B = 2,000, percentile intervals.
- **PR-3.2 The margin.** m_u is the change T1.2 measures in theta (T1.3 for U3) for an injected effect of size
  SESOI_u,h on the same configuration and dataset (h = 1 for the study's cells, which all use the next-day target).
  F is the fitted-model floor for the signal structure the cause would hide.
- **PR-3.3 The four values.**
  - SUPPORTED: the one-sided 95% lower bound of Delta, in the direction that restores skill, exceeds 0 and the point
    estimate is at least m_u; or the correction changes an A.6 confirmation outcome (consistent skill on two of C1 to
    C3 at one look-back) of a carried or re-selected row.
  - REFUTED: two one-sided tests with margin m_u reject at alpha 0.05 (the 90% interval of Delta lies within
    (-m_u, +m_u)), and F is measured and at or below SESOI_u,h.
  - INCONCLUSIVE: F is at or below SESOI_u,h and neither of the above holds.
  - NOT MEASURABLE: F is above SESOI_u,h or unmeasured, and the result is not SUPPORTED. An unchanged result is never
    REFUTED here.
- **PR-3.4 Per use case.** Each share verdict is given for U1 and U2 (or U3 for volatility), in Q6's order. U5's
  verdict is the stricter of U1's and U2's (its SESOI is their minimum). U4's evidence is the known-outcome
  benchmarks, judged by their own criteria.
- **PR-3.5 Presence is separate.** A cause can be present and explain nothing. Presence verdicts follow each row of
  Part 1.2 as Parts 4 to 6 make them computable.
- **PR-3.6 E6's ratio rule** (Part 1.2's E6 row) is ratified as written: present when the fitted model's 80%-power R2
  is at least 2 times the shrunk oracle's with the bootstrap interval excluding 2; absent when at most 1.25 times
  with the interval excluding 1.25; otherwise INCONCLUSIVE.
- **PR-3.7 Conflicts.** Conflicting results are reported side by side, never averaged into a verdict (the plan's
  Part 11).

---

## 4. E0 and LD: the dataset audit's rules

- **PR-4.1 Defect.** A failure of LD1 to LD6 on a column, or on the target, that a study cell used. Each defect is
  located by ticker, column and row range. LD7 and LD8 never fail: they go to S as caveats.
- **PR-4.2 Check tolerances** (applied per archived dataset; every threshold is fixed here):
  - LD1: a fundamental column changing between consecutive rows by a factor of at least 1.2, or at most 1/1.2, is a
    step. A step is a split-adjustment defect when its factor is within 5% of the reciprocal, or of the ratio, of a
    split recorded for that ticker in the cache within the 130 sessions before it (the filing lag). Distributions
    (spin-offs recorded as fractional splits, as for HON and MRK) never scale a share count. Other steps are listed,
    not ruled defects (issuance and buybacks are real).
  - LD2: a share count or market capitalisation at or below 0, or a share count below 100,000 (juniper-data's
    placeholder bound), is a defect, listed with its rows. A filing-derived value repeated over more than 130 sessions
    is listed as stale; it is a defect only where the cache holds a later filing inside the run.
  - LD3: the meta is present and its `checksum` equals the registry's; every split LD1 locates is present in
    `split_ratio`; every dividend shown by a `close` against `adj_close` return difference above 1e-4 is present in
    `dividend`. A missing action is a defect of that column.
  - LD4: the target recomputed from the cache equals the stored one within 1e-6 absolute (float32 stores a log return
    below 0.3 in magnitude to within about 2e-8). The `close` and `adj_close` log returns differ by at most 5e-6 except on
    ex-dividend rows. OHLC consistency holds: high >= max(open, close), low <= min(open, close), every price and
    volume positive.
  - LD5: every gap of more than one business day between consecutive sessions is a recorded exchange closure, and no
    session is duplicated.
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
  recomputed with the corrected or dropped columns, with the same folds, readouts and seeds.
- **PR-4.5 E0's presence.** SUPPORTED when at least one defect (PR-4.1) exists; REFUTED when every audited column and
  the target pass LD1 to LD6.
- **PR-4.6 E0's share** follows Part 3, measured on the cells LD recomputes. The decisive A.6 outcomes are the
  carried rows' (re-selected on D if the correction changes D's ranking). A single development cell's A.6 flip is
  reported but decides nothing: the study ran 302 configurations on D, and only the confirmation sets correct for that
  (its A.6).
- **PR-4.7 Anomalies explained** (reported beside the share, not as it): C.3 mechanism 3 is explained when, with the
  correction, fold 2's r2 is at least -1 (no blow-up, by the study's definition) and the largest eval |z| of the
  `total_shares` memory columns falls by at least a factor of 10 (below 82.3; trend-driven covariate shift, the study's
  mechanism 2, can leave |z| above 10 without any defect). F.1's megacap5 raw-input volatility failures (R2 -2.20 and -2.56) are explained when their
  corrected R2 against the train mean exceeds 0, and partly explained when it rises by at least half the distance to 0.

---

## 5. E5 and L1: eligibility, the screen and the literature rules

- **PR-5.1 Eligibility** (fixed before searching). Admitted: peer-reviewed articles, preprints (arXiv, SSRN, NBER),
  documentation and competition reports. Only sources with an out-of-sample evaluation bear on E5 or PES. Blogs and
  vendor material are catalogued for discovery only. Equities (stocks, portfolios, indexes) bear on E5 and PES; other
  asset classes are catalogued for RQ5 and RQ7 only.
- **PR-5.2 RQ9's screen.** A source reporting return or volatility skill passes when it has no FAIL and at most one
  UNCLEAR, and S1 and S2 are PASS:
  - S1: the evaluation period follows the estimation and model-selection period (walk-forward or held out), with no
    tuning on it;
  - S2: point-in-time inputs (no value used before it was published);
  - S3: survivorship handled (a universe fixed ex ante, or delistings included);
  - S4: the number of specifications tried is reported or bounded;
  - S5: an economic claim includes transaction costs (not required of a statistical claim).
- **PR-5.3 Independence and replication.** Two effects are independent when their sources share no author.
  Replicated means at least two independent effects.
- **PR-5.4 E5's presence**, per use case u in {U1, U2} and horizon h (E5 concerns return targets):
  - SUPPORTED for (u, h): at least two eligible screened effects in setting classes 0 or 1 at h; their median below
    SESOI_u,h; at least one of them with a 95% upper bound, reported or derivable from a reported standard error or t
    statistic, below SESOI_u,h (a well-powered null relative to the use case); and no source meeting the REFUTED
    condition;
  - REFUTED for (u, h): at least two independent eligible screened effects in classes 0 or 1 at h with 95% lower
    bounds above 0 and point estimates at or above SESOI_u,h;
  - UNDETERMINED otherwise, including when no eligible source exists.
  The verdict does not depend on PES, so the literature's median cannot decide E4.
- **PR-5.5 E5's share** (measured by L5 in Phase 3) follows Part 3: at a floor at or below SESOI_u,h, the standard
  predictors of T3.1, T3.3 and T3.4 failing to beat the train mean (each one-sided test failing at Holm-adjusted alpha
  0.05 across them) with equivalence inside m_u supports it; a predictor that beats it and replicates (two of C1 to C3
  at one look-back) refutes it.
- **PR-5.6 Claim discipline** (the plan's Part 6, ratified): a source enters the bibliography only after a raw fetch
  (curl or an API), its sha256 and text extraction kept under `tmp/`; every claim carries a verbatim excerpt of at
  most 50 words with its locator; a script resolves every arXiv id and DOI exactly and fails on a mismatch of title,
  first author or year, or on an excerpt absent from its source's extraction; a claim without a verifiable excerpt is
  UNVERIFIED and cannot enter S. The search log carries PRISMA 2020 counts; snowballing stops after two rounds that
  add no eligible source.

---

## 6. E1 and L0: the implementation audit's rules

- **PR-6.1 Verdicts.**
  - FAITHFUL: the code computes what the clause states, within the numeric gates.
  - EXTENSION: the code adds what the paper lacks without changing what the paper defines, and the design record
    documents it.
  - DELIBERATE-OMISSION: the code omits a paper component, and a design-record citation makes the omission deliberate.
  - UNDOCUMENTED-DEVIATION: the code differs from the paper without such a citation, and is not wrong by its own
    documentation.
  - DEFECT: the code computes something other than its own documentation or the paper's mathematics states for the
    configuration it claims, or fails a numeric gate.
  - DOC-DEFECT: a documentation statement is false while the code is not wrong.
- **PR-6.2 Skill relevance**, each grade stating its evidence:
  - HIGH: at the study's operating points, the difference changes the memory, the readout's inputs or the drive
    timing by more than N3's ADEQUATE gate (normwise or per column); or N8's rule (PR-6.5) finds a study statement
    changed; or it is an omission whose cost L4 or L5 must measure for E2 or E3.
  - MEDIUM: it changes those quantities by more than the FAITHFUL gate but within ADEQUATE at the study's operating
    points, or above ADEQUATE only outside them but inside a range the code documents as practical.
  - LOW: it changes nothing above the FAITHFUL gate at the study's operating points or in the documented range.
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
  an operating point the study ran (N3 or N4 at a (d, theta, dt) of its cells). Reported as "present, low relevance"
  when the only DEFECTs are graded MEDIUM or LOW. REFUTED when no DEFECT is graded above LOW and every check passes
  its gate at every operating point the study ran. UNDOCUMENTED-DEVIATION and DELIBERATE-OMISSION rows go to E2 or E3
  (the plan's Part 11 credits O3), never to E1's presence.
- **PR-6.5 N8's statement-change rule** (fixed before any N8 number is read). Each cell is first reproduced bit for
  bit through the eigen route against its stored fold r2; one that does not reproduce is NOT REPRODUCED, reported and
  excluded. A study statement changes when any of these holds for the recomputation with the reference memory:
  - (a) an A.6 outcome of any recomputed cell flips;
  - (b) for each d trend the study states (C.2's d sweep at RFF ridge 1.0 on returns; F.2's d sweep on volatility;
    the S4 and S4b d grids g04 and g05), the 12-dataset mean's argmax over d moves; or the sign of a difference between
    consecutive d values involving d 24 or d 32 changes; or a stated comparison changes its count or direction (F.2:
    "d 16 scores below the best of d 2 to 8 on 12 of 12 datasets"; "`dm_t` falls from +3.86 at d 1 to +2.67 at d
    32");
  - (c) a cell's cv_r2, or a 12-dataset mean, moves by more than max(0.005, 0.1 |cv_r2 as run|); pooled R2 against
    the train mean likewise.
  Cells with a C.3 blow-up (a fold r2 below -1) are compared by A.6 outcome and by the rank order of their fold r2,
  not by a cv_r2 difference.
- **PR-6.6 E1's share** follows Part 3, from N8's recomputations and the factorial's MEMORY factor (Part 7), judged
  against T1.2's floors in S.

---

## 7. The factorial (the plan's Part 11)

- **PR-7.1 Factors**, two levels each: DATA (as minted; LD-ruled: corrected or dropped columns); MEMORY (the eigen
  route; N3's reference memory); INPUT (raw levels; scale-free: the harness's `logrel` on return-target rows, `ret_range`
  on the positive-control row); ALIGNMENT (`previous`; `current`, as the harness implements it).
- **PR-7.2 Cells.** The carried rows (a), (c) and (d) and the positive-control row (`ret_range`, `current`,
  linear/gcv, target |y|), each on the 12 development datasets and the C1 to C3 datasets, at its own d (16) and at d
  32; plus the anomaly cells (C.3 mechanism 3: AAPL 2017-2024, look-back 64, theta 21, linear/gcv; F.1's two megacap5
  raw-input volatility cells). A factor whose two levels give a cell identical inputs (DATA where LD rules every column
  the cell uses USABLE; MEMORY where both routes are within N3's FAITHFUL gate on the cell's inputs) is dropped for
  that cell, and the cell's k is stated.
- **PR-7.3 Outcome.** Pooled R2 against the train mean per cell (primary); cv_r2, `dm_t` and the A.6 outcome
  (reported). Every run keeps its per-date losses, so that intervals can be bootstrapped.
- **PR-7.4 Estimation and test.** A factor's main effect is the mean over the selected cells of its level contrast,
  averaged over the other factors' levels; two-way interactions are reported, and higher ones when k >= 3. Intervals
  by PR-3.1's joint date-block bootstrap. Verdicts by Part 3.
- **PR-7.5 Credit.** DATA is E0's share, MEMORY E1's, INPUT E3's; ALIGNMENT is E1's if L0 grades O3 a DEFECT and E3's
  otherwise, never both. Interactions are joint shares.
- **PR-7.6 Timing.** L5 runs the factorial in Phase 3, after gates G1 and G2; its numbers are duplicated (the plan's
  Part 4.4).

---

## 8. Script integrity for LD, L0 and L1

- **PR-8.1** Each LD, L0 and L1 script holds this file's v1.0 sha256 as a constant, refuses to run on a mismatch, and
  records it in every output.
- **PR-8.2** In-process runs activate the pinned environment first
  (`util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py`, checked against
  `reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json`: the plan's Part 4.3), run with
  `PYTHONDONTWRITEBYTECODE=1` and `-B`, record their environment, and write the sha256 of every output.
- **PR-8.3** Phase 1 reads no result against a Q6 value (PR-0.4), and no line reads another line's results before
  this file is pushed.

---

## 9. What L5's pre-registration must still fix (Phase 2)

By the rules above, and before any L5 run: the SESOI_u,h values (PR-2.1, from the ratified Q6 parameters) and the
PES_h,k values (PR-2.2, from L1's catalogue); each comparison's test and Newey-West lag set (L2's D4 rulings within
PR-1.2e); the Monte Carlo design of T1.2 and T1.3 (levels including every SESOI and PES, repetitions, seeds,
stopping rule, budget); the margins of E2, E3 and E7, E7's alpha and drift size; the known outcomes and tolerances of
tier 1 and tier 2; the multiplicity control across the primary comparisons (Holm); the negative controls; the
decision rules mapping L5's outcomes to the verdicts of E2, E3, E4, E6 and E7, within Parts 2 and 3.

---

## 10. Deviation and ratification log

| UTC | Version | Change | Results read before it |
| --- | --- | --- | --- |
| (none yet) | | | |
