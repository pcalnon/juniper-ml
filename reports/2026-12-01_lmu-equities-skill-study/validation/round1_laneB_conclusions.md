# Round 1, lane B (conclusions and statistics) -- the validator's final report, verbatim in substance

Agent: general-purpose, run 2026-12-02 from session 75283d98; scripts and outputs in `validation-laneB/` (`s02` to
`s06`; they import the harness read-only; its recomputation matches F.1's mean dm_t 2.97).

1. **BLOCKER -- the positive control is significant only at the harness's Newey-West lag of 7.** Its per-date loss
   differential is strongly autocorrelated (ACF(1) up to 0.68, ACF(20) 0.06 to 0.22). Datasets with dm_t > 2: 20/20
   at lag 7, 13/20 at lag 15, 7/20 at lag 30 (`s05`). At lag 15 all four C1/C2 datasets fall to 1.65-1.72, so the
   control fails A.6's "two of C1 to C3". Wording: "significant at lag 7; at lag 15, 9/12 on D and only C3 among the
   confirmation sets".
2. **MAJOR -- little power; the null is informative only about large effects.** Injecting a known signal into the
   real returns with a predictor that knows it (200 reps, `pooled_metrics`; `s04`, `s06`), 80% detection by A.6's
   per-dataset criterion needs R2 of about 0.006 (shrunk predictor) to 0.025 (full scale) for one ticker, about
   0.0013 to 0.006 for a five-ticker pool -- upper bounds; a fitted model does worse. The control's R2 (0.14-0.26)
   is 25 to 200 times larger.
3. **MAJOR -- two of the three carried rows cannot detect the forecastable |y| on raw inputs.** On |y| with raw
   inputs row (c) has skill on 0/12 D datasets, row (d) on 1/12; row (a) passes 9/12 at R2 +0.0001 (for a
   near-constant predictor dm_t tests the direction of the deviation, not the size of R2). F.1's "the readout
   cannot scale raw price levels into it" is refuted: rff ridge 1000 on raw inputs has R2 > 0 on 12/12, skill on
   10/12. The raw linear/gcv failure is the C.3 blow-up (R2 -2.2 and -2.56 on megacap5; sector5 +0.05 to +0.18).
4. **MAJOR -- Part D says "Part G tests whether it holds out of sample"; G does not** (no returns_min / ret_range
   row in g06). Within folds the IC is -0.024, negative in 10/12 datasets and 45/60 folds. "Untested out of sample".
5. **MAJOR -- the confirmation data overlap D.** C3's crossval pool shares 67-68% of its (ticker, date) rows with
   D's 2017-2024 pools; every row of each megacap5 / sector5 2017-2024 test partition (C4) sits inside C3's pool, so
   it was scored before C4 was "read once"; C1/C2 share D's period and volatility regime. Disclose in A.4, G.2, G.4.
6. MINOR -- trends that are noise or metric-dependent (paired over 12 correlated datasets): d3 - d4 = +0.0057, 6/12
   positive, megacap5 peaks at d8, by dm_t d1 is best -> "optimum in d 2 to 8; the default 16 is past it (12/12)";
   theta 21 - 42 = +0.0006 (7/12), by dm_t 42-63 best -> "a plateau from about 10 to 63 days"; `current` raises
   cv_r2 (window_z only 7/12) but LOWERS dm_t on 12/12 for ret_range and absret; range +0.010 to +0.030; LMU minus
   rolling mean +0.0071 cv_r2 (7/12, all megacap5), -0.0029 R2 (4/12) -> "indistinguishable"; panels: a per-ticker
   train mean with no memory scores R2 +0.024 to +0.046 and dm_t 7 to 10 on every D pool; by R2 vs train mean AAPL is
   +0.161 vs +0.203 and +0.255 -- the cv_r2 gap is mostly that metric's eval-mean reference plus between-ticker
   levels.
7. MINOR -- headline yardstick: C.1 / I.1 use cv_r2 > 0 (scored against the eval fold's own mean); 30 return cells
   have R2 vs train mean > 0 and dm_t > 0 (max +0.0015 and +1.60). Headline the A.6 criterion.
8. MINOR -- the clamp text contradicts the numbers (same as lane A #1).
9. MINOR -- C.3 / E.1 mechanism claims beyond the probe: one dataset; its fold 2 shows a third failure mode (theta 21,
   null model at the ceiling, r2 -10.8, `total_shares` |z| 823, train std 1.7e6); const_guard leaves megacap5
   2017-2024 lb64 fold 0 at -2.0e6; "well scaled (max eval |z| 5 to 86)" is wrong (86 sigma is out of support); the
   0.1-0.2 ratios are in no stored file.
10. NIT -- pooled IC of a near-constant row is a between-fold artifact (the train-mean predictor scores -0.028 to
    +0.019 on returns, -0.13 on AAPL |y|); H1 and H3 are never adjudicated (RFF width and d contradict H1); the
    control variant was chosen on D, so it does not "select nothing"; "skill on C3" is undefined with two universes;
    row (d) is not "near-null"; "no trend" for d / theta / look-back on returns was measured only at ridge 1.0.

**Tried and failed to break**: leakage (none: target log(close[i+1]/close[i]) over rows up to i; `current` reads
row i; transforms stay in the window; normalize_features false in all 44 datasets; target_dt alone R2 about 0);
raw-input ranking of |y| (real: within-fold IC +0.11 to +0.28 on all 12); DM construction (sign, per-date sum
correct); selection bias (cannot produce this null; row (a)'s direction test is genuinely negative, mean dm_t -0.87
on C); "no evidence of skill" for the carried rows by A.6 (stands).
