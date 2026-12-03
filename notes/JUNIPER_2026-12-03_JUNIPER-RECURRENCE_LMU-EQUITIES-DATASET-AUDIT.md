# juniper-recurrence: LMU Equities Skill Study -- Dataset Audit (line LD)

**Project**: juniper-ml (the LMU skill-study reevaluation arc; subject: juniper-recurrence's equities datasets)
**Author**: Paul Calnon
**Created**: 2026-12-03
**Status**: Draft -- line LD's deliverable, after its result review (HIGH rigor, three lanes; Part 10)
**Plan**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (Part 5A)
**Binding rules**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba` (its Part 4, PR-4.1 to PR-4.7, and PR-0.7)
**Study audited**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md` and its evidence
`reports/2026-12-01_lmu-equities-skill-study/`
**Evidence**: `reports/2026-12-03_lmu-skill-reevaluation/ld/` (every JSON file there carries its sha256 sidecar; the 44 metas are hashed in `metas_manifest.json`, and `checks_summary.md` in `checks_outputs.json`)

---

## 1. Answer

The study's 44 datasets are what juniper-data 0.17.1 makes of the archived cache: every target, every calendar gap,
every OHLC row and every one of the 15 feature columns was recomputed from that cache and matched bit for bit, by two
independent paths. That shows the generator's arithmetic, and that the cache's `close` and `adj_close` agree with
each other; it does not show that the vendor's prices are right. LD4's `adj_close` leg compares two columns the
vendor derives one from the other, so a price error present in both passes LD1 to LD6 (a seeded x1.5 one-day error
in a copy of a c2 dataset does; Part 10, lane A), and no independent price source was consulted. A scan of the 40
cache files for daily moves of 20% or more finds 8 distinct events, all known market moves (March 2020; NVDA's
earnings of 2016-11-11, 2018-11-16 and 2023-05-25; 2025-01-27), and no reversal outside March 2020. Two defects sit
in the columns derived from SEC share counts (pre-registration PR-4.1), both already named in juniper-data#562:

- **D-1 (LD1) Split-unadjusted share counts.** `total_shares` and `market_cap` step by the split ratio at the first
  filing after each split, because the prices are split-adjusted and the share counts are not. There are six splits
  (AAPL, NEE, NVDA twice, AMZN, GOOGL) and 60 ruled steps per column, in 28 of the 44 datasets.
- **D-2 (LD2) Zero fill.** GOOGL's `total_shares`, `market_cap` and `days_since_report` are 0 on its first 279 rows
  (2015-01-02 to 2016-02-10) in the six megacap5 2015-2022 datasets: the archived SEC series for Alphabet (CIK 1652044, `us-gaap:CommonStockSharesOutstanding`) holds no filing before 2016-02-11.

E0's presence (PR-4.5): **SUPPORTED**. Rulings (PR-4.3, Part 4): in 22 datasets `total_shares` and `market_cap`
are CORRECTED. In the six megacap5 2015-2022 datasets `total_shares`, `market_cap` and `days_since_report` are
EXCLUDED. Every other dataset-column (598 of 660) is USABLE, and no dataset is excluded. The anomalies and the
carried rows the defects touch are recomputed in Part 5; E0's share verdict waits for T1.2 (Part 6).

Added after the freeze (Part 5.2):

- Every recomputed cell first reproduced bit for bit (45 of 45).
- **C.3 mechanism 3 is EXPLAINED.** Its \|z\| 823 column is AAPL's split step: corrected, fold 2 goes from -10.78
  to -0.27.
- **F.1's two megacap5 raw-input volatility failures are PARTLY EXPLAINED**: -2.20 to -0.02, and -2.56 to -0.33.
- On the carried rows as the study selected them, no recomputed cell gains skill and no A.6 outcome changes. Of the
  36 touched cells, 23 move toward 0 from below (VARIANCE ONLY, PR-3.3) and 11 away from it; the other two, row (a)
  on aapl 2015-2022, are barely above 0 before and after (+4.2e-7 to +7.9e-8 at look-back 32, +3.9e-7 to +3.8e-7
  at 64) and lose a trace of theta+ (-3.4e-7 and -7.8e-9). The result review's bounded re-run of D's top 8
  configurations keeps their order, (a) ahead by 1.34e-5; PR-4.6's full re-selection over the study's 302
  configurations is deferred to Phase 2, before E0's share verdict (Part 6).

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
  per-row loops. It extracts the NPZ rows by chaining windows, recounts 17 headline counts, and reads path A's
  outputs only after computing its own. **All 17 headline counts, the 120 ruled steps and the zero runs are equal
  across the two paths**, and path B's rebuild equals the NPZ for every value of every row
  (`ld/rebuild_and_compare.json`). Path A alone gives the stale runs, the sessions on closures, the first and last
  sessions, `target_dt` and `dt`, LD3's split presence and ranges, the ex-dividend target rows, the same-day filing
  rows and the warm-up and constant counts; the review recounted the stale runs, the same-day rows and the zero-fill
  rows from the NPZ windows alone, and they are equal (Part 10, lane A).
- **Decision rules PR-4.2 leaves open** (D1 to D9) are written in the checks script's docstring before its first run
  (`tmp/reeval/ld/LD_LOG.md`). The LD5 calendar (`ld/nyse_closures_2014_2026.json`, sha256 `5bcd25f4...`) was
  frozen before LD5 ran, and LD4's tolerance derivation (D5) is computed before LD4's comparisons, which it gates.

## 3. The checks, per dataset

All 44 datasets were checked; 172 (dataset, ticker) pairs, every window of all three partitions (289,798). Two NPZ
keys are not checked because no study cell reads them: `y_<split>`, the one-hot direction label (the model fits
`y_reg`), and `observed_mask`, which is all ones, GOOGL's zero-filled rows included. Per-dataset counts are in `ld/checks_summary.md`; the
per-check detail is in `ld/ld1.json` to `ld/ld7.json`; and every defect, located by ticker, column and row range, is
in `ld/defects.json`.

| Check | Result | Evidence |
| --- | --- | --- |
| Windows | in every pair, the windows are contiguous, overlapping windows agree bit for bit, and the panel's dates equal the cache's sessions but the last two | `ld/panels.json` |
| LD1 | 10 corporate actions in the cache. 6 are SPLITs (D1): AAPL 2020-08-31 4:1, NEE 2020-10-27 4:1, NVDA 2021-07-20 4:1 and 2024-06-10 10:1, AMZN 2022-06-06 20:1, GOOGL 2022-07-18 20:1. 4 are DISTRIBUTIONs: HON 2016-10-03 (1.00533), 2018-10-01 (1.011) and 2018-10-29 (1.032), MRK 2021-06-03 (1.048). The close does not step at any of them (the close ratio across each split date is below 1.2 either way), and no share count steps at a distribution. **60 steps in `total_shares`, and 60 implied steps in `market_cap`, all ruled split-adjustment defects** (D-1), within 0.74% of their ratio. Zero unruled steps: D3 assigns GOOGL's 0-to-positive change of 2016-02-11 (6 datasets x 2 columns), which PR-4.2's factor rule alone would list as an unruled step, to LD2's D-2 | `ld/ld1.json` |
| LD2 | **1,674 pair-weighted zero rows (D-2)**: GOOGL, 279 rows per megacap5 2015-2022 dataset. On each, `days_since_report` is 0 and no filing precedes. No positive count below 100,000 (the zero rows are D-2), and no report date carried over more than 130 sessions (D4). Read instead as one repeated value, NVDA's count is flat over 145 sessions (2021-08-20 to 2022-03-17, megacap5 2017-2024 and 2019-2026) and over 212 (2023-02-24 to 2023-12-27; 248, to 2024-02-20, in 2019-2026), but every filing inside those runs (2021-11-22; 2023-05-26, 2023-08-28 and 2023-11-21) was applied and re-reports the identical cover-page count, which NVDA rounds to 10 million shares: refreshed, not stale (listed) | `ld/ld2.json` |
| LD3 | all 44 metas present. Each `checksum` equals the registry's, each `data_quality` is null and each set of params equals the registry's. Each `checksum` also reproduces from the archived arrays by 0.17.1's `compute_checksum` (all 44; Part 10, lane A), which binds the arrays to the meta, not only the meta to the registry. Every LD1 split is present in the NPZ's `split_ratio`; that comparison reads the cache's own split records, so a split the vendor left out of its action column would pass it (a seeded omission of AAPL's 2020-08-31 split leaves LD1's step unruled and every check passing; Part 10, lane A). What shows that no split is missing is LD1's zero unruled steps: every share-count step of 1.2 or more inside a window has its recorded split. 4,038 pair-weighted ex-dividend rows (\|close - adj_close log-return difference\| > 1e-5), **none missing from `dividend`**, and no dividend recorded without that difference from each file's second session on (a first session has no return: CSCO's and JPM's 2015-01-02 dividends, 8 pair-weighted rows, are present but cannot be confirmed this way). Ranges: the largest non-dividend difference is 1.005e-6 (NVDA 2015-06-17) and the smallest ex-dividend one is 4.71e-5 (NVDA) | `ld/ld3.json` |
| LD4 | D5's derived bound is 4.37e-6 (decimal reading; 2.60e-7 as float32), at most 5e-6, so LD4 ran. The two readings bracket the precision rather than derive it. The decimal reading's 1e-6 quantum is set by c2's HON, MRK and WMT files, the only ones whose closes need 6 decimals (float32's resolution under their non-terminating adjustment factors, not a vendor quantum); the file holding p_min (NVDA 2015) needs 5, its closes lying on a 1e-5 grid (cents / 40). Applied to one dataset's own files the rule gives 8.45e-4 (sector5 2015-2022) or 7.5e-6 (aapl 2017-2024) and would close the gate. The float32 reading at p_min opens it for every file, though the archive's own largest non-dividend difference (1.005e-6) exceeds that bound: the vendor's arithmetic is coarser than its storage. The observed maximum, 1.005e-6, is a fifth of 5e-6, so the outcome is the same under either reading. A closed gate would still read `ld4_pass` true in `checks_summary.json`: a latent defect of the checks script that did not arise here, left in place so that the script computes as it ran (a re-run must read an LD4 `not_run` as a failure). **All 289,798 targets are equal bit for bit** to `float32(log(close[t+1] / close[t]))` from the cache; every `target_dt` is the gap to the next session, and every `dt` is the window's calendar gap. On target rows, the close and adj_close returns differ by at most 1.005e-6 off the 3,865 ex-dividend rows, so 0 rows fail; over every session pair a dataset uses, target row or not, the maximum is the same 1.005e-6. Zero OHLC violations, at one float32 ulp or at the file's decimal quantum; no non-positive price or volume. The target is a **price** return, not a total return: on the 3,865 ex-dividend rows it is lower by the dividend yield. Both legs read the vendor's own columns, so neither can see a price error common to `close` and `adj_close` (Part 1) | `ld/ld4.json` |
| LD5 | 40 cache files. Zero duplicate sessions, zero missing business days that are not NYSE closures, and zero sessions on a closure or a weekend. Every file's first and last session is the expected one. `dt` takes the values 1, 2, 3 and 4 days, and `target_dt` 1 to 4 | `ld/ld5.json` |
| LD6 | `days_since_report` >= 0 on every row. **All 15 columns equal bit for bit their causal recomputation from the cache** (52-week extremes over the trailing 252 rows, the share count as of its filing date, cost basis from the first row), in all 172 pairs. Listed: 251 warm-up rows per ticker-window (the 52-week columns' `min_periods=1`); constant columns `cost_basis` (172 of 172 pairs), `split_ratio` (110) and `dividend` (26); 4,810 pair-weighted rows with a same-day filing (Part 3.2), causal by date only: the archive holds no acceptance times, so whether those filings preceded the close, which the plan's "no future information" needs under `current` alignment, is not shown | `ld/ld6.json` |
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
    `market_cap`: 4.8% for MRK and 4.9% for HON from the recorded events. HON's first cached 2015 dividend against its
    published amount implies 1.060 in all, so about 1.1% of HON's adjustment comes from no recorded event (the same
    probe gives exactly 4, 40, 3, 4 and 1.048 for AAPL, NVDA, WMT, NEE and MRK; Part 10, lane A).

  The cumulative later-split factor at a dataset's first row:
  - megacap5 2015-2022: NVDA 40, AMZN 20, GOOGL 20, AAPL 4, MSFT 1;
  - megacap5 2017-2024: NVDA 40, AMZN 20, GOOGL 20, AAPL 4;
  - megacap5 2019-2026: NVDA 40, AMZN 20, GOOGL 20, AAPL 4;
  - aapl: 4;
  - c1: NEE 4.
  Two actions are in no cache file but show in the SEC series (`ld/ld7.json`, `sec_series_splits`):
  - WMT's share count triples in the filing of 2024-03-15 (x2.993; WMT's 3:1 split of 2024-02-26), so C2's WMT
    prices, downloaded after it, are a third of as-traded;
  - HON's share count halves in the filing of 2026-07-23 (x0.5002). The archive cannot say why, but C2's HON levels
    are not doubled: that dividend probe gives 1.060, where a 1-for-2 reverse split the vendor applied would give
    about 0.52 (C2 was minted on 2026-12-02, after that filing).
  `market_cap` multiplies an adjusted close by an as-filed count. Even after D-1's correction, its level is therefore
  off by every split after the window: AMZN and GOOGL x1/20 and NVDA x1/10 in megacap5 2015-2022, NVDA x1/10 in
  2017-2024, WMT x1/3 in C2; HON's is also low there by the 1.1% that no recorded event explains. These levels are constant within a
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
  archive cannot give a `days_since_report` there. The three columns are therefore EXCLUDED wherever D-2 lies. The NVDA
  and AAPL steps in the same datasets are correctable, but they cannot lift an exclusion.
