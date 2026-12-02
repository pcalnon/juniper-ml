# juniper-recurrence: LMU Architecture, Configuration and Metaparameter Study on the Equities Datasets

**Project**: juniper-ml (study of juniper-recurrence through juniper-ml's experiment interface)
**Author**: Paul Calnon
**Created**: 2026-12-01
**Status**: complete; revised 2026-12-02 after two rounds of adversarial validation. Part J records both rounds:
every finding, the verdict on it and what changed. Parts B to I carry the corrections of both; additions made after
round 1 are marked "(Round 1)" where they touch the pre-registration (Part A) or report a post-hoc measurement.
Round 2 added no section; J.2 lists what it changed.
Part A (plan and pre-registration) was written after the first 27 S1 records had printed (RFF ridge 0.01 to 0.3,
all negative) and before any other result was read; nothing in it depends on those 27.
**Evidence**: `reports/2026-12-01_lmu-equities-skill-study/` (its `README.md` is the reproduction recipe)
**Instruments**: `util/ad-hoc/2026-12-01_lmu_equities_harness.py`, `util/ad-hoc/2026-12-01_lmu_equities_analyze.py`,
`util/experiments/suites/lmu-equities/`, the base configs `util/ad-hoc/2026-12-01_lmu_equities_base_{2015-2022,2017-2024,2019-2026}.yaml`;
the round-1 re-derivation `util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py` (output
`validation/corrections_check_round1.txt`)

---

## Part A -- Plan and pre-registration

### A.1 Question

Can the measured out-of-sample skill of juniper-recurrence's LMU regressor on the `equities_seq` datasets be
improved by changing its architecture, its configuration or its metaparameters, and which systematic trends
does its performance follow as those change?

"Skill" here means skill over a constant predictor on the next-day log return (`regression_target: log_return`),
measured out of sample. Every configuration measured before this study scored cross-validated r2 at or below zero
(juniper-harcot's `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_FIRST-PASS-EQUITIES-STUDY-RUNNER-DESIGN-AND-PLAN.md`
section 2.5; the harcot study `first-readout-sweep-20261111T015000Z`: 36 of 36 cells negative, best -0.0070). The
baseline of this study is the harcot `rff-ridge1` row: `readout: rff`, `ridge: 1.0`, `rff_features: 256`,
`rff_gamma: median`, `d: 16`, `theta: null` (cv_r2 -0.1105 on AAPL 2015-2022, look-back 64).

### A.2 What was read in source before planning (2026-12-01)

All paths relative to `/home/pcalnon/Development/python/Juniper/`.

- **The model** (`juniper-recurrence/juniper-recurrence-model/juniper_recurrence_model/model.py`,
  `.../units/lmu_varstep.py`, `.../readouts.py`; juniper-recurrence-model 0.6.0). Each of the F input features drives
  its own order-`d` Legendre memory with the same fixed `A`, `B` and `theta`; the readout sees the memory state at
  the window's last step, `M` of width `F*d`, plus a linear `target_dt` column and a bias. Only the readout is
  trained: `linear` (min-norm at ridge 0, standardised ridge otherwise, or closed-form GCV over
  `logspace(-6, 3, 60)`), `rff` (standardise, random Fourier features, ridge or GCV) or `mlp` (torch).
- **The memory read excludes the window's last observation.** `VariableStepLMUMemory.rollout_batch` integrates
  `u[k-1]` over `(t[k-1], t[k]]`, so the state read at step `L-1` holds `u[0..L-2]`; row `L-1`, the window-end
  day whose close defines the target `log(close[i+1] / close[i])`, never reaches the readout.
- **The inputs are 15 raw levels** (`juniper-data/juniper_data/generators/equities/defaults.py`,
  `EQUITIES_FEATURE_COLUMNS`): open, high, low, close, volume, 52-week high and low, total shares, market cap, cost
  basis, dividend, split ratio and three day counts. No return or ratio is an input.
- **The cross-validation** (`juniper-recurrence/juniper-recurrence/juniper_recurrence/_folds.py`,
  `.../routers/crossval.py`, model-core's `walk_forward_folds`): the pool is train | val; five expanding folds
  over six equal date-ordered blocks; the embargo defaults to one look-back, applied per ticker. Fold 0 of a
  single-ticker look-back-64 pool trains on 189 windows. `cv_r2` is the mean over folds of r2 measured against
  the eval fold's own mean.

### A.3 Instruments

1. **The experiment interface** (`util/experiments/run_suite.py` -> `run_experiment.py` -> a per-cell
   juniper-data + juniper-recurrence stack, `app: recurrence`). Every service measurement of this study goes
   through it. Suites: `util/experiments/suites/lmu-equities/`.
2. **An in-process harness** (`util/ad-hoc/2026-12-01_lmu_equities_harness.py`) for the hundreds of
   configurations a trend needs. It calls the route's own functions (`build_folds`, `build_lmu_regressor`,
   `readout_diagnostics`, `sequence_data_from_arrays`, `validate_npz_contract`) and replays
   `cross_validate`'s loop so it can keep the predictions. It is trusted only as far as two checks show:
   - `parity`: recompute every stored service crossval of harcot study `first-readout-sweep-20261118T010315Z`
     (36 cells) and compare the fold r2 values for exact equality;
   - `fast-check`: its cached-memory fast path against the model's own `fit` / `predict`, exactly
     (predictions, fold r2, train metrics, diagnostics).
   Every configuration the harness marks `proto` is NOT something the service can run; the note says so wherever
   such a number appears.
3. **Extra metrics** (harness only; the service reports the first): `cv_r2`; pooled out-of-sample R2 against
   each fold's train mean (`r2os`, Campbell-Thompson); pooled Pearson and Spearman correlation (`ic`); sign hit
   rate against the train-mean predictor's; a Diebold-Mariano t of the squared-error differential against the
   train mean, summed per date and Newey-West corrected (`dm_t`; positive favours the model).

### A.4 Datasets

- **Development set D (selection happens here)**: the 12 datasets of the stored harcot study -- universes
  `aapl` (AAPL), `megacap5` (AAPL, MSFT, GOOGL, AMZN, NVDA), `sector5` (JPM, XOM, JNJ, PG, CAT) x windows
  2015-2022 and 2017-2024 x look-backs 32 and 64 -- plus the look-back axis 8..256 minted by suite
  `l1-lookback-datasets.yaml`. D is far from 12 independent samples: AAPL is in megacap5 and the windows share
  2017-2021.
- **Confirmation set C (no selection; registered here, before any result)**:
  - C1: KO, HD, UNH, NEE, ORCL, window 2015-2022 (new tickers, same period);
  - C2: WMT, CSCO, MRK, HON, PEP, window 2015-2022 (new tickers, same period);
  - C3: the megacap5 and sector5 universes over 2019-01-01 .. 2026-01-01 (two years past D's last date);
  - C4: the held-out `test` partition of each D dataset, read once, for the selected rows only.
  - Look-backs 32 and 64 throughout. If a symbol is refused by the incomplete-data contract, its pre-registered
    replacement is COST or VZ (C1) and T or INTC (C2), in that order.
- **(Round 1) C is not disjoint from D.** Measured from the NPZs' `(ticker, window-end date)` rows
  (`validation/corrections_check_round1.txt`, K15):
  - C1 and C2 have new tickers but D's period and volatility regime: window ends 2015-02-18 (look-back 32) or
    2015-04-06 (look-back 64) to 2021-12-29, the same as D's 2015-2022 datasets.
  - C3's cross-validation pool (train | val, window ends 2019-02-15 at look-back 32 or 2019-04-03 at look-back 64, to 2025-04-16) shares 67.0% (look-back 64) to
    67.6% (look-back 32) of its rows with the D 2017-2024 pool of the same universe.
  - Every row of the megacap5 and sector5 2017-2024 test partitions (880 rows each, 2023-04-18 to 2023-12-27) lies
    inside C3's pool. Those four C4 partitions were therefore scored, as part of C3, before C4 was "read once".
  - Only C3's rows after 2023-12-27 are new to every D dataset. G.2 and G.4 carry this caveat.

### A.5 Hypotheses (registered before the sweeps)

- **H1 -- variance dominates.** cv_r2 rises with readout regularisation (ridge up, RFF width and bandwidth
  down, `d` down) toward the constant predictor's level and stops there; no amount of shrinkage alone makes
  cv_r2 > 0 on D.
- **H2 -- the dropped last observation matters.** Reading the memory after the last row (`alignment: current`)
  changes pooled IC measurably; the sign is not predicted.
- **H3 -- representation matters.** Scale-free inputs computed per window (`logrel`, `returns`) improve cv_r2
  over the raw levels at the same readout, most on the five-ticker pools, where raw levels differ between
  tickers by orders of magnitude.
- **H4 -- a positive control is detectable.** With the target replaced by the absolute next-day log return
  (a volatility proxy; harness only), the LMU shows skill by the criterion below on D. If it does not, the
  protocol cannot detect skill and every null result of this study is uninformative.

### A.6 Selection and the skill criterion (registered before the sweeps)

- **Selection** (on D only): rank configurations by mean cv_r2 over the D datasets they ran on. Carry to C:
  (a) the best configuration the service can run; (b) the best configuration overall (prototypes included);
  (c) the baseline; (d) `linear` with `ridge: gcv` as a near-null reference.
- **Skill on one dataset**: pooled R2 against the train mean > 0 **and** `dm_t` > 2.0.
- **Consistent skill**: skill on at least two of C1, C2 and C3 at one look-back. Anything less is reported as
  "no evidence of skill", whatever D showed.
- **Multiple testing**: every configuration evaluated on D is counted and the count reported beside the best D
  number; the best of N noisy estimates is biased upward, and only C can correct that.
- **(Round 1) Three points the rule left open**:
  - Row (d) is not near-null: its D mean cv_r2 is -0.2162 (C.1). It stays in the carried set as the service's
    linear default.
  - C3 holds two universes, so "skill on C3" has two readings. The rule never had to choose between them: the
    carried rows show skill on no confirmation dataset, and the positive control on all eight (G.2).
  - `dm_t` uses the harness's Newey-West lag floor(4 (T/100)^(2/9)): 7 for the cross-validation pools (1,265 to
    1,295 dates), 4 for a 176-date held-out partition. The rule did not fix the lag. The positive control's significance depends on it (F.1); the carried rows' `dm_t` does not.

### A.7 Duplication (measured result duplication)

- every number the note headlines is computed twice by independent paths: the service (experiment interface)
  and the harness, or the harness on two independent processes, and compared exactly;
- the look-back 32 and 64 cells of suite L1 repeat stored harcot cells through the service and must reproduce
  their `crossval_response.json` fold values;
- independent adversarial agents re-derive the headline numbers from the stored files and attack the
  conclusions (Part J).

---

## Part B -- The instruments, validated

Every number in Parts C onward comes from the harness. It is trusted only as far as these measurements show.
Evidence files are under `reports/2026-12-01_lmu-equities-skill-study/`.

### B.1 The harness reproduces the service

| Check | What was compared | Result | Evidence |
| --- | --- | --- | --- |
| Parity, 1 BLAS thread | the 36 stored service crossvals of harcot study `first-readout-sweep-20261118T010315Z` (12 datasets x `rff-ridge1`, `linear-gcv`, `rff-gcv`), fold r2 by fold r2 | 36 of 36 within 5.3e-15 (5 bit-exact); readout diagnostics (theta, selected ridge, RFF gamma, GCV edge and null-model flags) equal in 36 of 36 | `parity_blas1.jsonl` |
| Parity, the service's own BLAS threading | 4 of those cells (c003, c004, c009, c010), harness run with the thread environment the service ran with (unset, so native) | 4 of 4 bit-exact | `parity_blas_native.jsonl` |
| (Round 1) The same, all 36 cells | lane D re-ran the native-thread parity over all 36 harcot cells with the harness then committed (`3de20adb`) | 36 of 36 bit-exact; diagnostics equal in 36 of 36 | `validation/validation-laneD/parity_native_all.jsonl` |
| Parity against the look-back suite | the 36 service crossvals of suite L1 (look-backs 8 to 256), harness at the suite's 2 BLAS threads | 36 of 36 bit-exact; diagnostics equal in 36 of 36 | `parity_l1_blas2.jsonl` |
| Held-out path vs the service's train + predict | 4 stored harcot cells (c003, c004, c005, c015; native threads): test predictions, train diagnostics, in-sample metrics | 4 of 4 bit-exact | `holdout_parity_native.jsonl` |
| Fast path vs the model's own fit/predict | 67 records: 41 configurations on 5 datasets (two of them five-ticker pools), covering the service rows, every input transform (`window_z`, `logrel`, `returns`, `returns_min`, `ret_range`, `absret`, `absret_range`), both feature subsets, `current` alignment, several windows, the bandwidth scale, the three guards, the clamp and the absolute-return target; predictions, fold r2, train metrics, diagnostics | 67 of 67 identical; median speed-up 10.7x | `fast_check.jsonl` (grids `g00` to `g00e`) |
| (Round 1) Prototypes at their identity setting, and paths the grids missed | lane C: `gamma_scale` 1.0, `theta_multipliers` [1.0], explicit `previous` / `raw`, `feature_subset` of all 15, each against the service model; 18 further configurations through the fast path, the slow path and the sweep's `_worker`; 6 guard and control configurations on a five-ticker pool | all equal bit for bit (max \|dpred\| = 0) | `validation/validation-laneC/t02_fastpath.py`, `t03_proto_identity.py`, `t13_panel_guards.py` |
| Determinism across processes | 12 sweep tasks that ran twice (11 of them in different worker processes) | 12 of 12 bit-identical | `results/s1_ofat.jsonl.gz` |

Between the harness and the service, a fold r2 differed by at most 5.3e-15 in every comparison but one: a
linear/gcv confirmation cell (C3 `c011`, G.3) differs by 6.9e-13, because the GCV path amplifies the BLAS summation
order. Every difference re-checked vanishes when the harness uses the BLAS thread count the service used (C3's `c001`, 2.2e-16 apart at 1 thread, has no NPZ in its own run dir; round 2 re-read it from the archive's copy of its dataset and found it exact, J.2): 36 of 36 harcot
cells at native threads, 36 of 36 L1 cells and 11 of 11 C3 cells at 2 (`c011` included), and 12 of 12 C1-rerun cells
at native threads (`validation/parity_confirmation_service_threads.jsonl`, J.1). The harness numbers are therefore
the service's numbers for every service-supported configuration. A prototype's number differs from the service's
only by the prototype itself.

### B.2 The service reproduces itself

The 12 look-back 32 and 64 cells of suite L1 (2026-12-02, 2 BLAS threads per cell) repeat the 12 `rff-ridge1`
cells of the stored harcot study (2026-11-18, native threading): the same dataset ids, the same content checksums
(the registry found no differing checksum), the same model. Their fold r2 values agree to within 3.3e-15 in all 12
(`service/l1_service_tables.json`). The datasets are stable: AAPL 2015-2022 at look-back 64 carries checksum
`c02004e1...` in the 2026-11-18 store and in L1 (2026-12-02), the same checksum prefix as the 2026-10-03 Scenario A mint recorded in
`notes/JUNIPER_2026-10-05_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-CONSENSUS-VALIDATION.md` (section 4.1, item 1, which
also records a second, different 2026-10-03 mint under the same id, `037baab7...`).

### B.3 Look-back suite parity

All 36 cells of suite L1 -- six look-backs from 8 to 256, three universes, two windows, the baseline model; the
service ran each with 2 OpenBLAS threads (the suite's per-cell thread budget) -- are reproduced bit-exactly by the
harness at 2 threads, fold r2 and diagnostics alike (`parity_l1_blas2.jsonl`). Look-back 256 cells have 4 folds
(fold 0 has no training window after the 256-window embargo) and are reproduced too.

### B.4 The constant-predictor reference

`cv_r2` scores each fold against the eval fold's own mean, so even the train-mean predictor scores below zero. Its
level is the floor any fully regularised readout converges to (`results/null_reference_dev.json`, harness `null`
subcommand):

| Target                                          | train-mean predictor, mean cv_r2 over the 12 D datasets | zero predictor |
|-------------------------------------------------|---------------------------------------------------------|----------------|
| next-day log return                             | -0.00360                                                | -0.00407       |
| absolute next-day log return (positive control) | -0.07610                                                | -0.95737       |

### B.5 (Round 1) The harness changed during the study, and recomputation shows no drift

Eleven harness versions touched the evidence. Nine wrote the records in the table below
(`validation/corrections_check_round1.txt`, K18). The tenth, `28b8f6a3`, carried round 1's fixes and wrote
`validation/parity_confirmation_service_threads.jsonl`. The eleventh, `3f76d366`, is the committed one: it carries
round 2's fixes and re-ran the checks below. (Lane D's `validation/validation-laneD/parity_native_all.jsonl` carries
`3de20adb`.)

| Evidence                                                                                           | Harness sha256 (prefix)                                                                                                                                |
|----------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| `results/s1_ofat.jsonl.gz`                                                                         | `49845794` (the first 270 records), then `450efe2a` (882). S1 was stopped and resumed under a changed harness (`results/s1_ofat.console.log`, line 22) |
| `results/g02_prototypes.jsonl.gz`, `parity_l1_blas2.jsonl`                                         | `fd87594f`                                                                                                                                             |
| `results/g03_volatility_control_trends.jsonl.gz`                                                   | `27a0cefb`                                                                                                                                             |
| `results/g04_std_guard_abstain.jsonl.gz`                                                           | `2da2cde1`                                                                                                                                             |
| `results/g05_clamp.jsonl.gz`, `g06_confirmation.jsonl.gz`, `g07_holdout_dev.jsonl.gz`              | `3de20adb`                                                                                                                                             |
| `results/g10_posthoc_{dev,confirm}.jsonl.gz`                                                       | `fb82353a`                                                                                                                                             |
| `parity_blas1.jsonl`, `parity_blas_native.jsonl`                                                   | `ba092cdb`, `afca5f1a`                                                                                                                                 |
| `fast_check.jsonl`, `holdout_parity_native.jsonl`, the null references, `validation/dm_lags.jsonl` | none (these records carry no fingerprint)                                                                                                              |

Round 1's fixes (J.1): a sweep refuses to resume into records from another harness version, `registry` pairs metadata
and NPZ by name, `parity` picks a run's own NPZ and fails when it compares nothing, the fingerprint is richer, and
`null` gains `--ticker-mean`. Round 2's (J.2): a sweep also refuses records made from other model sources or at
another BLAS thread count, and checks under `--repeat` too; `parity` takes a run's NPZ from its manifest's dataset
id even when the run dir holds a single NPZ, names a run-root cell by its cell directory, and lists every run it
skips; and the fingerprint's `git status` in other checkouts takes no lock. None of them changes a computation;
recomputation confirms it, and shows that the versions before the fixes agree:

- **141 records** (lane C): a stratified sample, 3 per block from every results file and every version then
  present. Recomputed with `3de20adb`, no fold r2, pooled metric, diagnostic or train metric differs
  (`validation/validation-laneC/t07_out.txt`). Recomputed after the fixes three times, 0 differ each time: right
  after round 1's (the version was not recorded; `validation/recompute_141_after_round1_fixes.txt`), with
  `28b8f6a3` (`validation/recompute_141_harness_28b8f6a3.txt`) and with the committed harness
  (`validation/recompute_141_final_harness.txt`).
- **90 tasks** (lane D): every block of all six sweep versions, re-run from the archived NPZs. Equal except
  wall-clock. This ran with `3de20adb`, before round 1's fixes, so it shows no drift across the six versions but does
  not test the fixes; its outputs stayed in lane D's scratch directory and are not in the evidence.
- **Everything written after that reference**: the 132 g10 tasks (equal task by task), the own-ticker null
  references and `dm_lags.jsonl` (byte-identical), re-run with `28b8f6a3` and again with the committed harness, the
  same both times (`validation/rerun_late_evidence.txt` holds the second; script
  `util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash`).
- **The held-out sweep g07** (48 tasks, written by `3de20adb`), re-run with the committed harness: 48 of 48 equal
  task by task, and the console log's 48 result lines byte-identical.
- **Parity** with the committed harness: C3 `c011` (linear/gcv) at the service's 2 threads, and harcot `c003` and
  `c009` at native threads, bit-exact with equal diagnostics. C3 `c001` is listed as skipped (no NPZ of its own),
  where `28b8f6a3` dropped it silently. From the evidence alone (round 2's lane C rebuilt the suite dirs from the
  archive, J.2), L1 `c000`, `c009` and `c035` and C3 `c001` and `c011` at 2 threads: 5 of 5 bit-exact.
- **Re-made with round 2's scripts**: the three service tables and `l1_service_tables.md`, byte-identical; a re-pack
  of each of the five `cells.tar.gz`, the same members (name, type, size, content, mtime, owner).

The last three: `validation/final_harness_checks.txt` (scripts `util/ad-hoc/2026-12-02_lmu_equities_final_harness_checks.bash`,
`..._regen_service_tables.bash`, `..._repack_check.py`, `..._archive_parity_check.bash`).

### B.6 (Round 1) Environment

From `environment.json`, written by `util/ad-hoc/2026-12-01_lmu_equities_environment.py` at 2026-12-02T02:38Z:

- **Host**: AMD Ryzen 7 2700, 16 logical CPUs, Linux 7.0.0-31.
- **`JuniperCascor1`** (the harness and the recurrence service): Python 3.14.7; numpy 2.5.3 with OpenBLAS 0.3.34
  (pthreads).
  - juniper-recurrence 0.8.1 and juniper-model-core 0.3.2 are installed from wheels.
  - juniper-recurrence-model 0.6.0 is an editable install of juniper-recurrence branch `task/owner-is-the-overtoad`
    at `1342ec72`. Its source equals tag `juniper-recurrence-model-v0.6.0` except one comment line (`data.py` line
    48): 7 of its 8 files are identical by git blob hash, checked in round 2 against the tag's tree on GitHub
    (`validation/model_source_vs_tag_v0_6_0.txt`).
  - juniper-data-client 0.6.0 is an editable install at `861ae435`.
  - The run manifests' "juniper-data 0.14.0" is this environment's editable install, which mints nothing.
- **`JuniperData`** (the data service that minted every dataset): free-threaded Python 3.14.2, juniper-data 0.17.1
  (wheel), numpy 2.4.1 with OpenBLAS 0.3.30, pandas 3.0.3, yfinance 1.4.1.
- **The parity reference**: juniper-harcot branch `task/owner-is-the-overtoad`. Its study directory was last
  committed at `88bb83a6`.
- **juniper-ml** at `8da31214`, the study's base.
- **The service's BLAS threads.** `run_suite` sets `OMP/MKL/OPENBLAS_NUM_THREADS = nproc // (2 x max_parallel)` for
  a parallel suite and leaves them unset (native) for a sequential one:
  - L1, C3 and the first C1 run used 2 threads;
  - C0 used 4;
  - the C1 rerun used native threads.

  A suite re-run sequentially, as the README advises, therefore runs at native threads. The harness reproduces it
  bit-exactly with `--blas-threads native`, not at the 2 threads L1's parity used.

---

## Part C -- S1: the knobs the service exposes, plus the RFF bandwidth multiple (99 grid points, 95 distinct configurations, 81 service-supported, x 12 development datasets)

Grid `grids/g01_ofat_service_knobs.json`; results `results/s1_ofat.jsonl.gz` (1,152 records, 0 errors; 1,140 distinct
tasks, the other 12 ran twice -- B.1); full tables `results/s1_ofat_tables.md`; figures
`figures/s1_rff_knobs.png`, `figures/s1_linear_knobs.png`. Each block varies one knob around the baseline. Four of
the 99 grid points repeat a configuration another block also holds (the baseline three times, RFF ridge 100 and
linear/gcv twice each), so S1 measured 95 configurations in 1,140 distinct cells. Every number below is a mean over
the 12 D datasets unless it says otherwise.

### C.1 Nothing shows skill

**None of the 1,140 distinct (configuration, dataset) cells shows skill by the A.6 criterion; none has cv_r2 > 0 or
`dm_t` > 2.** Eighteen cells have pooled R2 against the train mean > 0, all with `dm_t` > 0, at most +0.0015 and
+1.60 (`validation/corrections_check_round1.txt`, K3). The best rows are the most regularised ones, and they sit at
the constant predictor's level (B.4: -0.00360):

| Row                                         | mean cv_r2                  | pooled R2 vs train mean     | IC               | hit rate (train-mean predictor's) |
|---------------------------------------------|-----------------------------|-----------------------------|------------------|-----------------------------------|
| baseline: rff, ridge 1.0, 256, median, d 16 | -0.0948                     | -0.0733                     | +0.0027          | 0.5014 (0.5261)                   |
| rff, ridge 1e4 / 3e4 / 1e5                  | -0.0037 / -0.0036 / -0.0036 | -0.0001 / -0.0000 / -0.0000 | -0.008 to -0.006 | 0.5261 (0.5261)                   |
| linear, ridge 1e6                           | -0.0037                     | -0.0001                     | -0.0041          | 0.5261 (0.5261)                   |
| rff, ridge gcv (the harcot winner)          | -0.0234                     | -0.0156                     | -0.0053          | 0.5130                            |
| linear, ridge gcv                           | -0.2162                     | -0.1605                     | +0.0135          | 0.4978                            |

The heavily regularised rows are the train-mean predictor, or nearly. At RFF ridge 3e4 and 1e5 the hit rate equals
the train mean's on every dataset, as it does when every prediction has the train mean's sign. At RFF ridge 1e4 it differs on
2 datasets and at linear ridge 1e6 on 5 (K4), so those rows are near the constant predictor, not at it. Improving
cv_r2 from -0.09 to -0.0036 is real and reproducible, and it is entirely the removal of variance. It is not skill.

### C.2 Trends (H1)

- **Ridge (both readouts): monotone in cv_r2.** RFF: -1.65 at 0.01, -0.095 at 1.0, -0.016 at 10, -0.0057 at 100,
  -0.0040 at 1e3, -0.0036 at >=3e4. Linear: -4,912 at 0 (the min-norm solve; the 2026-10-04 blow-up), -65.8 at 1.0,
  -1.43 at 100, -0.128 at 1e3, -0.016 at 1e4, -0.0037 at 1e6.
  - In the 12-dataset means the pooled R2 against the train mean approaches 0 from below and never crosses it.
  - Mean `dm_t` reaches 0 on neither curve. RFF rises from -9.8 (ridge 0.01; -9.84 at 0.1) to -0.59 (1e5). The linear curve starts
    at -4.51 (ridge 0), dips to -5.55 at ridge 100 and rises to -0.45 at 1e6 (K5).
  - Per dataset, 18 cells have R2 > 0 (C.1), with `dm_t` up to +1.60.
- **RFF width at ridge 1.0: a bump.** -0.033 at 16 features, -0.058 at 32, -0.074 at 64, -0.088 at 128, -0.095 at
  256, -0.088 at 512, -0.074 at 1,024, -0.068 at 2,048.
  - Per universe the AAPL bump peaks at 128 and the five-ticker bumps at 256 to 512 (`figures/s1_rff_knobs.png`).
  - The training folds hold 189 to 1,263 windows single-ticker and 945 to 6,315 five-ticker (K6). Each peak lies
    below its universe's smallest fold (189; 945), so it is not at the p = n interpolation threshold a
    double-descent reading would put it at; the mechanism was not measured.
  - At ridge 100 the curve is flat (-0.0052 to -0.0058).
- **RFF bandwidth (a multiple of the median heuristic; the harness prototype `gamma_scale`, which the service cannot
  run) at ridge 1.0: smoother is better, up to a point.** -0.0064 at
  1/16, -0.010 at 1/8, -0.022 at 1/4, -0.051 at 1/2, -0.095 at 1 (the service's median), -0.114 at 2, -0.110 at 4:
  monotone up to 2, then flat. A smoother kernel is closer to a linear map and has less variance. At ridge 100 it no
  longer matters (-0.0045 to -0.0057).
- **Memory order `d` and window `theta` at the RFF baseline: no trend.** d 1 to 32: -0.070 to -0.101, d 1 best, no
  monotone pattern; theta 5 to 365 days: -0.088 to -0.109. These were measured only at ridge 1.0, where the
  readout's variance swamps any effect of the memory. Whether d or theta matter for returns at a sane ridge was
  not measured.
- **Look-back through the service (suite L1, baseline model at ridge 1.0): no trend.** -0.035 to -0.260 over
  look-backs 8 to 256 and the six universe-windows, no consistent direction (`service/l1_service_tables.md`).
- **IC never leaves noise.** Every row's mean pooled IC is within +-0.03. The single-ticker standard error of one IC
  is about 0.028 at 1,265 rows; five-ticker about 0.013 if tickers were independent, which they are not. For a
  near-constant row the pooled IC is mostly a between-fold artefact: the train-mean predictor itself scores pooled
  IC -0.021 to +0.017 on the return target on D (-0.028 to +0.019 with the confirmation sets; K12).

### C.3 A defect: the linear readout's GCV path can blow up by 13 orders of magnitude

`readout: linear, ridge: gcv` -- the service's linear default when `default_ridge` is `gcv`, as in
`juniper-harcot/conf/base/recurrence-equities.yaml` (line 35) -- scored mean cv_r2 -83 at d 1, -248 at d 2, -434 at
d 3, -348 at d 6, and down to -6.5e11 at theta 21. The probe
`util/ad-hoc/2026-12-01_lmu_equities_gcv_abstention_probe.py` (`probes/gcv_abstention_*.json`) ran on one dataset,
AAPL 2017-2024 at look-back 64. It shows two mechanisms there, and a third that round 1 found in the same files
(`validation/corrections_check_round1.txt`, K22):

1. **Rounding-noise standardisation.** Fold 0 trains on 189 windows from early 2017, when AAPL set no new 52-week
   low. `week52_low` is constant at 28.69 over that fold, so its memory columns vary only by rounding: train std
   6.4e-12 (theta 5), 1.9e-11 (theta 10), 2.1e-9 (theta 21). `_standardize_fit` replaces a std only when it is
   exactly 0, so eval rows where the feature moves land 4e9 to 2e10 sigma out of support. Even at the GCV grid's
   ceiling (lambda 1,000) the fold's r2 is -2.0e13 to -3.9e13; the intercept-only model scores -0.00017 on the same
   fold.
2. **GCV under covariate shift.** With d 2 no column is constant, but eval rows still reach |z| 5 to 86 (and 86 sigma
   is far out of support). GCV, an in-sample criterion, picks lambda 5e-5 to 0.1 in folds 1 to 4 and scores -11 to
   -10,100 there.
3. **(Round 1) A large column out of support at the ceiling.** In fold 2 at theta 21, GCV selects the null model at
   the ceiling (lambda 1,000), and the returned fit still scores -10.8 against the intercept-only model's -0.0057.
   The culprit is not a rounding-noise column: a `total_shares` memory column (train std 1.7e6) reaches |z| 823 in
   eval.

And **"null_model" does not abstain.** In fold 0 at theta 21, GCV reports `null_model: true` -- the intercept-only
fit beats every grid point -- and the service still returns the lambda = 1,000 fit, scoring -3.9e13. The model's
docstring says the fit "abstains at the ceiling"; that holds only while the standardised features stay bounded,
which mechanisms 1 and 3 break. RFF never blows up this way because `cos` bounds its features: the same
out-of-support rows become noise instead of a 1e13 extrapolation. Part E measures four prototype fixes. How
general the three mechanisms are beyond this one dataset was not measured.

---

## Part D -- S2: architecture prototypes on the return target (harness only)

Grid `grids/g02_prototypes.json`; results `results/g02_prototypes.jsonl.gz` (1,104 records, 0 errors); tables
`results/s2_prototypes_tables.md`; figure `figures/s2_return_prototypes.png`. None of these rows can be run by the
service today. Four readouts span S1's regularisation range: linear/gcv, linear/1000, rff/1.0, rff/1000.

**None of the 912 return-target records (792 distinct cells) has cv_r2 > 0 or `dm_t` > 2** (the other 192 of the 1,104
are the positive control: Part F). Twelve cells have R2 against the train mean > 0, at most +0.00075 with `dm_t` at
most +0.28 (K3).

| Prototype (H) | Effect on the return target | Representative rows (mean cv_r2; pooled IC) |
| --- | --- | --- |
| Read the memory after the last row, `alignment: current` (H2) | none that helps; IC moves within noise | rff/1.0: -0.0948 -> -0.1033 (IC +0.003 -> -0.012); linear/1000: -0.1283 -> -0.1332; rff/1000: -0.0040 -> -0.0040 |
| Per-window scale-free inputs (H3) | large variance reduction at a fixed readout, never skill; `logrel` is the exception, worse than raw at linear/1000 | linear/1000: raw -0.1283, `window_z` -0.0504, `returns` -0.0634, `ret_range` -0.0212, `returns_min` (log returns alone) -0.0141, `logrel` -0.3717; rff/1.0: raw -0.0948, `returns_min` -0.0556 |
| Fewer raw inputs (`feature_subset`) | the fewer the better under linear/gcv; flat at rff/1000 (-0.0041 to -0.0040) | linear/gcv: close only -0.0274, OHLC -0.0648, OHLCV -0.0743, 9 columns (OHLC, volume, the 52-week high and low, and the days since each) -0.1507, all 15 -0.2162 |
| Several memory windows (`theta_multipliers`) | none at a sane readout; catastrophic under linear/gcv | rff/1000: -0.0039 to -0.0040 for every set; linear/gcv: -1.03e12 to -6.07e12 for every set of two or more windows, the worst numbers of S2 |
| `logrel` (prices relative to the last close) | catastrophic under linear/gcv (-31,642 previous, -113,106 current) | not the C.3 constant-column mechanism: `const_guard` + `null_abstain` leave the previous-alignment row at -31,642.1 and the clamp too at -17,919 (Part E grids); the mechanism was not measured |

What these rows say: the readout has no return signal to find, so every change that reduces the number of free
directions (fewer, scale-free, lower-variance inputs) moves cv_r2 toward the constant predictor, and no change
carries it past. The best non-shrunk return rows (`returns_min` under linear/1000, -0.0141; mean IC -0.025) are
still worse than the train mean (-0.0036). Contrary to H3, the scale-free inputs help the single ticker most, not
the pools: at linear/1000, `returns_min` lifts AAPL from -0.2457 to -0.0117, megacap5 from -0.0850 to -0.0137 and
sector5 from -0.0544 to -0.0170 (K25).

**A weak reversal sign, real but useless.** Under the two linear readouts the mean IC of every `returns_min` and
`ret_range` row is negative (-0.016 to -0.026). Under rff/1000 it is -0.011 in all four, and under rff/1.0 it is
+0.005 to +0.006 in three rows and -0.004 in one. Within folds the IC of `returns_min` at linear/1000 averages -0.023
and is negative in 45 of 60 folds (10 of 12 datasets negative pooled; K10). A post-hoc check -- grid
`grids/g10_posthoc.json`, run after round 1 and not pre-registered -- carried both rows at linear/1000 to the 8
confirmation datasets (`results/g10_posthoc_confirm.jsonl.gz`; K11):

- the pooled IC is negative on all 8 for both rows (-0.0009 to -0.0861 for `returns_min`, -0.0002 to -0.0786 for
  `ret_range`);
- the R2 against the train mean is positive on none of the 8 (on D: 1 of 12 and 0 of 12), and neither row shows
  skill on any dataset.

By pooled IC the sign holds out of sample. Within folds, the test used on D above, it is weaker there: negative in
28 of 40 confirmation folds for `ret_range` (mean -0.026) and in only 19 of 40 for `returns_min` (mean -0.018). Either
way the effect is too weak to beat the train mean.

**The worst numbers of S2** are the several-window rows under linear/gcv (above), then the `current` alignment under
linear/gcv: -295,856 raw, -208,059 `returns`, -113,106 `logrel`, -1,792 `window_z`; `logrel` with `previous`
(-31,642) ranks between the last two. The guards do act on the several-window rows: on the one set run with them
([0.1, 0.33, 1.0]) `const_guard` + `null_abstain` take -6.07e12 to -3,930, and the clamp too to -63.5. The `current`
rows are not the C.3 constant-column failures, as the first version of this note claimed (K9):

- `const_guard` + `null_abstain` leave raw/current at -295,856 and `returns`/current at -208,059, and move none
  of the four AAPL datasets' values by more than 2e-4 of itself;
- adding the clamp still leaves -58,719 and -49,737.

What makes the linear/gcv readout blow up under `current` was not measured.

---

## Part E -- S4 / S4b: can the readout be made safe? (prototypes for C.3)

Grids `grids/g04_std_guard_abstain.json`, `grids/g05_clamp.json`; results `results/g04_std_guard_abstain.jsonl.gz`,
`results/g05_clamp.jsonl.gz` (0 errors); tables `results/s4_guard_tables.md`, `results/s4b_clamp_tables.md`. Four
harness-only prototypes, each proven identical between the harness's fast and slow paths (`fast_check.jsonl`: 23
guard or clamp records on three datasets, one of them a five-ticker pool; lane C added the guard combinations on
megacap5, B.1):

- `std_guard`: a column is constant when its train std is at most 1e-8 of its own largest magnitude;
- `const_guard`: a memory column is constant when its train std is at most 1e-8 of its FEATURE's largest input
  magnitude; such columns are held at their train mean in fit and predict;
- `null_abstain`: when GCV selects the null model, return the intercept-only fit (what the docstring promises);
- `clamp`: every standardised input column is held to its training-fold range at predict time.

### E.1 What each one does (mean cv_r2 over the 12 D datasets; the service's value from S1 first)

| Row (linear, ridge gcv) | service  | std_guard | const_guard | null_abstain | const_guard + null_abstain | clamp      | clamp + const_guard + null_abstain |
|-------------------------|----------|-----------|-------------|--------------|----------------------------|------------|------------------------------------|
| d 16, theta 5           | -3.3e11  | -1.2e11   | **-1.09**   | -3.3e11      | **-0.43**                  | -168.5     | -164.0                             |
| d 16, theta 10          | -4.2e11  | -4.4e11   | -18.5       | -4.2e11      | -18.0                      | -83.0      | -100.9                             |
| d 16, theta 21          | -6.5e11  | -1.7e11   | -32,761     | **-0.35**    | **-0.53**                  | **-0.082** | **-0.059**                         |
| d 16, theta 42          | -106,776 | -106,776  | -106,776    | -104,276     | -104,276                   | -18,290    | -18,289                            |
| d 16, theta 182         | -0.767   | -0.767    | -0.767      | -0.467       | -0.467                     | -3,452     | -3,452                             |
| d 16, theta 365         | -1.213   | -1.213    | -1.213      | -0.703       | -0.703                     | -17,364    | -17,311                            |
| d 2, theta auto         | -247.6   | -247.6    | -247.6      | -234.9       | -234.9                     | **-3.80**  | **-3.79**                          |
| d 3, theta auto         | -433.9   | -433.9    | -433.9      | **-3.48**    | **-3.48**                  | **-2.69**  | **-1.76**                          |
| d 6, theta auto         | -347.9   | -347.9    | -347.9      | **-1.71**    | **-1.71**                  | **-1.39**  | **-0.90**                          |
| d 16, theta auto        | -0.216   | -0.216    | -0.216      | -0.124       | -0.124                     | -0.093     | -0.065                             |

- **`const_guard` fixes mechanism 1 and only it.** It removes the rounding-noise columns of C.3, which is what
  carried theta 5 and 10 to -1e11 (now -1.09 and -18.5), and changes nothing on the d axis, where no column is
  constant.
  - It does not rescue every fold: at theta 21 it leaves fold 0 of megacap5 2017-2024 look-back 64 at -2.0e6. That
    one fold accounts for the row's -32,761 (K22).
  - **`std_guard` does not fix it**, because the noise columns do not look small against their own magnitude. The
    probe's `feature_ratios` (round 1 archived them; the first version of this note quoted a printout that was
    never stored) give, for `week52_low` on fold 0:
    - memory orders 1 to 15: train std / own maximum 1.05e-3 to 0.45, far above `std_guard`'s 1e-8;
    - every order's train std / the input's scale: 2.2e-13 to 4.2e-10, below `const_guard`'s 1e-8;
    - order 0: std / own maximum 6e-11 to 7e-11, the one column `std_guard` could catch (K22).
- **`null_abstain` helps wherever GCV knew it had nothing**: theta 21 (-6.5e11 -> -0.35), d 3 (-434 -> -3.5), d 6
  (-348 -> -1.7), and every theta >= 63 (theta 63: -1.39 -> -0.079; theta 365: -1.21 -> -0.70). It cannot help a
  fold where GCV selected a small lambda, which is mechanism 2 (d 1 and 2, theta 42).
- **`clamp` alone is not a fix.** Against the service it improves every d row and theta 5 to 91, but it makes theta
  126 to 365 far worse (K7).
  - It improves: theta 21 to -0.082, d 2 to -3.80, d 3 to -2.69, and theta 42 from -106,776 to -18,290, which is
    still catastrophic.
  - It worsens: theta 126, 182, 273 and 365 go from -0.37, -0.77, -0.89 and -1.21 to -15.4, -3,452, -8,510 and
    -17,364.
  - Why was not measured. A plausible mechanism, not verified: on collinear columns GCV can fit large coefficients
    of opposite sign that cancel while the columns move together, and clamping each column to its own range
    separately breaks that joint movement.

### E.2 What this means

No readout-level guard makes the linear readout with GCV safe on the raw inputs:

- the guard pair (`const_guard` + `null_abstain`) still ranges from -0.079 (theta 63) to -104,276 (theta 42) across
  the theta axis, and from -0.058 (d 24) to -234.9 (d 2) across the d axis;
- all three together (clamp + `const_guard` + `null_abstain`) beat the pair on 14 of the 20 rows (theta 21 to 91 and
  every d), and range from -0.054 (theta 63) to -18,289 (theta 42) and from -0.036 (d 24) to -40.65 (d 1); they are
  worse than the pair at theta 5, 10 and 126 to 365 (K7).

The safe service configurations are the ones S1 found sane
everywhere -- RFF at ridge >= 30, or linear at ridge >= 1e4 -- and the input fix of Parts D and F: on `absret_range`
inputs with `current` alignment the linear readout is sane even at ridge 0 (Part F: +0.0555 on the volatility target),
though scale-free inputs do not make linear/gcv safe in general (`logrel` -31,642; `returns` with `current` -208,059; D). Two of the guards are
nevertheless correct changes to the model, and Part H lists them: `const_guard` (the exact-zero guard misses
rounding-noise columns) and `null_abstain` (the code promises an abstention it does not deliver).

---

## Part F -- The positive control (H4) and the LMU's trends where signal exists

Target: the absolute next-day log return `|y|` (a volatility proxy), built in the harness from the same `y_reg`
arrays; the service cannot be asked for it. Grids `g02_prototypes.json` (blocks `posctl-*`) and
`grids/g03_volatility_control_trends.json`; results `results/g03_volatility_control_trends.jsonl.gz` (696 records, 0
errors); tables `results/s3_volatility_tables.md`; figure `figures/s3_volatility_trends.png`. The constant
predictor scores -0.0761 here (B.4): volatility moves between folds, so the eval fold's mean is a strong oracle and
`cv_r2` is harder to make positive than the pooled R2 against the train mean.

### F.1 H4 holds at the harness's Newey-West lag: the protocol detects a large effect

With log returns and log high/low range as inputs (`ret_range`), linear/gcv, the LMU scores, on all 12 development
datasets, cv_r2 > 0, pooled R2 against the train mean > 0 and `dm_t` > 2 -- the pre-registered skill criterion,
12 of 12:

| Inputs (linear/gcv, d 16, theta auto) | alignment | mean cv_r2 (datasets > 0) | pooled R2 vs train mean | IC | mean dm_t (datasets > 2) |
| --- | --- | --- | --- | --- | --- |
| `ret_range` | previous | +0.0772 (12) | +0.1740 | +0.379 | +3.19 (12) |
| `ret_range` | current | +0.0871 (12) | +0.1908 | +0.403 | +2.97 (12) |
| `absret_range` | current | +0.0886 (11) | +0.1892 | +0.398 | +3.00 (11) |
| raw (the service's inputs) | previous | -0.9341 (1) | -0.5708 | +0.180 | -0.93 (1) |

So the same folds, metrics and test detect a forecastable target. Round 1 qualified this in three ways.

**The significance depends on the Newey-West lag.** `dm_t` uses lag 7 here (A.6). The control's per-date loss
differential is autocorrelated (ACF(1) up to 0.68, ACF(20) 0.06 to 0.13). Its `dm_t` therefore falls as the lag
grows (`validation/dm_lags.jsonl`, grids `g09_dm_lags_{dev,confirm}.json`; K13):

- at lag 7, `dm_t` > 2 on 20 of the 20 development and confirmation datasets;
- at lag 15, on 13 of 20: 9 of 12 on D and, among C, only the four C3 datasets (C1 and C2 fall to 1.65 to 1.72);
- at lag 30, on 7 of 20.

Its R2 against the train mean (+0.115 to +0.264 on all 20) does not depend on the lag. The selected return row's
`dm_t` hardly moves with the lag and stays near zero or below it.

**The null is informative only about effects of this size, not small ones.** Lane B injected a known signal into the
real returns and scored an oracle predictor that knows it (200 repetitions per size; script
`validation/validation-laneB/s04_capacity_and_power.py`, output `s04_power.out`; shrunk oracle `s06_power_shrunk.py`,
output `s06_power_shrunk.out`; both seeded, and both re-run during round 1's corrections with byte-identical output).
For 80% detection by A.6, the oracle needs an injected R2 of:

- about 0.006 (shrunk) to 0.025 (full scale) on one ticker;
- about 0.0013 to 0.006 on a five-ticker pool.

These are upper bounds on any fitted model's power. The control's R2 (+0.115 to +0.264) is far above both.

**The raw inputs can carry volatility skill; it is the C.3 readout that cannot use them.** The raw-input row above
(linear/gcv) has IC +0.18 but a negative R2 on all eight AAPL and megacap5 datasets (R2 against the train mean -0.13
to -2.56, the worst -2.20 and -2.56 on megacap5; sector5 +0.05 to +0.18; K26); without megacap5's two worst the mean
is still -0.21, and what drives these failures was not measured. The first version of this note said "the readout cannot scale raw price
levels into it". Round 1 refuted that with a post-hoc row (`rawvol-rff-1000` in `grids/g10_posthoc.json`; K11):
RFF at ridge 1,000 on the raw inputs.

- On D it has R2 against the train mean > 0 on 12 of 12 datasets and skill on 10 of 12.
- On the confirmation sets it has R2 > 0 on 8 of 8 and skill on 5 of 8. Its pooled IC there is negative on all 8
  (-0.209 to -0.003), but that is the between-fold artefact of C.2: the train-mean predictor's own pooled IC on the
  same datasets is lower still (-0.220 to -0.056). Within folds the row ranks days the right way: its IC is positive
  in 36 of 40 confirmation folds (dataset means +0.041 to +0.134; on D, 52 of 60 folds). Its mean cv_r2 (-0.071) is
  above the train-mean predictor's (-0.075). Its R2 is small (+0.0003 to +0.0101), below a memoryless own-ticker
  mean's on the C3 pools (+0.028 to +0.063).
- The carried rows (c) and (d) on raw inputs show skill on 0 and 1 of the 12 D datasets. Row (a) passes on 9 of 12
  at R2 +0.0001: for a near-constant predictor `dm_t` tests the direction of the deviation, not the size of R2
  (`validation/validation-laneB/s04_capacity.out`, re-run identically).

### F.2 Trends (absret_range inputs, current alignment, linear readout; means over the 12 datasets)

The alignment comparison comes from the input grid (vol-features) at d 16, the `d` sweep at theta auto, the
other LMU sweeps below (theta, several windows, ridge, RFF) at d 8, and the benchmark at d 1. Round 1 found several of these trends
to be noise or metric-dependent; the wording below is the corrected one (K8, K14).

- **Reading the last observation raises cv_r2 on volatility, but not every metric.** On the alignment grid
  (vol-features, d 16):
  - `current` raises cv_r2 for `ret_range` (+0.0772 -> +0.0871), `absret` (+0.0535 -> +0.0789), `absret_range`
    (+0.0718 -> +0.0886) and `window_z` (-0.1177 -> -0.0878): +0.010 to +0.030. R2 against the train mean rises
    with it (on 11 or 12 of 12 datasets for the first three, 8 of 12 for `window_z`, whose cv_r2 rises on only 7).
  - It lowers `dm_t` on 12 of 12 datasets for `ret_range` (+3.19 -> +2.97) and `absret` (+2.89 -> +2.62), and on 9
    of 12 for `absret_range`, which then misses `dm_t` > 2 on one dataset; for `window_z` it raises `dm_t` (+0.05 ->
    +0.67, lower on 4 of 12).
  - Under linear/gcv it blows up `returns` (-0.083 -> -181,659) and `logrel` (-1.51 -> -1,002), and sinks the raw
    inputs (-0.934 -> -11.70), the same failure as on the return target (Part D).

  The last bar's range and return are fresh volatility information that the service's zero-order hold never shows
  the readout (A.2), but the gain is in the level more than in the day-to-day loss differential. On returns (Part
  D) the same change does nothing that helps.
- **Memory order `d`: an optimum somewhere in d 2 to 8; the default 16 is past it.** +0.0711 (d 1), +0.1003 (2),
  +0.1057 (3), +0.1000 (4), +0.0944 (8), +0.0886 (16), +0.0690 (32). d 16 scores below the best of d 2 to 8 on 12 of
  12 datasets. Where the optimum lies inside 2 to 8 is not resolved:
  - d 3 beats d 4 on only 6 of 12 (mean +0.0057);
  - megacap5 peaks at d 8;
  - by `dm_t` d 1 is best, and `dm_t` falls from +3.86 at d 1 to +2.67 at d 32, with one uptick (d 8 +3.06, d 12 +3.09).
- **Memory window `theta`: a plateau from about 10 to 63 calendar days.** +0.0861 (3), +0.0897 (5), +0.1002 (10),
  +0.1065 (21), +0.1059 (42), +0.1017 (63), +0.0930 (91), +0.0943 (126), +0.0899 (182).
  - theta 21 beats 42 on only 7 of 12 (mean +0.0006), and by `dm_t` 42 and 63 are best (+3.17).
  - The data-driven default is 44 at look-back 32 (inside the plateau) and 91 at look-back 64 (past it; K24).
- **Several windows add nothing**: +0.0890 to +0.0978 against +0.0944 for the single window.
- **Ridge (linear)**: +0.0555 at 0 (no blow-up on these inputs: min-norm is safe when the inputs are scale-free),
  peak +0.1052 at 100, +0.0936 at 1,000, +0.0152 at 10,000; GCV +0.0944.
- **RFF is worse than linear here**, best +0.0443 at ridge 10, and RFF/gcv collapses to -1.606 (3 datasets > 0).
- **The naive benchmark is indistinguishable from the LMU.** The d = 1 memory of `|return|` alone -- a rolling mean of
  absolute returns over theta -- scores cv_r2 +0.0994 at theta 10 against the best LMU row's +0.1065 (d 8, theta
  21). On the pooled metrics it is level or ahead: R2 vs train mean +0.2094 vs +0.2064, IC +0.4246 vs +0.4249.
  Paired per dataset, the LMU's lead is +0.0071 cv_r2 (positive on 7 of 12, all four megacap5 datasets among them)
  and -0.0029 R2 (positive on 4 of 12; K14). The LMU's richer memory (higher orders, the range channel) buys nothing
  that this study can tell from noise.
- **The pools' larger cv_r2 is mostly not memory.** Per universe at theta 21 and d 8
  (`results/s3_volatility_tables_by_universe.md`, analysis `--by universe`; `figures/s3_volatility_trends.png`):
  megacap5 +0.1421 (4 of 4 datasets > 0, `dm_t` 3.54 to 4.34), sector5 +0.1363 (4 of 4, 2.73 to 3.04), AAPL alone
  +0.0410 (4 of 4, 2.19 to 2.73).
  - By R2 against the train mean the gap is much smaller: AAPL +0.161, megacap5 +0.203, sector5 +0.255. cv_r2 scores
    each fold against its own eval mean, and in a pool that reference ignores the tickers' different volatility
    levels.
  - (Round 1) A memoryless predictor that knows only the ticker -- each row's own-ticker train-fold mean of `|y|`
    (`results/null_reference_ticker_{dev,confirm}.json`, harness `null --ticker-mean`; K12) -- already scores R2
    against the train mean +0.0361 to +0.0457 (`dm_t` 8.1 to 8.3) on megacap5 and +0.0239 to +0.0296 (7.0 to 9.6)
    on sector5. It passes A.6 on all 8 five-ticker D datasets, and on all 4 C3 datasets and one C2 dataset. On AAPL
    it is the train mean (R2 0). On the return target it never passes (R2 -0.0018 to +0.0003).
  - So part of what the pools gain is a cross-sectional level effect that any per-ticker intercept captures. The
    positive control's R2 (+0.115 to +0.264, AAPL's included) is far above that effect, so its skill is not the
    level effect alone.
  - At d 3 (theta auto): megacap5 +0.1316, sector5 +0.1354, AAPL +0.0499. At d 32 AAPL drops to -0.0108 (2 of 4
    datasets > 0) while the pools hold +0.105 and +0.113.

---

## Part G -- Selection and confirmation

### G.1 The selection (A.6), frozen before any confirmation number existed

Frozen at 2026-12-02T01:34Z: `results/selection.json` (sha256 `fb8ae144...d3cf31`) and the confirmation grid it
emitted, `grids/g06_confirmation.json` (sha256 `eed0c0a0...91db1c`), both by
`util/ad-hoc/2026-12-01_lmu_equities_select.py` over S1, S2, S4 and S4b. No out-of-sample number on a confirmation
dataset existed before that time: suite C0 minted them with crossval and predict off (it did run `/v1/train`, an
in-sample fit; its one cross-validated cell, `c000`, re-measured the development dataset AAPL 2015-2022 at look-back 64). **302 return-target configurations** ran on all 12 development datasets (81 of them
service-supported); 0 duplicate conflicts (no configuration measured twice gave two answers).

(Round 1) The 302 are fewer independent tries than they look: they hold 241 distinct result vectors (K2, K27).
The other 61 reproduce another configuration bit for bit:

- 4 are the service model at a prototype's identity setting (`gamma_scale` 1.0 twice, `theta_multipliers` [1.0]
  twice), so 85 rows, not 81, are the service model;
