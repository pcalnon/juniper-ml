# juniper-recurrence: LMU Equities Skill Study -- Dataset Audit (line LD)

**Project**: juniper-ml (the LMU skill-study reevaluation arc; subject: juniper-recurrence's equities datasets)
**Author**: Paul Calnon
**Created**: 2026-12-03
**Status**: Draft -- line LD's deliverable, awaiting its result review (Part 9 is empty)
**Plan**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (Part 5A)
**Binding rules**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba` (its Part 4, PR-4.1 to PR-4.7, and PR-0.7)
**Study audited**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md` and its evidence
`reports/2026-12-01_lmu-equities-skill-study/`
**Evidence**: `reports/2026-12-03_lmu-skill-reevaluation/ld/` (every file there carries its sha256 sidecar)

---

## 1. Answer

The study's 44 datasets are what their prices and target claim: every target, every calendar gap, every OHLC row
and every one of the 15 feature columns was recomputed from the archived cache and matched bit for bit, by two
independent paths. Two defects sit in the columns derived from SEC share counts (pre-registration PR-4.1), both
already named in juniper-data#562:

- **D-1 (LD1) Split-unadjusted share counts.** `total_shares` and `market_cap` step by the split ratio at the first
  filing after each split, because the prices are split-adjusted and the share counts are not. There are six splits
  (AAPL, NEE, NVDA twice, AMZN, GOOGL) and 60 ruled steps per column, in 28 of the 44 datasets.
- **D-2 (LD2) Zero fill.** GOOGL's `total_shares`, `market_cap` and `days_since_report` are 0 on its first 279 rows
  (2015-01-02 to 2016-02-10) in the six megacap5 2015-2022 datasets: no share count was filed before 2016-02-11.

E0's presence (PR-4.5): **SUPPORTED**. Rulings (PR-4.3, Part 4): in 22 datasets `total_shares` and `market_cap`
are CORRECTED. In the six megacap5 2015-2022 datasets `total_shares`, `market_cap` and `days_since_report` are
EXCLUDED. Every other dataset-column (598 of 660) is USABLE, and no dataset is excluded. The anomalies and the
carried rows the defects touch are recomputed in Part 5; E0's share verdict waits for T1.2 (Part 6).

## 2. Sources and method

- **Datasets**: the study's binary archive, extracted and verified member by member against
  `reports/2026-12-01_lmu-equities-skill-study/binaries_manifest.json` by `archive_paths()` of
  `util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py` (pins `reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json`),
  through the rehomed registries (36 + 8 entries). Every NPZ's sha256 equals its registry entry's.
- **Equities cache**: the archive's `equities-cache/` (40 OHLCV files over 20 tickers, 20 SEC share files). Every
  cached price is a float32 value.
- **Metas**: the 44 `<source_run>/data/<dataset_id>.meta.json`, copied into `ld/metas/` with their sha256 before any
  check read them (`ld/metas_manifest.json`, by `util/ad-hoc/2026-12-03_lmu_reeval_ld_metas.py`). They hold no price
  data: the keys are whitelisted, no list in them is numeric, and they hold no `@`.
- **Generator**: juniper-data 0.17.1's wheel in the `JuniperData` environment (`generators/equities/generator.py`
  sha256 prefix `945913fd`, equal to tag `v0.17.1`), read only. Lines holding `@` were filtered out of every print.
- **Path A** (`util/ad-hoc/2026-12-03_lmu_reeval_ld_checks.py run`) rebuilds each ticker's per-row panel from its
  overlapping windows (vectorised) and runs LD1 to LD8 against the cache and the SEC series. **Path B**
  (`util/ad-hoc/2026-12-03_lmu_reeval_ld_rebuild.py`) rebuilds every row from the cache with `csv.DictReader` and
  per-row loops. It extracts the NPZ rows by chaining windows, recounts every headline number, and reads path A's
  outputs only after computing its own. **All 17 headline counts, the 120 ruled steps and the zero runs are equal
  across the two paths**, and path B's rebuild equals the NPZ for every value of every row
  (`ld/rebuild_and_compare.json`).