- **Placebo arm (PR-7.1; R2 in the corrections script).** Where the three columns are dropped, the placebo drops
  `days_since_week52_high`, `volume` and `cost_basis` instead. These are the USABLE columns of nearest log
  level-to-spread ratio on the cells' training folds (0.745, 0.704 and 1.531 against 0.959, 0.673 and 1.555 at
  look-back 32), the same choice for every cell.

**Freeze.** This section, Parts 1 to 3 and Part 5's plan were written before any recomputation ran. The note's sha256
at that moment (2026-12-03T17:46:40Z) is `fbb942fa462df90b0cfb95ae45ddd80c4994f64c061efdd5515901f581368154`,
recorded in `tmp/reeval/ld/rulings_frozen.sha256`; that version is kept byte for byte as
`tmp/reeval/ld/note_at_rulings_freeze.md`. The rulings it froze are `ld/rulings_and_corrections.json` as written at
17:42:54Z (sha256 `c4de937ccc51...`). The committed copy (`40cb07b4`) was rewritten at 17:51:14Z, after the first
read, by a cosmetic script fix, and equals it except in its provenance block. These two `tmp/` files and the per-row
outputs in `tmp/reeval/ld/rows/` are outside git and inside this worktree: they must be archived before it is
removed (the retention ruling).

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
  2,400 cross-validations, which this line estimated at 3.4 CPU-hours and judged beyond its brief. The carried rows'
  own changes are reported. Amended by the result review (Part 10): at Part 5.2's measured 2.8 CPU-seconds per
  cross-validation the run is about 2 CPU-hours, within the brief. It is deferred to Phase 2, before E0's share
  verdict, and a bounded re-run of D's top 8 configurations stands in for it until then (Part 6).