- 57 add a guard that never triggered on these data (`const_guard` 39, `std_guard` 17, `null_abstain` 1).

The multiple-testing count therefore overstates the distinct models, which errs on the conservative side.

| Carried                    | Configuration                                                                                                                                                 | mean cv_r2 on D | datasets > 0 | pooled R2 vs train mean | IC      |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------|--------------|-------------------------|---------|
| (a) best service-supported | rff, ridge 1e5, 256 features, median gamma, d 16, theta auto                                                                                                  | -0.00361        | 0 of 12      | -0.00001                | -0.0062 |
| (b) best overall           | the same configuration: no prototype ranks above it, though no prototype ran at RFF ridge above 1,000 or linear ridge above 1e4, the shrinkage that wins here | -0.00361        | 0 of 12      | -0.00001                | -0.0062 |
| (c) baseline               | rff, ridge 1.0, 256, median, d 16, theta auto                                                                                                                 | -0.0948         | 0 of 12      | -0.0733                 | +0.0027 |
| (d) near-null reference    | linear, ridge gcv, d 16, theta auto                                                                                                                           | -0.2162         | 0 of 12      | -0.1605                 | +0.0135 |

The winner is the constant predictor in all but name: its mean cv_r2 (-0.0036068) differs from the train-mean
predictor's (-0.0036011, B.4) in the sixth decimal. A best-of-302 that only ties the constant predictor is what no
signal looks like. The confirmation grid also carries the positive control (`ret_range`, current alignment,
linear/gcv, target |y|). It was added after Part A, and its variant was chosen on D, so on C it confirms a choice
made on D rather than an independent one.