- **Decision rules PR-4.2 leaves open** (D1 to D9) are written in the checks script's docstring before its first run
  (`tmp/reeval/ld/LD_LOG.md`). The LD5 calendar (`ld/nyse_closures_2014_2026.json`, sha256 `5bcd25f4...`) was
  frozen before LD5 ran, and LD4's tolerance derivation (D5) is computed before LD4's comparisons, which it gates.

## 3. The checks, per dataset

All 44 datasets were checked; 172 (dataset, ticker) pairs. Per-dataset counts are in `ld/checks_summary.md`; the
per-check detail is in `ld/ld1.json` to `ld/ld7.json`; and every defect, located by ticker, column and row range, is
in `ld/defects.json`.

| Check | Result | Evidence |
| --- | --- | --- |
| Windows | in every pair, the windows are contiguous, overlapping windows agree bit for bit, and the panel's dates equal the cache's sessions but the last two | `ld/panels.json` |
| LD1 | 10 corporate actions in the cache. 6 are SPLITs (D1): AAPL 2020-08-31 4:1, NEE 2020-10-27 4:1, NVDA 2021-07-20 4:1 and 2024-06-10 10:1, AMZN 2022-06-06 20:1, GOOGL 2022-07-18 20:1. 4 are DISTRIBUTIONs: HON 2016-10-03 (1.00533), 2018-10-01 (1.011) and 2018-10-29 (1.032), MRK 2021-06-03 (1.048). The close does not step at any of them (the close ratio across each split date is below 1.2 either way), and no share count steps at a distribution. **60 steps in `total_shares`, and 60 implied steps in `market_cap`, all ruled split-adjustment defects** (D-1), within 0.74% of their ratio. Zero unruled steps | `ld/ld1.json` |
| LD2 | **1,674 pair-weighted zero rows (D-2)**: GOOGL, 279 rows per megacap5 2015-2022 dataset. On each, `days_since_report` is 0 and no filing precedes. Zero placeholder counts (below 100,000) and zero stale runs over 130 sessions | `ld/ld2.json` |
| LD3 | all 44 metas present. Each `checksum` equals the registry's, each `data_quality` is null and each set of params equals the registry's. Every LD1 split is present in the NPZ's `split_ratio`. 4,038 pair-weighted ex-dividend rows (\|close - adj_close log-return difference\| > 1e-5), **none missing from `dividend`**, and no dividend recorded without that difference. Ranges: the largest non-dividend difference is 1.005e-6 (NVDA 2015-06-17) and the smallest ex-dividend one is 4.71e-5 (NVDA) | `ld/ld3.json` |
| LD4 | D5's derived bound is 4.37e-6 (decimal reading; 2.60e-7 as float32), at most 5e-6, so LD4 ran. **All 289,798 targets are equal bit for bit** to `float32(log(close[t+1] / close[t]))` from the cache; every `target_dt` is the gap to the next session, and every `dt` is the window's calendar gap. On target rows, the close and adj_close returns differ by at most 1.005e-6 off the 3,865 ex-dividend rows, so 0 rows fail. Zero OHLC violations, at one float32 ulp or at the file's decimal quantum; no non-positive price or volume. The target is a **price** return, not a total return: on the 3,865 ex-dividend rows it is lower by the dividend yield | `ld/ld4.json` |
| LD5 | 40 cache files. Zero duplicate sessions, zero missing business days that are not NYSE closures, and zero sessions on a closure or a weekend. Every file's first and last session is the expected one. `dt` takes the values 1, 2, 3 and 4 days, and `target_dt` 1 to 4 | `ld/ld5.json` |
| LD6 | `days_since_report` >= 0 on every row. **All 15 columns equal bit for bit their causal recomputation from the cache** (52-week extremes over the trailing 252 rows, the share count as of its filing date, cost basis from the first row), in all 172 pairs. Listed: 251 warm-up rows per ticker-window (the 52-week columns' `min_periods=1`); constant columns `cost_basis` (172 of 172 pairs), `split_ratio` (110) and `dividend` (26); 4,810 pair-weighted rows with a same-day filing (Part 3.2) | `ld/ld6.json` |
| LD7 | listed (Part 3.2) | `ld/ld7.json`, `ld/rebuild_and_compare.json` |
| LD8 | stated (Part 3.2) | this note |

The design-review leads in `tmp/reeval/ld/split_scan_all.out` were re-derived, not reused. Every step there is
reproduced above. Its zero counts are window-end rows, 280 - L for look-back L (24 at 256 to 272 at 8), of the same
279-row run.

### 3.1 The defects, located

**D-1 (LD1; juniper-data#562).** 0.17.1 joins the SEC share count on its filing date with no split adjustment
(`generator.py` lines 881 to 889), sets `market_cap = close * total_shares` (line 922), and reads a `close` that
yfinance split-adjusts (line 1003, `auto_adjust=False`). Every row before the first post-split filing therefore holds
a count in pre-split units beside split-adjusted prices:

| Ticker | Split | Step (first post-split filing) | Sessions after the split | Factor (shares; implied for `market_cap`) | Datasets |
| --- | --- | --- | --- | --- | --- |
| AAPL | 2020-08-31, 4:1 | 2020-10-30 | 43 | 3.9764 | aapl x12, megacap5 2015-2022 x6, 2017-2024 x6, 2019-2026 x2 |
| NEE | 2020-10-27, 4:1 | 2021-02-12 | 74 | 4.0016 | c1 x2 |
| NVDA | 2021-07-20, 4:1 | 2021-08-20 | 23 | 4.0128 | megacap5 2015-2022 x6, 2017-2024 x6, 2019-2026 x2 |
| NVDA | 2024-06-10, 10:1 | 2024-08-28 | 55 | 9.9715 | megacap5 2019-2026 x2 |
| AMZN | 2022-06-06, 20:1 | 2022-07-29 | 37 | 20.0258 | megacap5 2017-2024 x6, 2019-2026 x2 |
| GOOGL | 2022-07-18, 20:1 | 2022-07-27 | 7 | 19.8524 | megacap5 2017-2024 x6, 2019-2026 x2 |

The defective rows run from each dataset's first row to the session before the step. In every one of the 28
datasets they lie in the cross-validation pool (`ld/defects.json`, `touches`). The raw `market_cap` factors differ
from the share factors by the step session's own price move, as PR-4.2 anticipated. The implied factors equal the
share factors.

**D-2 (LD2; the zero fill of juniper-data#562).** The archived SEC file for GOOGL (CIK 1652044) carries only
`us-gaap:CommonStockSharesOutstanding`, and its first filing is Alphabet's 10-K of 2016-02-11. Under
`fundamentals_fill: zero` (all 44 registry entries), 0.17.1 writes 0.0 for `total_shares` and `market_cap` (line 925)
and for `days_since_report` (lines 934 to 936). The rows affected are 2015-01-02 to 2016-02-10 (279 rows) of each
megacap5 2015-2022 dataset, all in the cross-validation pool. juniper-harcot's Phase-0 note recorded the zero-filled
windows as "a modelling caveat, not a defect"
(`juniper-harcot/notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-0-STATUS-AND-PROBE-RESULTS.md`, section 2.3); under
PR-4.2's LD2 they are a defect.

No other check failed. The LD7 and LD8 items below cannot fail (PR-4.1). They go to S as caveats.

### 3.2 Listed items (caveats for S; none is a defect under PR-4.1)

- **LD7, later corporate actions in the levels.** yfinance split-adjusts every price column to the download date
  (`open`, `high`, `low`, `close`, `week52_high`, `week52_low`, `cost_basis`), and also `volume` and `dividend`:
  - across each cached split the median volume of the 20 sessions after over the 20 before is 0.51 to 1.04, never
    near the ratio;
  - the first post-split dividend over the last pre-split one is 1.0 for AAPL, NEE and NVDA 2021, and 2.5 for NVDA
    2024 (its dividend rose then), never 1/ratio;
  - HON's and MRK's distributions scale their earlier price levels too, by 1.0053 to 1.048 per event, and so
    `market_cap`, by under 5% in all.

  The cumulative later-split factor at a dataset's first row:
  - megacap5 2015-2022: NVDA 40, AMZN 20, GOOGL 20, AAPL 4, MSFT 1;
  - megacap5 2017-2024: NVDA 40, AMZN 20, GOOGL 20, AAPL 4;
  - megacap5 2019-2026: NVDA 40, AMZN 20, GOOGL 20, AAPL 4;
  - aapl: 4;
  - c1: NEE 4.
  Two actions are in no cache file but show in the SEC series (`ld/ld7.json`, `sec_series_splits`):
  - WMT's share count triples in the filing of 2024-03-15 (x2.993; WMT's 3:1 split of 2024-02-26), so C2's WMT
    prices, downloaded after it, are a third of as-traded;
  - HON's share count halves in the filing of 2026-07-23 (x0.5002). The archive cannot say why; if it is a 1-for-2
    reverse split, C2's HON levels are double as-traded.
  `market_cap` multiplies an adjusted close by an as-filed count. Even after D-1's correction, its level is therefore
  off by every split after the window: AMZN and GOOGL x1/20 and NVDA x1/10 in megacap5 2015-2022, NVDA x1/10 in
  2017-2024, WMT x1/3 (and HON x2 if that event was a reverse split) in C2. These levels are constant within a
  ticker, so they make no step; across the tickers of a pool they reorder levels by later events. That bears on H3,
  whose premise is that "raw levels differ between tickers by orders of magnitude".
- **Mixed share concepts.** GOOGL's count is a balance-sheet figure at the period end (`us-gaap`). The other 19
  tickers use the cover-page count (`dei:EntityCommonStockSharesOutstanding`).
- **Same-day filings.** On 4,810 pair-weighted rows a filing dated that day sets `days_since_report` to 0 and may
  update `total_shares`. SEC's filing date carries no time, so a filing accepted after the close reaches a row that
  it postdates. Under `previous` alignment the window-end row never enters the memory (the plan's O3); under
  `current` it does.
- **One window lost per ticker.** 0.17.1 drops the last download row (it has no next close). `window_one_ticker`
  then never ends a window at the last remaining row, although that row's target is defined, so each ticker loses
  one window at the end of every dataset. No value is wrong.
- **Warm-up and constants.** These are the 52-week columns' first 251 rows and the constant `cost_basis` (LD6).
- **LD8, the universe.** juniper-harcot's study definition
  (`juniper-harcot/reports/studies/first-readout-sweep-20261111T015000Z/study.yaml`) names the universes and gives no
  selection rule. The study's A.4 lists C1 and C2. Every one of the 20 tickers is in 0.17.1's bundled S&P 500
  snapshot (`sp500_constituents.csv`, a 2026 list). The choice was made in 2026, so every ticker survived to 2026:
  survivorship. megacap5 holds the five largest US companies of the mid-2020s, chosen knowing their 2015-2025
  growth: look-ahead in selection. sector5, C1 and C2 are large-cap incumbents. No stated rule excludes failures or decliners.

## 4. The rulings (PR-4.3), frozen before any recomputation was read

Derived mechanically from `ld/defects.json` by `util/ad-hoc/2026-12-03_lmu_reeval_ld_corrections.py`
(`ld/rulings_and_corrections.json`), by PR-4.3's rules and R1 in that script's docstring:

- A column is EXCLUDED where an LD1, LD2, LD3 or LD6 defect touches a train or eval block and no exact in-process
  correction exists.
- It is CORRECTED where such a correction exists and passes its own check.
- It is USABLE otherwise.
- A dataset is EXCLUDED where LD3's checksum, LD4 or LD5 fails. None does.

| Datasets | `total_shares` | `market_cap` | `days_since_report` | the other 12 columns |
| --- | --- | --- | --- | --- |
| aapl 2015-2022 and 2017-2024, look-backs 8 to 256 (12) | CORRECTED | CORRECTED | USABLE | USABLE |
| megacap5 2015-2022, look-backs 8 to 256 (6) | **EXCLUDED** (D-2; D-1 too) | **EXCLUDED** (D-2; D-1 too) | **EXCLUDED** (D-2) | USABLE |
| megacap5 2017-2024, look-backs 8 to 256 (6), and 2019-2026, look-backs 32 and 64 (2) | CORRECTED | CORRECTED | USABLE | USABLE |
| c1 2015-2022, look-backs 32 and 64 (2) | CORRECTED | CORRECTED | USABLE | USABLE |
| sector5 (14), c2 (2) | USABLE | USABLE | USABLE | USABLE |

Counts: 598 USABLE, 44 CORRECTED, 18 EXCLUDED of 660 dataset-columns. No dataset is EXCLUDED.

- **The correction (D-1)** multiplies every row before a ruled step by the recorded ratio of each split whose step
  follows it, computed in float64 from the cache and cast to float32 (the generator's own arithmetic); `market_cap`
  is then the close times the corrected count. Its check (PR-4.3) passes in every case: no LD1 step remains in
  either column, and the corrected count before each step is within 0.74% of the post-split filing (the bound is
  2%).
- **D-2 has no exact in-process correction.** The archive holds no share count for GOOGL before 2016-02-11, and the
  true `days_since_report` there is undefined. The three columns are therefore EXCLUDED wherever D-2 lies. The NVDA
  and AAPL steps in the same datasets are correctable, but they cannot lift an exclusion.
- **Placebo arm (PR-7.1; R2 in the corrections script).** Where the three columns are dropped, the placebo drops
  `days_since_week52_high`, `volume` and `cost_basis` instead. These are the USABLE columns of nearest log
  level-to-spread ratio on the cells' training folds (0.745, 0.704 and 1.531 against 0.959, 0.673 and 1.555 at
  look-back 32), the same choice for every cell.

**Freeze.** This section, Parts 1 to 3 and Part 5's plan were written before any recomputation ran. The note's sha256
at that moment is in `tmp/reeval/ld/rulings_frozen.sha256`, and that version is kept byte for byte as
`tmp/reeval/ld/note_at_rulings_freeze.md`.

## 5. Recomputations (PR-4.4, PR-4.6, PR-4.7)

### 5.1 Plan, fixed before any run

- **Cells** (configurations as the study's grids state them; raw inputs, `previous` alignment, BLAS 1 thread, the
  harness's fast path as its sweep ran it, the expanding 5-fold scheme, the readouts' own seeds):
  - (a) **C.3 mechanism 3**: aapl 2017-2024 look-back 64, linear/gcv, d 16, theta 21, target y. Arms: as-run, and
    corrected. AAPL's step lies in fold 2's eval block (window ends 2020-04-09 to 2021-04-12).
  - (b) **F.1's raw-input volatility failures**, linear/gcv, d 16, theta auto, target |y|:
    - megacap5 2015-2022 look-back 32 (pooled R2 against the train mean -2.2008; AAPL's step lies in fold 4, which
      scored -12.98). Arms: as-run, ruled (drop the three EXCLUDED columns) and placebo;
    - megacap5 2017-2024 look-back 64 (-2.5578; NVDA's step lies in fold 3, which scored -14.87; AAPL's in fold 2;
      AMZN's and GOOGL's in fold 4). Arms: as-run and corrected.
  - (c) **The carried rows (a), (c), (d)** on the 12 datasets whose columns are not all USABLE: the D datasets
    aapl 2015-2022 and 2017-2024 (look-backs 32 and 64), megacap5 2015-2022 and 2017-2024 (32 and 64), and the C
    datasets c1 2015-2022 and megacap5 2019-2026 (32 and 64). Arms: as-run, then corrected (or ruled and placebo for
    megacap5 2015-2022). The sector5 (6) and c2 (2) cells are all USABLE and unchanged by construction.
- **Count and cost.** 39 as-run plus 46 corrected, ruled or placebo arms: 85 cross-validations of 5 folds. The
  study's stored wall times for these cells are 4.5 s to 7 s each, so the estimate is 10 to 15 CPU-minutes, under 4
  processes (budget: about 6 CPU-hours).
- **Reproduction (PR-4.4).** Every as-run fold r2 must equal the stored one as a float64. The stored values are:
  - C.3: `probes/gcv_abstention_aapl2017lb64_d16_theta21.json`, `eval_r2_returned_fit`, and its max eval \|z\|
    823.2307838826213 at `total_shares` order 15;
  - F.1: `results/g03_volatility_control_trends.jsonl.gz` and `results/g02_prototypes.jsonl.gz`;
  - carried rows on D: `results/s1_ofat.jsonl.gz` and `results/g02_prototypes.jsonl.gz`;
  - carried rows on C: `results/g06_confirmation.jsonl.gz`.
  A cell that does not reproduce is NOT REPRODUCED and enters no comparison.
- **Reported per arm**: fold r2, cv_r2, pooled R2 against the train mean, theta+ = max(that R2, 0) (PR-3.1), `dm_t`
  at the harness's Newey-West lag, at 15 and at 30, and the A.6 outcome (R2 above 0 and `dm_t` above 2 at the
  harness's lag and at 15, PR-3.9; the harness-lag outcome beside it). Every eval row's prediction and train mean are
  kept under `tmp/reeval/ld/rows/`. They are price-derived, so they are not committed; their sha256 is.
- **PR-4.7, as LD reads it** (fixed here; the pre-registration gives the sentences, this gives the arithmetic):
  - **C.3 mechanism 3 is explained** when the corrected fold 2 r2 is at least -1 and the largest eval \|z\| of the
    16 `total_shares` memory columns falls below 82.3.
  - **An F.1 cell is explained** when its corrected pooled R2 against the train mean exceeds 0. It is **partly
    explained** when that R2 rises by at least half the distance to 0: to -1.1004 or above for -2.2008, and to
    -1.2789 or above for -2.5578.
  - **For the ruled (dropped) arm** each condition must also hold against the placebo arm. "Explained" also needs
    1 - SSE(ruled) / SSE(placebo) > 0 on the same rows, and "partly explained" also needs R2(ruled) - R2(placebo)
    of at least half the as-run distance to 0.
- **Re-selection (PR-4.6) is not run.** PR-4.6 re-selects the carried rows on D if a correction changes D's
  ranking. That needs the study's S1, S2, S4 and S4b grids (302 configurations) on the 8 affected D datasets: about
  2,400 cross-validations, roughly 3.4 CPU-hours, and beyond this line's brief. The carried rows' own changes are
  reported, and the gap goes to S.

### 5.2 Results

(Pending: written only after the freeze above.)

## 6. E0 (PR-4.5, PR-4.6)

- **Presence: SUPPORTED.** At least one defect (PR-4.1) exists: D-1 and D-2 are failures of LD1 and LD2 on columns
  that study cells used. Every raw-input, `window_z` and `logrel` configuration reads `total_shares`, `market_cap`
  and `days_since_report`.
- **Share: waits for T1.2** (Phase 2). The measured changes are in Part 5.2; no share verdict is issued here.

## 7. Study conclusions each defect touches

(Pending the recomputations of Part 5.2.)

## 8. Issues

- juniper-data#562 (owned by LD): the full audit as a comment, `tmp/reeval/ld/issue_562_comment.md` (to post).
- Further defects: none beyond #562's two. The LD7 caveats (later splits in the levels; the out-of-cache WMT and HON
  events; the mixed share concepts) are proposed as one juniper-data issue, `tmp/reeval/ld/issue_equities_level_basis.md`,
  reported to the adjacent arc's R4 (juniper-data's feature sets) first.

## 9. Validation record

(Empty: for the result review, plan Part 5A's three lanes.)