### 5.2 Results (written after the freeze; first read 2026-12-03T17:50:27Z)

All results are from `ld/recompute.json` (`util/ad-hoc/2026-12-03_lmu_reeval_ld_recompute.py`, 85
cross-validations, 4 workers, BLAS 1 thread, 241 worker CPU-seconds) and the post-hoc `ld/recompute_posthoc_f1raw.json`.

**Reproduction (PR-4.4).** 39 of 39 as-run cells reproduce bit for bit: every fold r2 is equal as a float64 to every
stored copy of the record. For C.3 every fold's max eval \|z\| is equal too, 823.2307838826213 included. **No cell
is NOT REPRODUCED.** A cosmetic re-run of both scripts after a prescreen fix gave the same payloads; the pre-fix
copies are in `tmp/reeval/ld/pre_fix/`.

**(a) C.3 mechanism 3: EXPLAINED (PR-4.7).** aapl 2017-2024 look-back 64, linear/gcv, d 16, theta 21:

| Fold | r2 as run | r2 corrected | max eval \|z\| as run (column) | max eval \|z\| corrected (column) | `total_shares` max \|z\|: as run, corrected |
| --- | --- | --- | --- | --- | --- |
| 0 | -3.885e13 | -3.885e13 | 4.2e9 (`week52_low` o0) | the same | 20.6, 20.6 |
| 1 | -0.0688 | -0.0688 | 32.8 (`days_since_week52_high` o15) | the same | 6.9, 6.9 |
| **2** | **-10.7819** | **-0.2742** | **823.2 (`total_shares` o15)** | 40.0 (`week52_low` o3) | **823.2, 3.8** |
| 3 | -0.2820 | -0.2682 | 52.3 (`week52_low` o15) | the same | 4.8, 2.6 |
| 4 | -0.0906 | -0.1015 | 17.2 (`days_since_week52_low` o15) | the same | 1.7, 3.1 |

With the split correction, fold 2's r2 is above -1 and its `total_shares` \|z\| falls 215-fold, below 82.3. The
\|z\| 823 column was AAPL's split step (2020-10-30), which lies inside fold 2's eval block: the link that
juniper-data#562 proposed is settled. The cell's cv_r2 stays at -7.8e12 because fold 0's mechanism 1 (a constant
`week52_low`) is not a data defect. Fold 2's remaining \|z\| of 40 is the covariate shift of mechanism 2.

**(b) F.1's raw-input volatility failures: both PARTLY EXPLAINED.** Linear/gcv, d 16, theta auto, target \|y\|:

| Cell | R2 vs train mean: as run | with the ruling | placebo arm | blow-up fold: as run, with the ruling | Verdict |
| --- | --- | --- | --- | --- | --- |
| megacap5 2015-2022 lb32 (columns dropped) | -2.2008 | **-0.0175** | -2.2392 | fold 4: -12.975, -0.231 (placebo -13.158) | partly explained |
| megacap5 2017-2024 lb64 (columns corrected) | -2.5578 | **-0.3281** | (none) | fold 3: -14.868, -1.476; fold 2: -1.648, -0.100 | partly explained |

- The dropped arm beats the placebo arm: 1 - SSE(ruled) / SSE(placebo) = +0.686, and the R2 difference is 2.222,
  above 1.100. Both cells rise past half the distance to 0 and stay below 0, so neither is fully explained.
- The 2017-2024 cell's fold 3 remains a blow-up (-1.48, below -1) after the correction. That residue is not D-1 or
  D-2.

**(c) The carried rows on the 12 touched datasets** (the 8 untouched D and C datasets enter unchanged):

| Row | Set | mean cv_r2: before, after | mean pooled R2 vs train mean: before, after | mean theta+ | A.6 (harness lag): before, after |
| --- | --- | --- | --- | --- | --- |
| (a) rff, ridge 1e5 | D (12) | -0.00361, -0.00361 | -0.000007, -0.000007 | 6.8e-8, 3.9e-8 | 0 of 12, 0 of 12 |
| (a) | C (8) | -0.00198, -0.00198 | -0.000009, -0.000009 | 1.3e-7, 1.3e-7 (one untouched dataset) | 0 of 8, 0 of 8 |
| (c) rff, ridge 1 | D | -0.09477, -0.08353 | -0.07328, -0.06680 | 0, 0 | 0, 0 |
| (c) | C | -0.07270, -0.07311 | -0.05510, -0.05515 | 0, 0 | 0, 0 |
| (d) linear, gcv | D | -0.21618, -0.17392 | -0.16051, -0.10602 | 0, 0 | 0, 0 |
| (d) | C | -0.12956, -0.12897 | -0.09245, -0.09174 | 0, 0 | 0, 0 |

- **No touched cell gains skill.** Two touched cells have R2 above 0 before and after, both row (a) on aapl
  2015-2022 (+4.23e-7 to +7.91e-8 at look-back 32, +3.91e-7 to +3.83e-7 at 64): Delta theta+ is -3.4e-7 and
  -7.8e-9 there, and D's mean theta+ goes from 6.8e-8 to 3.9e-8, a trace removed (about 1e-3 of SESOI_U2,1,
  0.00044) and none added. The other 34 are below 0 before and after, so their Delta theta+ is 0: 23 move toward 0
  (VARIANCE ONLY, PR-3.3) and 11 away from it (largest: row (c) on megacap5 2015-2022 look-back 64, -0.0621 to
  -0.0750). The A.6 outcome at lag 15 (PR-3.9) is skill on no touched cell either way. A.6's
  confirmation rule (two of C1 to C3 at one look-back) is unmet before and after for all three rows.
- The largest single change is row (d) on aapl 2015-2022 look-back 32, -0.318 to -0.102.
- **DATA's contrast against the placebo** (PR-7.1, megacap5 2015-2022), as the R2 of the ruled arm minus the
  placebo's:
  - row (c): +0.0072 at look-back 32 and -0.0110 at 64;
  - row (d): +0.0073 and -0.0058;
  - row (a): -4.8e-7 and -1.2e-6.

**(d) POST HOC: F.1's raw-input row on every touched D dataset.** Decided at 17:52Z, after reading (b); 13 more
cross-validations; 6 of 6 as-run cells reproduce.

- The row's D mean cv_r2 goes from **-0.9341** (the study's F.1 number, reproduced) to **-0.2777**.
- Its mean pooled R2 against the train mean goes from -0.571 to -0.054. Datasets with that R2 above 0 go from 4 to
  7 of 12.
- A.6 skill: 0 of the 8 touched datasets, before and after.

## 6. E0 (PR-4.5, PR-4.6)

- **Presence: SUPPORTED.** At least one defect (PR-4.1) exists: D-1 and D-2 are failures of LD1 and LD2 on columns
  that study cells used. Every raw-input, `window_z` and `logrel` configuration reads `total_shares`, `market_cap`
  and `days_since_report`.
- **Share: waits for T1.2** (Phase 2) and for the factorial's DATA main effect (PR-4.6, PR-7.4), which decides it on
  the confirmation cells. No share verdict is issued here. The measured changes, all from Part 5.2(c):
  - Delta theta+ is 0 on every carried cell on C, and on D on all but two: row (a) on aapl 2015-2022, -3.4e-7
    (look-back 32) and -7.8e-9 (64), where R2 is barely above 0 before and after; D's mean theta+ goes from 6.8e-8
    to 3.9e-8.
  - Delta mean pooled R2 on D: (a) -0.00000003, (c) +0.0065, (d) +0.0545. On C: (a) -0.00000006, (c) -0.00005,
    (d) +0.0007.
  - The A.6 outcomes of the carried rows, as the study selected them, are unchanged on the recomputed cells: 0 of 12
    on D and 0 of 8 on C for each row, and the confirmation rule is unmet before and after.
- **Deferred to Phase 2: PR-4.6's re-selection on D** (Part 5.1). Rows (c) and (d) are fixed by A.6's definitions;
  only (a) and (b) are chosen by rank, so only a configuration that overtakes (a) would change a carried row. Row
  (a), the constant predictor in all but name, moved by under 1e-6. The result review's lane R re-ran D's ranks 2
  to 8 on the 8 touched D datasets (as-run reproduced bit for bit): with the rulings, ranks 1 to 8 keep their order
  and (a) leads by 1.34e-5 (`reports/2026-12-03_lmu-skill-reevaluation/validation/ld-review/lane-R_extra_resel.json`).
  Ranks 9 and below trail (a) by at least 3.3e-4 and were not re-run. The full re-selection over the study's 302
  configurations (about 2,400 cross-validations, about 2 CPU-hours) runs in Phase 2, before E0's share verdict,
  which waits for T1.2's floors in any case. Until it runs, the A.6 outcomes above are those of the rows as the
  study selected them on the uncorrected data.