### G.2 Confirmation sets C1 to C3 (harness)

`results/g06_confirmation.jsonl.gz` (40 records, 0 errors); tables `results/g06_confirmation_tables.md`. Eight
datasets: C1 and C2 at look-backs 32 and 64 (new tickers, 2015-2022), C3 = megacap5 and sector5 over 2019-2026
(two years past D). Means over the 8, with the per-dataset range:

| Row                                                  | mean cv_r2 | pooled R2 vs train mean            | IC      | dm_t (range)           | datasets with skill (R2 vs train mean > 0 and dm_t > 2) |
|------------------------------------------------------|------------|------------------------------------|---------|------------------------|---------------------------------------------------------|
| (a) = (b) rff, ridge 1e5                             | -0.0020    | -0.0000 (range -0.0000 to +0.0000) | +0.0001 | -0.87 (-1.42 to +0.10) | 0 of 8                                                  |
| (c) baseline rff, ridge 1.0                          | -0.0727    | -0.0551                            | -0.0066 | -7.88 (-9.06 to -5.73) | 0 of 8                                                  |
| (d) linear, gcv                                      | -0.1296    | -0.0924                            | +0.0143 | -5.42 (-8.10 to -2.66) | 0 of 8                                                  |
| positive control (absolute return, `ret_range`, current) | +0.0843    | +0.2040                            | +0.4270 | +3.32 (+2.12 to +5.77) | **8 of 8**                                              |

