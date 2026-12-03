# Round 1, lane C (code correctness) -- the validator's final report, verbatim in substance

Agent: general-purpose, run 2026-12-02 from session 75283d98; scripts and outputs in `validation-laneC/` (copied
from the worktree's `tmp/validation-laneC/`; `hload.py` loads the harness read-only). Reviewed harness: sha256
`3de20adb...` (unchanged during the review). The GCV probe gained `--feature-ratios` mid-review; its column slicing
was checked and is correct.

No bug in the harness changes any number in the note's text. One figure is plotted wrong (MAJOR), two bookkeeping
weaknesses (MINOR), two nits, and one interpretation point outside the lane.

## Findings

1. **MAJOR -- the S2 figure plots averages, not configurations.** `util/ad-hoc/2026-12-01_lmu_equities_plots.py:86-87`
   (`key = varied[0]`): a block that varies two keys is plotted against the first only, and each point silently
   averages over the second. In `figures/s2_return_prototypes.png`, rows 1-2 (`feat-linear-1000`, `feat-rff-1`)
   vary alignment x features, so each point is the mean of six input representations under a title that says
   "input representations". Example: aapl / previous / linear-1000 is plotted at -0.1705, the mean of raw -0.2457,
   window_z -0.0770, logrel -0.6091, returns -0.0606, returns_min -0.0117 and ret_range -0.0188. No plotted cv_r2,
   IC or DM-t value belongs to any configuration. The note's text is unaffected (it quotes the tables, which are
   correct). `t09_s2_figure.py` reproduces the plotted values from the plot logic. Fix: refuse blocks with more than
   one varied key, or draw one line per value of the second key; regenerate the figure.
2. **MINOR -- resume ignores the code version.** `harness.py:869-871, 931-944`: `task_id` hashes only the dataset
   checksum and the config, so a sweep resumed after a harness fix keeps the old results without warning. The six
   results files were written by five harness versions; S1 alone mixes two (270 records from `49845794...`, 882
   from `450efe2a...`); only g05 and g06 match the reviewed file. No drift: a stratified sample of 141 records (3
   per block, every file, all five versions) recomputed through `_worker` with the current harness differs in no
   fold r2, pooled metric, diagnostic or train metric (`t07_recompute_sample.py`, `t07_out.txt`). Fix: include the
   harness sha256 in the resume key, or refuse to resume into a file written by a different fingerprint.
3. **MINOR -- validation gaps, closed by the lane.** `fast-check` compares a prototype's slow path with the same
   prototype's fast path; it never compares a prototype at its identity setting with the service model, although
   `harness.py:342` cites fast-check for "scale=1.0 ... is the service's fit exactly". The g00b/c/d checks ran
   single-ticker only and not through the sweep's `_cached_pool` / `_worker` path. Closed:
   - identity settings (`t03_proto_identity.py`): gamma_scale 1.0 at three ridges, theta_multipliers [1.0] twice,
     explicit previous/raw, and feature_subset None or all 15 equal the service model bit-exactly;
   - 18 configurations no grid fast-checked (`t02_fastpath.py`; every feature transform, subsets, multi-theta with
     current alignment, ridge 0, the clamp / const_guard / null_abstain combinations, gamma x1/16, theta 365): fast,
     slow and `_worker` agree with max |dpred| = 0;
   - five-ticker pool (`t13_panel_guards.py`): 6 guard and positive-control configurations on megacap5, identical.
4. **NIT -- `canonical()` splits one model into two configurations.** `select.py:36-40`: `{gamma_scale: 1.0}` (twice)
   and `{theta_multipliers: [1.0]}` (twice) are the service model but count as separate, non-service configurations.
   The 302 ranked configurations hold 241 distinct result vectors; the rest are guards that did nothing on these
   data. The selection is unaffected: 302 / 81 / 20 reproduced with the same winners and 0 conflicts
   (`t10_select.py`, `selection_recomputed.json`). The multiple-testing count overstates distinct models (a
   conservative error), and "81 service-supported" leaves out 4 rows that are the service model.
5. **NIT -- the service/harness comparison could hide a missing fold.** `service_tables.py:102,134`: `zip` truncates
   when fold counts differ (the `exact` flag would still catch it). `MODEL_KEYS` (line 35) omits the cross-validation
   protocol, so two cells that differ only in protocol would be paired. The committed C1 and C3 comparisons match 12
   of 12 cells with all 5 folds; L1's 12 duplicates agree within 3.3e-15.
6. **Outside the lane (interpretation).** The train-mean reference does not know the ticker. On |y|, a per-ticker
   train mean alone scores R2 vs train mean +0.025 to +0.046 on megacap5 and sector5, and 0 on AAPL, so part of
   §F.2's "panels carry the skill" is a cross-sectional level effect.

## Verified correct

- **Fast path:** cache keys complete (pool cache on path, features, subset; block cache on theta, d, alignment,
  multipliers; const_guard and the target applied after the cache); per-fold theta resolution copied verbatim from
  the model; the target_dt side channel matches the service; the multi-theta column layout and the `(c % F*d) // d`
  feature mapping are correct; the datasets carry only dt and target_dt (no seq_lengths).
- **Prototypes:** the target is exactly `log(C[j+1]/C[j])` on split-adjusted prices (`t01_data.py`), so `current`
  alignment with return or range inputs has no look-ahead; the feature order matches juniper-data's
  `EQUITIES_FEATURE_COLUMNS` and every transform fills every column; `_abstain` predicts the train mean exactly
  (delta 0), so DM-t is not driven by rounding noise; the RFF random-number order matches the service.
- **Metrics:** `pooled_metrics` agrees to <= 2e-15 with an independent implementation (`t04_metrics.py`: scipy
  Pearson and Spearman with ties, a textbook Newey-West Bartlett estimator with lag floor(4(T/100)^(2/9)), a
  per-date-summed DM statistic with the correct sign); both hit rates exclude y = 0 rows.
- **Null reference:** reproduced independently (`t05_null.py`): -0.00360 / -0.00407 for y, -0.07610 / -0.95737
  for |y|.
- **Held-out runs:** `run_holdout` fits on train and predicts test with no X_val; the val partition is the gap
  (train ends 8 months before test for every ticker); 24 g07 records recompute exactly (`t11_holdout.py`).
- **Bookkeeping:** every stored task id re-hashes correctly; the 36 S1 tasks skipped on resume (shared configs) are
  restored by `resolve_by_grid`; all 7 committed `*_tables.md` regenerate byte-identically (`t08_tables.py`) and the
  S1 figure includes the shared points; the emitted g06 configuration (theta key dropped) reproduces the ranked S1
  records bit-exactly (`t12_emit_and_panel.py`); S1's 12 duplicated tasks are identical across 11 worker processes;
  every `.jsonl.gz` decompresses to its recorded pre-gzip sha256.

**Changed by the lane:** only new files in `tmp/validation-laneC/` (`hload.py`, `t01`-`t13*.py`, `t07_out.txt`,
`selection_recomputed.json`), copied here as `validation-laneC/`.