- **Reported beside the share (PR-4.7):** C.3 mechanism 3 is EXPLAINED; F.1's two raw-input failures are PARTLY
  EXPLAINED.

## 7. Study conclusions each defect touches

Study sections are those of `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`.

- **C.3 (the GCV blow-up) and its mechanism 3.** Mechanism 3 is D-1 (Part 5.2a). Mechanism 2's largest \|z\| on the
  d 2 probe (86, `market_cap` order 0, fold 2) is D-1's post-step level: its eval window (2020-11-20 to 2021-02-24)
  lies wholly after AAPL's step. Recomputed by the result review (lane R, post hoc;
  `reports/2026-12-03_lmu-skill-reevaluation/validation/ld-review/lane-R_extra_d2probe.json`): with the correction
  that fold scores -1.31, not -10,097 (\|z\| 14.4), and folds 3 and 4 score -7.33 and -1.37, not -131 and -10.7; folds 0 and 1 (before the step; fold 1 -179) are unchanged. So mechanism 2's
  magnitudes are largely D-1, though every fold 1 to 4 stays below -1. Mechanism 1 (rounding-noise
  standardisation of a constant `week52_low`) is not a data defect. So C.3's claim that the GCV path blows up stands,
  and its fold 0 magnitude does not change. Part E's prototype fixes (std_guard, null_abstain, clamp, const_guard)
  were scored on D with D-1 present; their effect on mechanism 3's fold is partly a data effect. They were not
  recomputed.
- **The 2026-10-04 blow-up note's unexplained figure.** Line 195 of
  `notes/JUNIPER_2026-10-04_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-INVESTIGATION.md` records AAPL's `total_shares`
  coefficient of variation, 0.62 (AAPL 2015-2022, look-back 64), without a cause. It is D-1: on aapl 2015-2022
  look-back 64 the column's coefficient of variation is 0.620 over every window step as minted and 0.109 with the
  split correction (Part 10, lane A).
- **H3 (representation matters), touched in its premise and its measurement.**
  - Premise: the premise that raw levels "differ between tickers by orders of magnitude" is partly LD7's later-split
    factors (x4 to x40 inside megacap5, Part 3.2) and D-1's mixed units.
  - Measurement: raw, `window_z` and `logrel` read the defective columns. `logrel`'s log ratios of `total_shares`
    and `market_cap` to the window's last value jump by log(ratio) in every window that straddles a step. `returns`,
    `returns_min`, `ret_range`, `absret` and `absret_range` read none of them and are untouched.
  - D's finding that `logrel` is worse than raw at linear/1000 and catastrophic under linear/gcv was measured with
    the defect. The factorial's INPUT factor, crossed with DATA (PR-7.1), restates it in Phase 3.
- **Every raw-input row on the 28 datasets with D-1 or D-2.** These are:
  - S1's knob sweep (all raw) and the selection over 302 configurations (G.1; not re-run: PR-4.6's re-selection is
    deferred to Phase 2, Part 6);
  - the carried rows (a), (c) and (d) on D, and on C1 and C3's megacap5 (Part 5.2c: no skill gained; a trace of
    theta+ removed on row (a)'s two aapl 2015-2022 cells);
  - S2, S4 and S4b's raw rows;
  - C.2's d, theta and ridge trends on raw inputs;
  - F.1's raw-input rows (Part 5.2b and 5.2d), and F.2's rows under `current` on raw inputs (-0.934 to -11.70) and
    on `window_z`;
  - H2's alignment rows on D (S2's raw, `window_z` and `logrel` rows under `current`; raw -295,856 at linear/gcv).
    `current` is also the one alignment through which a same-day filing at a window's last row (4,810 rows,
    Part 3.2) reaches the memory;
  - the held-out G.4 runs on touched D datasets (their models train on D-1 rows).
  The study's E3 evidence, "raw levels make linear/gcv fail on \|r\| (-0.9341 raw against +0.0772 `ret_range`)"
  (quoted by the plan's E3 row), becomes -0.2777 against +0.0772 with the rulings applied (post hoc, development
  cells): the rulings close about 65% of the gap (1.011 to 0.355), or 69% if megacap5 2015-2022's two cells are
  measured against their placebo arms, as PR-0.7 (11) defines DATA's contrast where a column is dropped (the
  look-back 64 placebo arm alone moves cv_r2 from -0.237 to -0.684). That is a change in a mean of cv_r2, which is
  unbounded: three cells with blow-up folds carry 6.67 of the 7.88 summed change (megacap5 2015-2022 look-back 32,
  megacap5 2017-2024 look-back 64, aapl 2017-2024 look-back 64). It is a cv_r2 change on a volatility target,
  reported beside the shares and read as neither: E3's share is the factorial's INPUT main effect on theta+
  (PR-0.7 (15), PR-3.1), and E0's waits for T1.2 (Part 6).
- **Untouched:**
  - the positive control (`ret_range`, current alignment; H4, F.1's headline, G.2's 8 of 8) and F.2's `absret_range`
    trends (not its raw and `window_z` rows): their inputs are OHLC returns only;
  - every sector5 and C2 cell: all of their columns are USABLE;
  - the instrument parity of Part B, which compares code paths on the same data.
- **I.1's answer (no skill on the return target)** is consistent with Part 5.2(c): no carried row, as the study
  selected them, gains skill (theta+ moves by under 4e-7 anywhere, and only downward), and the bounded re-run of D's
  top 8 keeps their order; PR-4.6's full re-selection is deferred to Phase 2 (Part 6). E0's share is left to T1.2
  and the factorial.
- **Caveats for S** (LD7 and LD8, Part 3.2): the split-adjusted levels encode later actions; the share concepts are
  mixed; same-day filings; one window is lost per ticker; and the universe was chosen with hindsight (survivorship
  and look-ahead).

## 8. Issues