**By the pre-registered criterion (A.6) there is no evidence of skill on the return target**: no carried row shows
skill on any confirmation dataset, let alone on two of C1 to C3. The positive control replicates on all 8 at the
harness's lag 7, so the confirmation data could have shown skill of that size had there been any. Round 1 adds two
caveats:

- at Newey-West lag 15 the control passes only on the four C3 datasets (C1 and C2: `dm_t` 1.65 to 1.72), so by
  that lag it fails A.6's two-of-C1-to-C3 rule (F.1);
- C is not disjoint from D (A.4). C3 shares 67% to 68% of its rows with D's 2017-2024 pools, and C1 and C2 share
  D's period. C confirms across tickers (C1, C2) and, for C3's rows after 2023, across time; it is not a fresh
  period for C1 and C2.

For a near-constant row such as (a), the pooled IC column is mostly a between-fold artefact (C.2).

### G.3 The same cells through the service, and a defect in the experiment interface

Suites `util/experiments/suites/lmu-equities/c1-confirmation-2015-2022.yaml` (C1, C2) and
`.../c3-confirmation-2019-2026.yaml` (C3) run the three service-supported rows through the experiment interface,
12 cells each.

- **C3**: 12 of 12 succeeded; every fold r2 equals the harness's to within 6.9e-13 (3 bit-exact; the largest
  difference is cell `c011`, a linear/gcv cell, where the GCV path amplifies BLAS ordering; the service ran at 2
  BLAS threads, the harness at 1) (`service/c3_confirmation_service_tables.json`). Re-run at the service's 2
  threads, the harness reproduces 11 of 11 re-readable C3 cells bit-exactly, `c011` included (B.1, J.1).