- **juniper-data#562** (owned by LD): the full audit as a comment, drafted in `tmp/reeval/ld/issue_562_comment.md`
  for the orchestrator to post. It settles the mechanism-3 link (EXPLAINED).
- **Further defects under PR-4.1: none** beyond #562's two. The LD7 caveats are proposed as one juniper-data issue,
  `tmp/reeval/ld/issue_equities_level_basis.md`: the levels are adjusted to the download date while the counts are
  as filed; the out-of-cache WMT and HON events; the mixed share concepts; same-day filings. It goes to the adjacent
  arc's R4 (juniper-data's feature sets) first, as does #562 itself (R4 is to cite it).

## 9. Evidence (sha256 prefixes; in `reports/2026-12-03_lmu-skill-reevaluation/ld/` each JSON file has a full `.sha256` sidecar, and the metas and `checks_summary.md` are hashed in `metas_manifest.json` and `checks_outputs.json`)

| File | sha256 | Written by |
| --- | --- | --- |
| `metas_manifest.json`, `metas/` (44) | `1b425361` | `util/ad-hoc/2026-12-03_lmu_reeval_ld_metas.py` |
| `nyse_closures_2014_2026.json` | `5bcd25f4` | `..._ld_checks.py calendar` |
| `ld1.json` to `ld7.json` | `c9ac9446`, `989eda4d`, `5670157c`, `76d91520`, `7d7e32e1`, `88a4cb69`, `e2075039` | `..._ld_checks.py run` (path A) |
| `panels.json`, `defects.json`, `checks_summary.json`, `checks_summary.md`, `checks_outputs.json` | `cf9df3fa`, `381244e8`, `0dc1eb44`, `eeed50c2`, `99bb838e` | `..._ld_checks.py run` |
| `rebuild_and_compare.json` | `4210c3b2` | `..._ld_rebuild.py` (path B) |
| `rulings_and_corrections.json` | `40cb07b4` | `..._ld_corrections.py` (re-run at 17:51Z, after the first read, for a cosmetic fix; payload equal to the frozen-time `c4de937c`) |
| `recompute.json` | `d910f6c7` | `..._ld_recompute.py` |
| `recompute_posthoc_f1raw.json` | `85eacec3` | `..._ld_posthoc_f1raw.py` (POST HOC; re-run after a cosmetic fix, payload equal) |

Each output records the activation record (environment, pin check, BLAS threads), the pre-registration's sha256
and version, and its inputs' sha256. The per-row predictions, train means and targets of every recomputed arm are
in `tmp/reeval/ld/rows/` (98 files). They are price-derived and not committed; each file's sha256 is in
`recompute.json` and `recompute_posthoc_f1raw.json`. The event order (calendar frozen, checks, rulings frozen,
recomputations read) is in `tmp/reeval/ld/LD_LOG.md`. Until the result review, every LD script wrote into this
directory, with no other option, and regenerated each sidecar with its file, so a partial or seeded re-run could
replace the evidence without any sidecar failing. It happened once, during the review: at 2026-12-03T18:16:23Z a
review lane's one-dataset seeded run overwrote 12 files, which were restored byte for byte (Part 10). Every LD script
that writes now writes here only with `--publish` (default: a new directory under `tmp/reeval/ld/runs/`, which also
takes the per-row files and the calendar's freeze record), and `..._ld_checks.py run --only` is refused with
`--publish`. The committed outputs were written before that guard existed, by the script versions below. Each sha256
is the one the outputs' provenance records (`script_sha256`), except the shared module's, which no output records.
The guard's diff, `reports/2026-12-03_lmu-skill-reevaluation/validation/ld-review/editor_E4_guard.diff`, reversed on
the guarded scripts, gives these versions back byte for byte.

| Script (`util/ad-hoc/2026-12-03_lmu_reeval_ld_*`) | sha256 of the version that wrote the committed outputs |
| --- | --- |
| `..._ld_common.py` (shared; its file was last written at 17:26:05Z, before the first output) | `69c2f9f485d298cfa6489beffff213e431404b3916fef4c517f051ecba938ef9` |
| `..._ld_metas.py` | `a0aa39887ec3f8bae0b23e6727fdeef3539abc083e3194888c42bea6e8ce3f43` |
| `..._ld_checks.py` | `9d32a0d52c3e6b81ba615cf93e94ffe5084a867e15fb07e62a15edbaf58ba699` |
| `..._ld_rebuild.py` | `4c2061d1ee65697c1702993fcec6dcce6dba0b0ca5292f9b4438af0f61c214f7` |
| `..._ld_corrections.py` | `37754fd1333a16ca1dc47516fd0c71293a4f03d39f45202eb34d0e1c02407648` |
| `..._ld_recompute.py` | `815eebffe73d5972056d5a00f55e169bddb6373747315d5d5e2a38c1fa821ea8` |
| `..._ld_posthoc_f1raw.py` | `6470ddb72e933687d1e51a62e92a723ba66cae7d2e3bce505b1d10ecb211054d` |

Immediately before landing, run `util/ad-hoc/2026-12-03_lmu_reeval_ld_verify_outputs.py` (read-only): it checks every
file here against the hashes recorded outside it.

## 10. Validation record

### Result review, 2026-12-03 (HIGH rigor, three lanes)

Three blind lanes (plan Part 5A) re-derived the evidence from the source rather than from this note. Their findings,
fixes, lane A's incident record and lane R's two extra outputs are archived in
`reports/2026-12-03_lmu-skill-reevaluation/validation/ld-review/`: `lane-I_findings.txt`, `lane-A_findings.txt`,
`lane-R_findings.txt`, the matching `lane-*_fixes.json`, `lane-A_INCIDENT.txt`, `lane-R_extra_resel.json` and
`lane-R_extra_d2probe.json` (the last two with sidecars). The editor's hand merges and rewording are
`editor_fixes.json` there, the output check `editor_E5_output_verification.json` and the guard's diff
`editor_E4_guard.diff`. The lanes' scripts and other outputs stay in `tmp/reeval-ld-review/` (gitignored). None was
copied, because none passes every gate of the arc's common rules: most lack the file header and the
pre-registration constant, and lane R's `lane_r_recompute.py`, which has both, fails the CodeQL prescreen (an unused
local).

Parts 1 to 4 and 5.1 were frozen at 17:46:40Z (Part 4). The review amended them after the freeze; each amendment is
listed below, and the frozen text remains the copy whose sha256 Part 4 records.

- **Lane I: independent implementation.** It re-implemented LD1 to LD6 from the archive alone (numpy and the
  standard library), froze its results at 18:15:21Z before opening this note or any LD output, then diffed them pair
  by pair. All 172 (dataset, ticker) pairs agree:
  - LD1's ten recorded split and distribution events, the 60 ruled steps per column in 28 datasets, their factors,
    dates and lags;
  - the 138 defects, identical by check, dataset, ticker, column and rows;
  - LD2's 1,674 zero rows; LD3's 44 metas and 4,038 ex-dividend rows;
  - LD4's 289,798 targets, bit for bit, and D5's two bounds;
  - LD5's calendar (104 closures in 2015-2025) and sessions; LD6's 15 columns, bit for bit.

  Its 22 pair-level disagreements are LDR-I-2 (8) and LDR-I-8 (14), and change no verdict. A re-run of path A,
  redirected into the lane, reproduced every committed payload (provenance aside).
- **Lane A: attack every "no defect", "pass" and USABLE.** It seeded defects into copies of datasets and re-minted
  them through path A. The checks catch a placeholder and a stale run (LD2), a dividend missing from the action
  column (LD3), a target error with the LD4 gate open, a missing session (LD5) and a look-ahead (LD6). They miss a
  price error common to `close` and `adj_close` (LDR-A-1), a split missing from the action column (LDR-A-6) and a
  target error where the gate is closed (LDR-A-5). Also re-derived and matched: the 289,798 windows, the meta
  checksums from the archived arrays (44 of 44, LDR-A-13), three counts from the NPZ windows alone (LDR-A-15), the
  rulings (598, 44 and 18 dataset-columns), the placebo choice, PR-4.7's thresholds, the cited generator lines, the
  NYSE calendar, and the absence of price rows in `ld/`.
- **Lane R: re-run every recomputation.** In a clean shell (`env -i`, `activate()` first, one BLAS thread, four
  processes):
  - 45 of 45 as-run cells reproduce bit for bit against every stored copy;
  - all 98 cross-validations equal `recompute.json` and `recompute_posthoc_f1raw.json` (fold r2 bit for bit, `dm_t`
    within 5.3e-16 relative, A.6 flags equal);
  - C.3 mechanism 3 is EXPLAINED, and F.1's two cells are PARTLY EXPLAINED under either reading of the placebo
    condition;
  - the corrections equal its own exact correction bit for bit on all 22 CORRECTED datasets (7,879,280 values), and
    the placebo picks equal its own.

  Beyond the line, it recomputed the d 2 probe (R-2) and re-ran D's ranks 2 to 8 with the rulings (R-4; 112
  cross-validations). About 1,050 CPU-seconds in all.
- **Findings**: 0 BLOCKER, 4 MAJOR, 15 MINOR, 13 NIT (lane I 1, 2 and 6; lane A 2, 9 and 4; lane R 1, 4 and 3).
  Every finding is accepted. Of the 56 fixes, 46 applied cleanly; 9 met another lane's text (one OVERLAP, eight
  NOT-FOUND) and were merged by hand into the text the fixes before them produced; LDR-I-1's script fix is replaced
  by the output guard. None was rejected.