- **C1 / C2, first run (parallel x4): 10 of 12 cells failed** -- `degraded`, `failed` or `torn_down_early`, the
  recurrence service refusing connections mid-run. Cause, read from each run's `ports.json` and `teardown.json` in
  `service/suites/<suite>/cells.tar.gz` (K16):
  - all 12 cells of the run were given data port 8110;
  - pairs shared recurrence port 8260 or 8261, including cells launched a second apart (`c010` / `c011` on
    8260);
  - the first cell of each group to finish tore down the shared services under its neighbours. Teardowns came at
    01:36:08-09Z, 01:36:27Z, 01:36:44-45Z and 01:37:03-04Z, 17 to 19 s after launch;
  - only `c006` and `c007` (launched at 01:36:09Z on recurrence ports 8261 and 8262) completed.

  **`util/experiment_stack.bash --up` allocates ports with a race under concurrent launches.** In C3 one
  same-second group also shared data port 8110 (cells `c001`, `c002`) and survived. Their fold r2 equal the
  harness's on the registered NPZs to 2.2e-16, so the shared data service served the same content. Suite L1
  (36 launches over 33 seconds, one second holding four) shared no port between runs alive at the same time; nor did
  C0 (9 launches over 8 seconds) or the sequential C1 rerun. In each, a port is reused only in the very second its
  previous holder was torn down, which second-resolution timestamps cannot order.
- **C1 / C2, rerun sequentially**: see G.3a (the suite now says `mode: sequential`, with the reason).

#### G.3a C1 / C2 rerun, sequential

Suite `lmu-equities-c1-confirmation-2015-2022-20261202T014235Z`: 12 of 12 succeeded; every fold r2 equals the
harness's to within 1.3e-15 (4 bit-exact) (`service/c1_confirmation_service_tables.json`). With C3, all 24
service-supported confirmation cells were measured twice, by the service and by the harness, and agree.

### G.4 The held-out test partitions (C4), read once

`results/g07_holdout_dev.jsonl.gz` (`grids/g07_holdout_dev.json`): each carried row fitted on the `train` partition of
each D dataset and scored on its `test` partition, the pairing the service's `/v1/train` + `/v1/predict` use (the
harness path reproduces a stored service prediction bit-exactly: `holdout_parity_native.jsonl`, 4 of 4 cells).

| Row                | test r2 (service metric) range | R2 vs train mean range | dm_t range     | datasets with skill |
|--------------------|--------------------------------|------------------------|----------------|---------------------|
| (a) rff, ridge 1e5 | -0.0029 to -0.0000             | -0.00003 to +0.00003   | -2.15 to +0.53 | 0 of 12             |
| (c) baseline       | -0.917 to -0.063               | -0.912 to -0.061       | -6.88 to -2.24 | 0 of 12             |
| (d) linear, gcv    | -1.609 to -0.026               | -1.602 to -0.023       | -7.96 to -1.69 | 0 of 12             |
| positive control   | -0.108 to +0.124               | -0.028 to +0.222       | -0.61 to +4.71 | 9 of 12             |

The held-out partitions say what C1 to C3 say. Row (a)'s R2 against the train mean lies within 0.00004 of zero
(-0.000034 to +0.000030; K20). The positive control fails on AAPL 2015-2022 (both look-backs: R2 vs train mean
+0.009 and -0.028; `dm_t` +0.17 and -0.61), a single ticker's 176 rows (every held-out partition spans the same 176 dates; a pool's holds 880 rows), and narrowly on megacap5
2017-2024 at look-back 32 (`dm_t` 1.96). On a held-out partition of 176 dates the Newey-West lag is 4.

(Round 1) Four of these twelve partitions, the megacap5 and sector5 2017-2024 test sets, lie entirely inside C3's
cross-validation pool (A.4). They were scored as part of C3 before this held-out read, so for those four C4 is not
a first reading.

---

## Part H -- What was developed, and what the measurements say to develop next

### H.1 Developed in this arc (juniper-ml)

- **The experiment suites** `util/experiments/suites/lmu-equities/`: L1 (the look-back axis, 36 datasets minted
  through the interface), C0 (confirmation datasets minted with no out-of-sample number), and the two service
  confirmation suites; all four now say `mode: sequential` (G.3). Their three base configs (one per window)
  live at `util/ad-hoc/2026-12-01_lmu_equities_base_{2015-2022,2017-2024,2019-2026}.yaml`. The CI gate
  `tests/test_experiment_suite_yamls.py` loads every YAML under `util/experiments/suites/` as a suite, and these
  are experiment configs. The move changed every cell id (`run_suite` hashes the base path into it) and nothing
  else: the materialised configs differ only in `experiment.name`, which embeds the cell id
  (`service/cell_id_mapping_base_move.json`, 69 ids).
- **The harness** `util/ad-hoc/2026-12-01_lmu_equities_harness.py`: an in-process replica of `/v1/crossval` and of
  `/v1/train` + `/v1/predict`, bit-exact against the service (Part B), plus eight architecture and readout
  prototypes (`alignment`, `features`, `feature_subset`, `theta_multipliers`, `gamma_scale`, `const_guard`,
  `null_abstain`, `clamp`; `std_guard` and the `target` switch are instruments). Each prototype subclasses the
  model's own classes, is proven identical between its two implementations, and at its identity setting equals the
  service model bit for bit (B.1). Each is a tested reference implementation for the changes below.
- **The analysis tools**: `..._analyze.py` (trend tables), `..._plots.py`, `..._select.py` (the A.6 rule),
  `..._service_tables.py` (service tables, duplicate and harness comparisons), `..._gcv_abstention_probe.py`.
- **(Round 1) The provenance tools**: `..._archive_evidence.py` (`--pack-cells`), `..._rehome.py` (re-points the
  registries at an extracted archive and verifies every sha256), `..._environment.py` (`environment.json`), and
  for the round-1 corrections `util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py`,
  `..._rerun_late_evidence.bash` and `..._compare_results.py`; for round 2 `..._apply_fixes.py` (the validators'
  text fixes, all or nothing), `..._model_source_vs_tag.py` (B.6), and the final harness's re-checks
  `..._final_harness_checks.bash`, `..._regen_service_tables.bash`, `..._repack_check.py` and
  `..._archive_parity_check.bash` (B.5, J.2); for the landing `..._landing_snapshot.py`.

### H.2 Changes the measurements support (not made in this arc)

Each changes a published package's behaviour or request schema and the runner's YAML allowlist
(`util/experiments/run_experiment.py`), so each belongs in its own reviewed change, not in a study's PR.

| # | Where | Change | Measured case |
| --- | --- | --- | --- |
| R1 | juniper-recurrence-model | treat a memory column as constant when its train std is at most ~1e-8 of its feature's input scale (`const_guard`) | fixes C.3 mechanism 1: theta 5 and 10 from -3.3e11 / -4.2e11 to -1.09 / -18.5 (E.1); the exact-zero guard misses rounding noise by construction |
| R2 | juniper-recurrence-model | when GCV selects the null model, return the intercept-only fit (`null_abstain`) | the code says it abstains and does not; theta 21 -6.5e11 -> -0.35, d 3 -434 -> -3.5 (E.1) |
| R3 | juniper-recurrence-model + app schema | opt-in input alignment so the readout sees the last observation | volatility: +0.010 to +0.030 cv_r2 for `ret_range`, `absret`, `absret_range` and `window_z`, but lower `dm_t` (12 of 12 datasets for `ret_range` and `absret`), and under linear/gcv it blows up raw, `returns` and `logrel` (F.2); returns: nothing that helps, and under linear/gcv the worst S2 rows after the several-window ones (-295,856 raw; D). Opt-in only, and only with a safe readout |
| R4 | juniper-data `equities_seq` | an opt-in scale-free feature set (log returns, log high/low range) | under linear/gcv, volatility cv_r2 -0.93 (raw) -> +0.077 (`ret_range`) and 1 -> 12 D datasets with skill (F.1); RFF at ridge 1,000 on raw inputs has only small skill out of sample (R2 at most +0.010; within-fold IC about +0.07, against +0.28 to +0.36 for the scale-free row) (F.1, G.2); returns: -0.128 -> -0.014 at linear/1000 (D) |
| R5 | juniper-ml `util/experiment_stack.bash` | make concurrent port allocation atomic | 10 of 12 parallel cells lost in G.3; until fixed, run recurrence suites sequentially |
| R6 | configuration (now) | for the return target, `rff` at ridge >= 1e4 (or linear >= 1e6); never linear/gcv on raw inputs | D-mean cv_r2 -0.0036 against -0.095 for the harcot `rff-ridge1` row; G.2 and G.4 confirm it out of sample -- it is the constant predictor |

Not supported by the measurements: the clamp on its own (E.1: it makes theta 126 to 365 worse by orders of
magnitude, though together with the guard pair it improves 14 of 20 rows), multi-window memory (D, F.2), a wider
RFF bandwidth or more RFF features as a route to skill (C.2).

---

## Part I -- Conclusions, trends, and what they mean for the next experiments

### I.1 The answer to A.1

- **Skill on the next-day log return: none found, and none confirmed.**
  - 302 return-target configurations (241 distinct result vectors), the service's knobs and eight prototypes, on 12
    development datasets. Not one of the 3,624 (configuration, dataset) cells shows skill by A.6; none has cv_r2 > 0.
    Thirty have R2 against the train mean > 0 and `dm_t` > 0, at most +0.0015 and +1.60 (K3).
  - The best ties the constant predictor (-0.0036068 against -0.0036011).
  - Out of sample -- 8 confirmation datasets and 12 held-out test partitions -- the carried rows show skill on none.
- **What can be improved, and was: the measured cv_r2 of the service-supported configuration**, from the harcot
  `rff-ridge1` row's -0.0948 (D mean) to -0.0036 with ridge 1e5. It is confirmed out of sample: -0.0020 on C, and R2
  against the train mean within 0.00004 of zero on the test partitions. This is the removal of variance and nothing
  else; the improved model is the constant predictor.
- **The protocol detects a large effect.** The same protocol finds skill on the absolute next-day return on 12 of 12
  development datasets, 8 of 8 confirmation datasets and 9 of 12 held-out partitions (F.1, G.2, G.4). That holds at
  the harness's Newey-West lag (7 on the cross-validation pools, 4 on the 176-date held-out partitions). At lag 15 it holds on 9 of 12 D datasets and, among the confirmation sets, only
  on C3's four (F.1).
- **(Round 1) The power is now measured, and it is limited.** An oracle that knows an injected signal reaches 80%
  detection by A.6 at R2 of about 0.006 to 0.025 on one ticker, and about 0.0013 to 0.006 on a five-ticker pool
  (F.1). A fitted model needs a larger effect than the oracle for the same power, by a margin not measured (I.3
  item 2): the null says nothing about effects below those sizes and excludes larger ones only from some unmeasured
  size above them. The shrunk-oracle figures (0.006; 0.0013) are the binding ones, since a fitted model may shrink too.

### I.2 The trends (each measured; sections cited)