| ID | Severity | Finding | Verdict |
| --- | --- | --- | --- |
| LDR-I-1 | MAJOR | Every LD script wrote into the committed directory and regenerated the sidecars | APPLIED: the `--publish` guard (E4, below) replaces its script fix; Part 9 says so |
| LDR-I-2 | MINOR | LD2's stale reading (D4) was undisclosed; NVDA's rounded counts repeat over 145 to 248 sessions | APPLIED (Part 3, LD2 row) |
| LDR-I-3 | MINOR | "No share count was filed before 2016-02-11" claims the world; the archive shows only itself | APPLIED (Parts 1 and 4) |
| LDR-I-4 | NIT | "Zero unruled steps" holds only through D3 (GOOGL's change from 0) | APPLIED |
| LDR-I-5 | NIT | The zero rows are themselves below 100,000 | APPLIED, in LDR-I-2's text |
| LDR-I-6 | NIT | A dividend on a file's first session cannot be confirmed | APPLIED |
| LDR-I-7 | NIT | D5's two readings bracket the precision rather than derive it | MERGED into LDR-A-5 (one LD4 text) |
| LDR-I-8 | NIT | LD4's `adj_close` leg ran on target rows only | APPLIED |
| LDR-I-9 | NIT | 45 evidence files have no sidecar | APPLIED (header, Part 9 heading, #562 draft) |
| LDR-A-1 | MAJOR | The vendor's prices are not shown: an error in both `close` and `adj_close` passes LD1 to LD6 | APPLIED (Part 1, LD4 row, both drafts) in E3's terms |
| LDR-A-2 | MAJOR | PR-4.6's re-selection was not run, yet "no A.6 outcome changes" was stated flatly | APPLIED per E2 (below): every flat claim reworded; text MERGED with R-1 (Part 1) and R-4 (Part 6) |
| LDR-A-3 | MINOR | "Variance only", "Delta theta+ is exactly 0" and "no touched cell above 0" are false | MERGED into R-1 |
| LDR-A-4 | MINOR | "65% of the gap" reads a post hoc mean of unbounded cv_r2 as a share | MERGED with R-3 (Part 7) |
| LDR-A-5 | MINOR | D5's decimal reading takes its quantum from other files; a closed gate reads `ld4_pass` true | APPLIED with LDR-I-7; the script's latent `ld4_pass` defect is disclosed, not changed (E4 changes no computation) |
| LDR-A-6 | MINOR | LD3's split-presence leg compares the cache with itself | APPLIED |
| LDR-A-7 | MINOR | The 2026-10-04 blow-up note's unexplained 0.62 is D-1 | APPLIED (Part 7) |
| LDR-A-8 | MINOR | Part 7 omitted H2's and F.2's rows under `current`, through which a same-day filing reaches the memory | APPLIED (three spans) |
| LDR-A-9 | MINOR | HON's factor is 1.060, not under 5%; the archived HON levels are not doubled | APPLIED (Part 3.2, level-basis draft) |
| LDR-A-10 | MINOR | The freeze's evidence lives only in `tmp/` | APPLIED (Part 4 names both sha256); archiving `tmp/reeval/ld/` is left to the orchestrator (below) |
| LDR-A-11 | MINOR | The #562 draft says "mostly this issue" and states the carried-row claims flatly | First span MERGED into R-5; second APPLIED, reworded per E2 |
| LDR-A-12 | NIT | The NPZ keys left unchecked are not named | APPLIED |
| LDR-A-13 | NIT | LD3's checksum leg compares the meta with the registry; the arrays reproduce it 44 of 44 | APPLIED |
| LDR-A-14 | NIT | D-2's root cause (the predecessor registrant) is not stated | APPLIED (#562 draft: the cause and the suggested fix) |
| LDR-A-15 | NIT | Path B recounts 17 headline counts, not every headline number | APPLIED (Part 2, #562 draft) |
| R-1 | MAJOR | "VARIANCE ONLY" and "Delta theta+ is exactly 0" are false on row (a)'s two aapl 2015-2022 cells | APPLIED, merged with LDR-A-3 (Parts 1, 5.2(c), 6 and 7) |
| R-2 | MINOR | Mechanism 2's \|z\| 86 row is D-1's post-step level, not the step; recomputed | APPLIED (Part 7) |
| R-3 | MINOR | 65% is 69% under PR-0.7 (11)'s placebo contrast | APPLIED, merged with LDR-A-4 |
| R-4 | MINOR | The reason given for the re-selection was misdirected; D's top 8 re-run, order unchanged | APPLIED, merged with LDR-A-2 (Part 6) |
| R-5 | MINOR | The #562 draft's "mostly" is PARTLY EXPLAINED | APPLIED |
| R-6 | NIT | Row (a)'s Delta mean pooled R2 is negative, not +0.000000 | APPLIED |
| R-7 | NIT | Row (a)'s placebo contrast lacked its sign | APPLIED |
| R-8 | NIT | The committed rulings file postdates the first read | APPLIED (Part 9) |

- **The incident (lane A's own; LD's evidence unchanged).** At 18:16:23Z lane A's first seeding script patched the
  output directory on a second copy of `..._ld_common.py`, so path A wrote a one-dataset run over 12 committed files
  (`ld1.json` to `ld7.json`, `panels.json`, `defects.json`, `checks_summary.json` and `.md`, and
  `checks_outputs.json`, with their sidecars). Lane A re-ran the unchanged path A into its own directory with the
  original activation and write times; every regenerated file equalled the original, and it copied them back. Lane I
  found every Part 9 prefix verifying again at 18:19:45Z; lane A had reset the mtimes by about 18:25Z. Record:
  `lane-A_INCIDENT.txt`.
- **E5: the committed outputs verified.** `util/ad-hoc/2026-12-03_lmu_reeval_ld_verify_outputs.py` (read-only) checks
  every file under `ld/` against hashes recorded outside it: Part 9's prefixes (18 files), `checks_outputs.json`'s
  digests (11), `metas_manifest.json`'s (44), and the full digests that later outputs' provenance records of their
  inputs (6). All 79 files pass, all 17 sidecars verify, and no file is uncovered
  (`editor_E5_output_verification.json`, which also records this note's sha256 at the time of the check).
- **E4: the output guard.** Every LD script that writes (`metas`, `checks`, `rebuild`, `corrections`, `recompute`,
  `posthoc_f1raw`, through `..._ld_common.py`) writes into `ld/` only with `--publish`. The default is a new directory
  under `tmp/reeval/ld/runs/`, which also takes the per-row files and the calendar's freeze record, and
  `checks run --only` is refused with `--publish`. No computation changed: the diff touches output paths, argument
  parsing and the guard only. The committed outputs were written before it, by the versions Part 9 lists.
- **E2: PR-4.6's re-selection deferred.** It was not run here. What was measured: the carried rows' A.6 outcomes on
  the recomputed cells (unchanged, Part 5.2(c)) and lane R's bounded re-run of D's top 8 configurations (order
  unchanged, (a) ahead by 1.34e-5; `lane-R_extra_resel.json`). The full re-selection over the study's 302
  configurations runs in Phase 2, before E0's share verdict, which waits for T1.2's floors in any case. The A.6
  outcomes PR-4.6 governs are those reported beside E0's share, so deferring the re-selection to before that verdict
  keeps PR-4.6's order.
- **Left for the orchestrator** (LDR-A-10): `tmp/reeval/ld/note_at_rulings_freeze.md`, `rulings_frozen.sha256`,
  `pre_fix/` and `rows/` (the 98 price-derived files PR-3.1's bootstrap needs) live only in this worktree's `tmp/`,
  and must be archived before the worktree is removed. This review did not open them.
- **Data.** No file in `ld/` or in the archive above holds a price row. No JSON value in any of them equals a
  price-like value of the archived cache (a non-integer above 1, or an integer of 100,000 or more; as parsed, as
  float32, or rounded to 2, 4 or 6 decimals). Every text match is a section number, a factor, a percentage or a
  statistic, and no line is led by a date. The scanner and its output are
  `tmp/reeval-ld-review/editor/price_scan.py` and `price_scan.json` (gitignored).
- **Gates.** The eight scripts this review changed or added (`..._ld_common.py`, the six that write, and
  `..._ld_verify_outputs.py`) pass G-TMP, G-PATH, the CodeQL prescreen and pre-commit, and none has a module-level
  loop. The note passes pre-commit. The configuration excludes `reports/`, so the archived files were checked
  directly: every JSON file parses and none holds a system-temp literal. Lane R's two JSON outputs each hold one
  home-directory literal, the data client's root in `activate()`'s record, as LD's own `recompute.json` does.
- **Verdict**: no lane found a BLOCKER; the note stands with the fixes above.