| Knob | Return target | Volatility target |
| --- | --- | --- |
| ridge | monotone toward the constant predictor, never past it (C.2) | interior optimum near 100 (linear) (F.2) |
| RFF width | a bump at ridge 1, peaking at 128 features (AAPL) and 256 to 512 (pools), below the smallest training fold (C.2) | -- |
| RFF bandwidth | smoother is better at ridge 1 up to twice the median heuristic; irrelevant at ridge 100 (C.2) | -- |
| memory order d | no trend at ridge 1.0; not measured at a sane ridge (C.2) | an optimum somewhere in d 2 to 8; the default 16 is past it on 12 of 12 datasets (F.2) |
| window theta | no trend at ridge 1.0; not measured at a sane ridge (C.2) | a plateau from about 10 to 63 days; the data-driven default is inside it at look-back 32 (44) and past it at look-back 64 (91) (F.2) |
| look-back | no trend through the service at ridge 1.0 (C.2, L1) | not swept |
| several windows | nothing at a sane readout; catastrophic under linear/gcv (D) | nothing (F.2) |
| last observation (alignment) | nothing that helps (D) | +0.010 to +0.030 cv_r2 for four scale-free inputs, but lower `dm_t` for three of them (`window_z`'s rises), and blow-ups for raw, `returns` and `logrel` under linear/gcv (F.2) |
| scale-free inputs | linear/1000: -0.128 (raw) to -0.014 (`returns_min`) and -0.021 (`ret_range`), most on AAPL; never above zero (D) | under linear/gcv, the difference between no skill and skill (F.1) |
| reversal (`returns_min`, `ret_range`, linear/1000) | pooled IC negative on 10 of 12 D datasets and, post-hoc, on 8 of 8 confirmation sets; never shows skill (D) | -- |
| fewer inputs | less variance (D) | -- |
| readout type | RFF never catastrophic; linear/gcv catastrophic on raw inputs (C.3, E) | linear beats RFF on scale-free inputs (F.2); on raw inputs RFF at ridge 1,000 has small skill and ranks days the right way within folds (F.1, post-hoc) |
| universe | -- | five-ticker pools score higher by cv_r2, mostly because cv_r2's eval-mean reference ignores the tickers' levels and partly through a cross-sectional level effect (a per-ticker mean alone passes A.6 on every D pool); by R2 vs train mean AAPL +0.161, the pools +0.203 and +0.255 (F.2) |
| the LMU against a rolling mean of \|r\| | -- | indistinguishable (F.2) |

### I.2a (Round 1) The hypotheses of A.5, adjudicated

| Hypothesis | Verdict | Evidence |
| --- | --- | --- |
| H1 -- variance dominates: cv_r2 rises with regularisation toward the constant predictor and stops there | **Supported in its conclusion, not in every shape.** No amount of shrinkage makes cv_r2 > 0 on D (0 of 1,140 S1 cells), and ridge (both readouts) and RFF bandwidth behave as predicted. RFF width is a bump, not monotone. `d` shows no monotone trend at ridge 1.0 | C.1, C.2 |
| H2 -- reading the last observation changes pooled IC measurably | **Not supported on returns** (IC moves within noise). On volatility it raises cv_r2 and R2 for four scale-free inputs and lowers `dm_t` for three of them (`window_z`'s rises), and it sinks raw, `returns` and `logrel` under linear/gcv | D, F.2 |
| H3 -- scale-free inputs improve cv_r2 over raw at the same readout, most on the five-ticker pools | **Mixed; contradicted for "most on the pools".** `returns_min`, `ret_range` and `window_z` beat raw at linear/1000 and rff/1.0 (at linear/1000 `returns_min` gains +0.234 on AAPL against +0.071 and +0.037 on the pools). `logrel`, one of the two inputs H3 names, is worse than raw at linear/1000 on all three universes (D mean -0.372 against -0.128) and catastrophic under linear/gcv; `returns`, the other, makes both pools worse at rff/1.0. On returns no input reaches skill. On volatility under linear/gcv the return-based inputs (`returns`, `ret_range`, `absret`, `absret_range`) take skill from 1 of 12 D datasets to 9 to 12 | D (K25), F.1 |
| H4 -- a positive control is detectable | **Supported at the harness's Newey-West lag** (lag 7: 12 of 12 D, 8 of 8 C; lag 4: 9 of 12 held-out). At lag 15: 9 of 12 D, and on C only C3 | F.1, G.2, G.4 |

### I.3 For future experiment design

1. **Stop sweeping LMU knobs on the raw return task.** 302 configurations bracket every knob the service exposes;
   the outcome is decided by variance, and the optimum is the constant predictor. A further sweep can only
   re-measure that. (`d` and theta were swept on returns only at RFF ridge 1.0 and under linear/gcv; several windows also at
   rff/1000, flat at -0.0039 to -0.0040 (D). A `d` / theta sweep at a sane ridge is the one
   untried corner, and the power bounds below say how small an effect it could find.)
2. **Measure power with the model, not only the oracle.** Round 1 measured the oracle's bound (I.1: R2 about 0.006
   to 0.025 on one ticker, 0.0013 to 0.006 on a pool). Before another return study, inject a synthetic signal of
   known R2 into `y`, fit the actual model, and find the smallest R2 it detects at each universe size.
3. **Change the task, not the knobs, if returns stay the goal**: cross-sectionally demeaned (relative) returns,
   longer horizons, or larger universes (the 14-symbol cap per request allows nearly three times the current five).
4. **Volatility is where the LMU can be studied.** It has measurable skill, an optimum in d between 2 and 8 and a
   plateau in theta, so architecture questions have answers there. Benchmark against the rolling mean of |r| (F.2:
   indistinguishable from the LMU), against a per-ticker mean on pools, and against standard volatility models
   before claiming architectural value.
5. **Fix the representation at the source (R4)**, then re-run the volatility trends on it through the service.
6. **Report R2 against the train mean beside cv_r2.** cv_r2 scores against the eval fold's own mean, an oracle;
   for volatility that oracle alone is worth 0.076 (B.4).
7. **Run recurrence suites sequentially until R5 is fixed**, or check every run's `ports.json` for uniqueness.
8. **(Round 1) Benchmark panels against a per-ticker mean.** On most pools (13 of 16: every D pool, all four C3 datasets and one C2
   dataset), a memoryless own-ticker mean already passes A.6 on volatility (F.2). A panel model's skill is the part above that.
9. **(Round 1) Report `dm_t` at several Newey-West lags**, or use a block bootstrap. The positive control's
   significance at lag 7 does not survive lag 15 on C1 and C2 (F.1).
10. **(Round 1) Keep confirmation data disjoint from development data in time.** C3 shared two thirds of its rows
    with D, and four of C4's twelve partitions were inside it (A.4). The next study should choose its confirmation windows
    after D's last date, or at least disclose the overlap before reading them.

---

## Part J -- Adversarial validation

Independent agents, each with one lens, each told to refute rather than confirm and to re-derive from the evidence
files rather than re-read this note. Round records follow.

### J.1 Round 1 (2026-12-02): four lanes on the first version

Reports: `validation/round1_lane{A_numbers,B_conclusions,C_code,D_reproducibility}.md`; each lane's scripts beside
them in `validation/validation-lane{A,B,C,D}/`. Every finding was re-derived from the evidence before it was accepted,
by `util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py` (output `validation/corrections_check_round1.txt`,
sections K1 to K27, cited as "K" in Parts B to I) and by re-running lane B's seeded simulations (identical output).
No finding was rejected. Round 1 changed no measured value in the first version's tables except where it added
evidence (B.1's fast-path row now counts grid `g00e`'s 28 records: 67 of 67, median speed-up 10.7x); it changed what
the text claimed about them, added measurements, and fixed code and evidence.

**Lane A -- numbers** (0 BLOCKER, 5 MAJOR, 10 MINOR, 5 NIT; every headline number re-derived):

| # | Finding | Verdict | What changed |
|---|---|---|---|
| A1 MAJOR | The clamp improves theta 42 to 91; it worsens only from 126 | confirmed (K7) | E.1, E.2, H.2 |
| A2 MAJOR | `current` blows up `returns` and `logrel` on volatility; its gain is +0.010 to +0.030 | confirmed (K8) | F.2, H.2 R3, I.2 |
| A3 MAJOR | S2's worst rows are several-window linear/gcv (-1e12 to -6e12) and `logrel` + current | confirmed (K9) | D table and text |
| A4 MAJOR | The `current` blow-ups are not constant-column failures: the guards do not move them | confirmed (K9) | D; the `logrel` mechanism withdrawn |
| A5 MAJOR | E.1's "std/magnitude 0.1 to 0.2" exists in no stored file | confirmed | the probe archives `feature_ratios`; E.1 quotes them (K22) |
| A6 | 99 grid points are 95 configurations and 1,140 cells; 302 ranked rows hold 241 distinct vectors | confirmed (K1, K2, K27) | Part C header, C.1, G.1, I.1 |
| A7 | Hit rate equals the train mean's only at RFF 3e4 and 1e5 | confirmed (K4) | C.1 |
| A8 | Bandwidth is not monotone (2 -> 4) | confirmed (K5) | C.2, I.2 |
| A9 | The `dm_t` curves; 18 S1 cells with R2 > 0, `dm_t` up to +1.60 | confirmed (K3, K5) | C.1, C.2 |
| A10 | Fold sizes; the width peaks lie below the smallest fold | confirmed (K6) | C.2, I.2 |
| A11 | Clamp + guard pair beats the pair on 14 of 20 rows | confirmed (K7) | E.2 |
| A12 | B.1's "1e-15" against G.3's 6.9e-13 | confirmed (K17) | B.1 |
| A13 | `fast_check` missed `feature_subset`, the transforms and most guard paths | confirmed then; closed by grid `g00e` (28 records) and lane C | B.1, Part E intro |
| A14 | G.3: all 12 first-run cells on data port 8110; `c010` / `c011`; four teardown groups | confirmed (K16) | G.3 |
| A15 | No prototype ran at the winning ridge | confirmed (K2) | G.1 table |
| NITs | sixth decimal; "within 0.00003"; the 9 columns; F.2 at d 8; C0 ran `/v1/train` | confirmed (K2, K20, K21) | G.1, G.4, I.1, D, F.2 |

**Lane B -- conclusions and statistics** (1 BLOCKER, 4 MAJOR, 4 MINOR, 1 NIT):

| # | Finding | Verdict | What changed |
|---|---|---|---|
| B1 BLOCKER | The positive control is significant at Newey-West lag 7, not robustly: 20/20, 13/20, 7/20 datasets at lags 7, 15, 30 | confirmed (`validation/dm_lags.jsonl`, K13) | A.6, F.1, G.2, I.1, I.2a, I.3 |
| B2 MAJOR | Little power: an oracle needs R2 about 0.006 to 0.025 (one ticker), 0.0013 to 0.006 (pool) | confirmed; both seeded simulations re-run, byte-identical | F.1, I.1, I.3 |
| B3 MAJOR | Rows (c) and (d) cannot detect \|y\| on raw inputs; "the readout cannot scale raw levels" is refuted | confirmed; post-hoc g10 measured RFF ridge 1,000 on raw inputs (K11, K26) | F.1, H.2 R4, I.2 |
| B4 MAJOR | Part G never tested D's reversal sign | confirmed; post-hoc g10 tested it on C (K10, K11) | D |
| B5 MAJOR | C overlaps D | confirmed from the NPZs (K15) | A.4, G.2, G.4, I.3 |
| B6 | d, theta, alignment, benchmark and panel trends are partly noise or metric-dependent | confirmed (K8, K12, K14) | F.2, I.2 |
| B7 | Headline the A.6 criterion; 30 cells have R2 > 0 and `dm_t` > 0 | confirmed (K3) | C.1, I.1 |
| B8 | The clamp text (= A1) | confirmed | E.1 |
| B9 | C.3 / E.1 claim more than the probe shows; a third failure mode; 86 sigma is out of support | confirmed (K22) | C.3, E.1 |
| B10 | Pooled IC artefact; H1 to H4 never adjudicated; control chosen on D; "skill on C3"; row (d) not near-null; return trends only at ridge 1.0 | confirmed (K12, K25) | A.6, C.2, G.1, G.2, I.2, I.2a, I.3 |

**Lane C -- code** (1 MAJOR, 2 MINOR, 2 NIT, 1 outside the lane; no harness bug changes a number in the text):

| # | Finding | Verdict | What changed |
|---|---|---|---|
| C1 MAJOR | The S2 figure plotted averages over a second varied knob | confirmed | `..._plots.py` draws one row per value of the smaller knob; `figures/s2_return_prototypes.png` regenerated (S1 and S3 figures regenerate byte-identically) |
| C2 | A resumed sweep silently mixes harness versions | confirmed; no drift measured (B.5) | `sweep` refuses a foreign resume unless `--allow-foreign-resume`; B.5 |
| C3 | Identity settings never compared with the service; paths the grids missed | closed by the lane | B.1 |
| C4 | `canonical()` counts the service model at an identity setting as a prototype | confirmed; selection unaffected | G.1 |
| C5 | `service_tables` could pair cells that differ in protocol, or truncate on a fold-count mismatch | confirmed | pairs on the protocol keys too; a mismatch gives None; the three tables regenerate content-identically |
| C6 | Part of the pools' volatility "skill" is a per-ticker level | confirmed (`null --ticker-mean`, K12) | F.2, I.2, I.3 |

**Lane D -- reproducibility** (1 BLOCKER, 5 MAJOR, 3 MINOR, 5 NIT):

| # | Finding | Verdict | What changed |
|---|---|---|---|
| D1 BLOCKER | 17 evidence files (5 `cells.tar.gz`, 12 console logs) were gitignored | confirmed | the study directory's `.gitignore` re-includes them; `git status --ignored` shows nothing |
| D2 MAJOR | The base configs inside the suites tree fail CI's suite test | confirmed | moved to `util/ad-hoc/`; 69 cell ids remapped (H.1) |
| D3 MAJOR | The CodeQL prescreen predicts 9 alerts | confirmed | 0 predicted |
| D4 MAJOR | The README recipe does not run as written | confirmed | README rewritten from lane D's verified commands |
| D5 MAJOR | The archive cannot be fed back; two checks pass comparing nothing; the SEC cache expires by mtime; one copy of the binaries | confirmed | `..._rehome.py`; `registry` and `parity` exit 1 on nothing; the README extracts with `tar -xzmf`; a second copy is an owner action |
| D6 MAJOR | The environment is not recorded | confirmed | `environment.json`; richer fingerprint; B.6 |
| D7 | The harness changed during the study, undisclosed | confirmed; no drift | B.5 |
| D8 | L1, C0 and C3 still parallel; C3 `c001` / `c002` shared a port | confirmed | all four suites `mode: sequential` |
| D9 | Note structure; a private memory cited; harcot's base unnamed; Part J empty; 5.3 MB of lane scratch in `validation/` | confirmed | Part E before F, G.3a under G.3; the citation replaced (B.2); C.3 names the file; this Part; the scratch trimmed to about 0.8 MB |
| D10 | NITs: suite headers, the look-back-256 comment, the README's 1e-15, `JUNIPER_EXP_PROJECT_DIR`, `registry` pairing | confirmed | fixed in the suites, the README and the harness |

**Measured during the corrections, beyond the lanes**:
- The confirmation cells, re-run through `parity` at the service's own BLAS threads
  (`validation/parity_confirmation_service_threads.jsonl`): C3 at 2 threads, 11 of 11 bit-exact, including `c011`,
  the linear/gcv cell that differed by 6.9e-13 at 1 thread. C3's `c001` was not re-read: its dataset NPZ is not in
  its own run dir (round 2 re-read it from the archive's copy of its dataset: exact, J.2). The C1 rerun at native
  threads: 12 of 12 bit-exact. Diagnostics were equal in all 23.
- `parity` records a suite's runs under the cell id `juniper-experiments` when the run dirs live outside the suite
  dir, as `run_suite`'s do. The `run` path in each record is right; `--cells` could not select such cells. Fixed in
  round 2 (J.2); the records written before the fix keep the old label.
- The late evidence, re-run with `28b8f6a3`, the harness that carried round 1's fixes (B.5).

### J.2 Round 2 (2026-12-02): three lanes on the corrected version

Reports: `validation/round2_lane{A_numbers,B_code,C_reproducibility}.txt`; each lane's scripts and outputs in
`validation/validation-r2-{a,b,c}/` (`validation/README.md` says how to run the archived scripts of both rounds). The
lanes re-derived the corrected note's numbers, ran the changed code against fixtures, and executed the README from a
clean extraction of the archive. Every MAJOR finding was re-derived before it was accepted, from the raw records or
by running the code, and no finding was rejected. Round 2 changed no measured number of the study. It corrected two
conclusions (A2-1, A2-2) and claims across Parts A to J and the README, and fixed the tools; the harness fixes made
the eleventh version, which re-ran the checks listed in B.5.

**Lane A -- numbers** (2 MAJOR, 16 MINOR, 15 NIT, 1 unverified; every table number re-derived exactly):

| # | Finding | Verdict | What changed |
|---|---|---|---|
| A2-1 MAJOR | RFF at ridge 1,000 on raw inputs does not "get the level right but not the ranking": its negative pooled IC is the between-fold artefact (the train mean scores lower still), within folds it ranks days the right way (36 of 40 confirmation folds), and its R2 is small | confirmed | F.1, H.2 R4, I.2 |
| A2-2 MAJOR | H3's own inputs do not support it: `logrel` is worse than raw at linear/1000 on all three universes (-0.372 against -0.128); `returns` makes both pools worse at rff/1.0 | confirmed | D table, I.2a H3 |
| MINOR | the held-out control used lag 4, not 7; `window_z`'s `dm_t` rises under `current` and raw inputs collapse; R3's "no effect on returns"; F.1's attribution to megacap5; I.2's theta and universe cells; ten harness versions, not nine; which recompute tested the fixes; archived lane scripts that do not run where they are; J.1's "no number changed"; the round-2 claims made before round 2; the direction of the power bound; the reversal within folds (19 and 28 of 40); the bandwidth multiple is a prototype; E.2's "scale-free inputs are sane"; the guards do act on the several-window rows (-6.07e12 -> -3,930) | confirmed | A.4, B.5, C header, C.2, D, E.2, F.1, F.2, G.4, H.2, I.1 to I.3, J.1; `validation/README.md` |
| NIT | 15 wording and precision points (date ranges per look-back, an uptick in `dm_t`, the dataset count behind a range, a checksum prefix, launches per second, C0's cross-validated control cell, ...) | confirmed | where each points |
| Unverified | B.6's "one comment line in `data.py`" | checked in round 2's fixes: 7 of 8 files equal the tag by git blob hash, `data.py` differs in line 48's comment (`util/ad-hoc/2026-12-02_lmu_equities_model_source_vs_tag.py`, `validation/model_source_vs_tag_v0_6_0.txt`) | B.6 |

**Lane B -- code** (3 MAJOR, 11 MINOR, 7 NIT; every byte-identity and exactness claim it re-ran held):

| # | Finding | Verdict | What changed |
|---|---|---|---|
| B2-1 MAJOR | `..._rerun_late_evidence.bash` exits 0 when a comparison fails (`cmp A B && echo` does not trip `set -e`) | confirmed (also lane C) | each `cmp` stands alone; re-run, `validation/rerun_late_evidence.txt` |
| B2-2 MAJOR | `..._service_tables.py` reads `cfg["protocol"]`, a key the harness never writes, so round 1's protocol pairing did nothing | confirmed; no committed table affected | it reads the top-level protocol keys; the three tables regenerate byte-identically |
| B2-3 MAJOR | `--pack-cells` adds `cells/` twice (156 members against 155) | confirmed | fixed; a re-pack of each committed tarball reproduces every member (name, type, size, content, mtime, owner) of all five |
| MINOR | the packer drops hidden files and can replace a complete tarball with a partial one; run-root cells all labelled `juniper-experiments`; `parity` trusts a lone NPZ without the manifest and skips runs silently; a resume can mix BLAS thread counts or sources, and `--repeat` bypassed the check; `compare_results` kept one copy of a repeated task and crashed on an error record; `git status` in other checkouts takes their index lock; the duplicate summary reads an uncompared pair as 0; K17 crashed on that None; archived scripts' paths; the 141 recompute's version | confirmed | fixed in the harness (B.5), `..._archive_evidence.py`, `..._compare_results.py` (which also reads holdout records and fails on an extra task), `..._service_tables.py`, `..._environment.py`, `..._note_corrections_check.py`; `validation/README.md`; the 141 recompute re-run with the committed harness, its version recorded (B.5) |
| NIT | README holdout fingerprint; g10's gzip level; three leftover "about 1e-15" statements; the console table showing one model per cell; outputs that append; g10 covering 36 look-backs; smaller notes (the `--clip` help, the port-race wording, two registry layouts the study never had) | confirmed | README (the g10 scope included); the C3 and C0 suite comments; `..._environment.py` (`environment.json` keeps the note text it was recorded with); the plots script's `--clip` help; the four suites' port-race wording (K16: in C1's first run `c008` took data port 8110 at 01:36:27Z while `c006` and `c007`, launched 18 s earlier, held it); the registry layouts need no change |

**Lane C -- reproducibility** (5 MAJOR, 10 MINOR, 9 NIT; on the study host every claim it re-ran reproduced, figures included):

| # | Finding | Verdict | What changed |
|---|---|---|---|
| C2-1 MAJOR | the README's relative equities-cache path is refused by `run_suite` (`run_suite.py:1593-1596`) | confirmed | README |
| C2-2 MAJOR | the corrections check off the host needs both registries rehomed and a juniper-data checkout beside juniper-ml | confirmed | README |
| C2-3 MAJOR | the g07 sweep had no stated check, and the compare script crashed on holdout records | confirmed | `..._compare_results.py` reads them; README check |
| C2-4 MAJOR | the late-evidence script exits 0 on a difference (= B2-1) | confirmed | fixed |
| C2-5 MAJOR | the parity checks cannot run off the study host; the archive holds every NPZ they need | confirmed: the lane placed archive NPZs by the manifests' dataset ids and reproduced two harcot cells and five L1 and C3 cells, C3's `c001` included, exactly; the five re-run with the committed harness, exact (below) | README recipe; B.1 |
| MINOR | `REG` / `REGC` not exported to the script; holdout-parity's new fingerprint field; the g01 file name; the compare script's counts; g10's gzip level and line counts; `registry` merges and five commands append; what "native" threads means elsewhere; L1's duplicates need the harcot store; run-root cell ids; the data client missing from the environment paragraph | confirmed | README; the harness (cell ids); `..._compare_results.py` |
| NIT | a line range off by two; the round-2 claim written before round 2; UTC against the host clock for the SEC files; which commands need the NPZs; "both" for three commands; 21 MB, not 11; the base-config string, not its path; "the last six commands"; the study worktree's name | confirmed | README |

**Measured during round 2's corrections, beyond the lanes**:
- The committed harness re-ran the checks listed in B.5: the late evidence, the 141-record recompute, the g07
  held-out sweep and four parity cells; the service tables and the five cells archives were re-made with round 2's
  scripts. Every one is equal (`validation/final_harness_checks.txt`).
- Lane C's parity from the evidence alone (C2-5), re-run with the committed harness: L1 `c000`, `c009` and `c035`
  and C3 `c001` and `c011` at 2 threads, 5 of 5 bit-exact with equal diagnostics
  (`util/ad-hoc/2026-12-02_lmu_equities_archive_parity_check.bash`; `validation/final_harness_checks.txt`).
