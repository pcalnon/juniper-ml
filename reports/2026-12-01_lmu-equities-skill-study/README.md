# LMU x equities skill study -- evidence

The write-up is `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`. Every number and table in it is
computed from the files here by the scripts `util/ad-hoc/2026-12-01_lmu_equities_*.py` and
`util/ad-hoc/2026-12-02_lmu_equities_*`. Two rounds of adversarial validation checked it (note Part J). The commands
below come from round 1's reproducibility lane (`validation/validation-laneD/verified_commands.txt`) and from the
round-1 corrections; round 2 re-executed them from a clean extraction of the archive (its findings: note Part J).

## Layout

| Path | What it is |
|---|---|
| `datasets.json`, `datasets_confirmation.json` | dataset registries: name -> NPZ `path`, `dataset_id`, content `checksum`, `npz_sha256`, request `params`, `source_run` (absolute paths on the study host; see "Rehome") |
| `binaries_manifest.json` | sha256 of the binary archive and of each of its 104 members (44 NPZs, 60 equities-cache files) |
| `environment.json` | host, both conda environments, the checkouts and the service's BLAS threads per suite (note B.6) |
| `grids/` | sweep definitions: `g00`-`g00e` fast-path checks, `g01` S1 to `g05` S4b, `g06` confirmation, `g07` held-out, `g09` Newey-West lags, `g10` post-hoc |
| `results/*.jsonl.gz` | one JSON record per (configuration, dataset): fold and pooled metrics, diagnostics, provenance `fingerprint`; written by `gzip -n -9`, except the two `g10_posthoc_*` files (`gzip -n`, default level 6); `jsonl_sha256_before_gzip.txt` holds the uncompressed hashes, and the line counts of all but the two g10 files (108 and 24 lines) |
| `results/*.console.log` | the sweeps' console output (S1's line 22 shows its resume, note B.5) |
| `results/*_tables.md` | the analysis tables the note quotes |
| `results/selection.json` | the A.6 selection (note G.1) |
| `results/null_reference_dev.json`, `results/null_reference_ticker_{dev,confirm}.json` | the constant-predictor references; the `ticker` files add each row's own-ticker train mean (note B.4, F.2) |
| `parity_*.jsonl`, `holdout_parity_native.jsonl`, `fast_check.jsonl` | instrument validation (note B.1) |
| `probes/` | the GCV-abstention probe, with the `feature_ratios` of round 1 (note C.3, E.1) |
| `service/` | console logs of every suite run, the service tables (`*_service_tables.json`, `l1_service_tables.md`), `cell_id_mapping_base_move.json`, and `suites/<suite_id>/`: each suite's `registry.jsonl`, `suite_manifest.json`, `aggregate.csv`, `REPORT.md` and `cells.tar.gz` (per run: `manifest.json`, `ports.json`, `teardown.json`, `config/experiment.yaml`, dataset meta, crossval and train responses; no NPZs) |
| `figures/` | trend figures (Git LFS) |
| `validation/` | the adversarial rounds: both rounds' reports and lane scripts, `dm_lags.jsonl`, `corrections_check_round1.txt`, the re-checks of each harness version (`recompute_141_*.txt`, `rerun_late_evidence.txt`, `final_harness_checks.txt`), `parity_confirmation_service_threads.jsonl`, `model_source_vs_tag_v0_6_0.txt`; its `README.md` lists every file and says how to run the archived lane scripts |
| `.gitignore` | re-includes `*.tar.gz` and `*.log`, which the repository ignores (round 1, lane D #1) |

## The binary archive (not in git)

The 44 NPZ datasets and the equities cache they were minted from are packed in one archive outside git:
`/home/pcalnon/Development/python/Juniper/backups/2026-12-01_lmu-equities-skill-study/lmu-equities-skill-study-binaries.tar.gz`
(16.4 MB, sha256 `6448748a...`, every member pinned by `binaries_manifest.json`).

- **It is a single copy on the study host.** Keeping a second copy is an owner action: the owner decides where it
  lives.
- **It holds third-party data** (yfinance prices, SEC share counts). Keep it out of git and out of public places.
- **Extract it with `tar -xzmf`.** The `-m` matters. juniper-data trusts a cached SEC shares file for 7 days by its
  mtime (`juniper-data/juniper_data/generators/equities/generator.py:138` and `:1194-1202`). The 20 archived SEC files carry
  mtimes from 2026-12-02T00:34Z to 00:44Z (the evening of 2026-12-01 on the study host's US Central clock), so without
  `-m` a re-mint from this cache from 2026-12-09T00:34Z on fetches share counts from the network again instead of
  reusing the cached ones. `-m` stamps them with the extraction time, which buys 7 days from the extraction.

```bash
mkdir -p tmp/lmu-archive
tar -xzmf /home/pcalnon/Development/python/Juniper/backups/2026-12-01_lmu-equities-skill-study/lmu-equities-skill-study-binaries.tar.gz -C tmp/lmu-archive
sha256sum /home/pcalnon/Development/python/Juniper/backups/2026-12-01_lmu-equities-skill-study/lmu-equities-skill-study-binaries.tar.gz   # 6448748a...
```

### Rehome

The registries and each archived suite's `registry.jsonl` hold absolute paths on the study host.
`util/ad-hoc/2026-12-01_lmu_equities_rehome.py` writes copies that point into an extraction. It verifies every NPZ
against the manifest and the registry, and exits 1 naming any file that is missing or differs. The committed files
are never touched.

```bash
R=reports/2026-12-01_lmu-equities-skill-study
python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py registry --archive-root tmp/lmu-archive --manifest $R/binaries_manifest.json --registry $R/datasets.json --out tmp/datasets.rehomed.json
python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py registry --archive-root tmp/lmu-archive --manifest $R/binaries_manifest.json --registry $R/datasets_confirmation.json --out tmp/datasets_confirmation.rehomed.json
# an archived suite (SUITE = one of service/suites/*): its cells hold no NPZs, which `parity`, `holdout-parity` and `registry` need
mkdir -p tmp/lmu-cells/SUITE && tar -xzf $R/service/suites/SUITE/cells.tar.gz -C tmp/lmu-cells/SUITE
python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py suite --cells-root tmp/lmu-cells/SUITE/cells --suite-registry $R/service/suites/SUITE/registry.jsonl --out tmp/lmu-cells/SUITE/registry.jsonl
```

Below, `REG` and `REGC` are the two registries: the committed ones on the study host, or the rehomed copies anywhere
else.

## Environment

The harness and the recurrence service run in `/opt/miniforge3/envs/JuniperCascor1`: Python 3.14.7, numpy 2.5.3,
OpenBLAS 0.3.34, juniper-recurrence 0.8.1, juniper-recurrence-model 0.6.0 (editable, juniper-recurrence `1342ec72`),
juniper-model-core 0.3.2 and juniper-data-client 0.6.0 (editable, `861ae435`; the harness calls its
`validate_npz_contract`). The data service ran in `JuniperData` (juniper-data 0.17.1). `environment.json` records all
of it (note B.6). Every sweep and parity record carries a `fingerprint`: the harness sha256, code paths and
versions, a sha256 over the model, app and model-core sources, and the BLAS threads. Records written by the committed
harness add a path-independent source hash, the juniper-data-client version and each source's git head; the
committed results files predate those fields (note B.5).

```bash
python3 util/ad-hoc/2026-12-01_lmu_equities_environment.py --study-dir $R --out tmp/environment.json   # refresh the record (study host only: it reads /home/pcalnon/Development/python/Juniper and runs git in the sibling checkouts)
```

## Reproduce

Run from the juniper-ml checkout root. Write outputs to `tmp/`, then `cmp` them with the committed files. "BYTE"
means the output is byte-identical to the committed file. "CONTENT" means equal after dropping path-valued fields.

```bash
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
A=util/ad-hoc/2026-12-01_lmu_equities_analyze.py
S=util/ad-hoc/2026-12-01_lmu_equities_select.py
REG=$R/datasets.json            # or tmp/datasets.rehomed.json
REGC=$R/datasets_confirmation.json   # or tmp/datasets_confirmation.rehomed.json
HARCOT=/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z   # juniper-harcot branch task/owner-is-the-overtoad
DEV="aapl_2015-2022_lb32 aapl_2015-2022_lb64 aapl_2017-2024_lb32 aapl_2017-2024_lb64 megacap5_2015-2022_lb32 megacap5_2015-2022_lb64 megacap5_2017-2024_lb32 megacap5_2017-2024_lb64 sector5_2015-2022_lb32 sector5_2015-2022_lb64 sector5_2017-2024_lb32 sector5_2017-2024_lb64"
CONF="c1_2015-2022_lb32 c1_2015-2022_lb64 c2_2015-2022_lb32 c2_2015-2022_lb64 megacap5_2019-2026_lb32 megacap5_2019-2026_lb64 sector5_2019-2026_lb32 sector5_2019-2026_lb64"
```

### 1. Datasets through the experiment interface (only to re-mint; the archive already holds them)

```bash
CACHE="$HOME/.local/state/juniper-harcot/equities-cache"   # or "$PWD/tmp/lmu-archive/equities-cache": run_suite refuses a relative path (exit 2)
$PY util/experiments/run_suite.py --suite util/experiments/suites/lmu-equities/l1-lookback-datasets.yaml --shared-equities-cache "$CACHE"
$PY util/experiments/run_suite.py --suite util/experiments/suites/lmu-equities/c0-confirmation-mint.yaml --shared-equities-cache "$CACHE"
# Registration order matters: the harcot store FIRST, then L1. The first registration of a name wins, so the
# reverse order changes `path` and `source_run` of the 12 development datasets. The two registries are BYTE against
# the committed ones when the three commands run against the study's run roots.
rm -f tmp/datasets.json tmp/datasets_confirmation.json   # registry merges into an existing --out: a leftover file keeps its entries
$PY $H registry --harcot-study $HARCOT --out tmp/datasets.json
$PY $H registry --harcot-study ~/.local/state/juniper-experiments/suites/lmu-equities-l1-lookback-datasets-20261202T003343Z --out tmp/datasets.json
$PY $H registry --harcot-study ~/.local/state/juniper-experiments/suites/lmu-equities-c0-confirmation-mint-20261202T004245Z --out tmp/datasets_confirmation.json --exclude aapl_2015-2022_lb64
```

`JUNIPER_EXP_PROJECT_DIR` is the ecosystem root. Leave it unset from the canonical checkout. From a worktree, set it
to `/home/pcalnon/Development/python/Juniper`: `util/experiment_stack.bash:163` otherwise derives the root from the
script's location, which in a worktree lands inside `.claude/worktrees/`. The recurrence suites do not depend on it.
Their base configs (`../../../ad-hoc/...`) resolve literally, because `util/experiments/run_suite.py:502-530` rebases
only paths with a `juniper-*` component. The variable decides where the Prometheus target files go
(`util/experiment_stack.bash:178-181`). The study's runs set it to the worktree, so their target files went under
`<worktree>/juniper-deploy/prometheus/targets/` (each run's `teardown.json`).

The suites are `mode: sequential` (note G.3: parallel launches can share ports). A sequential suite runs the service
at native BLAS threads (note B.6).

### 2. Instrument checks (note B.1, B.5)

```bash
$PY $H --blas-threads 1 parity --harcot-study $HARCOT --out tmp/parity_blas1.jsonl                                   # 36 cells: 5 exact, all within 5.3e-15
$PY $H --blas-threads native parity --harcot-study $HARCOT --cells c003 c004 c009 c010 --out tmp/parity_blas_native.jsonl   # 4 of 4 exact
$PY $H --blas-threads native parity --harcot-study $HARCOT --out tmp/parity_native_all.jsonl                         # 36 of 36 exact (round 1)
$PY $H --blas-threads 2 parity --harcot-study ~/.local/state/juniper-experiments/suites/lmu-equities-l1-lookback-datasets-20261202T003343Z --out tmp/parity_l1_blas2.jsonl   # 36 of 36 exact
$PY $H --blas-threads native holdout-parity --harcot-study $HARCOT --cells c003 c004 c005 c015 --out tmp/holdout_parity_native.jsonl   # 4 of 4 exact; records equal holdout_parity_native.jsonl apart from `fingerprint`, which that file predates
for G in g00_fast_check g00b_fast_check_guard g00c_fast_check_const_guard g00d_fast_check_clamp g00e_fast_check_coverage; do
  $PY $H fast-check --registry $REG --grid $R/grids/$G.json --out tmp/fast_check.jsonl
done                                                                                                                # 67 of 67 identical (fast-check appends: start without tmp/fast_check.jsonl)
```

`parity` needs each run's NPZ, which lives in the harcot store or a live run root, not in the archived cells. It
exits 1 when it compares nothing. juniper-harcot does not track its store's NPZs (its `.gitignore` lists
`reports/studies/**/binaries/`), so off the study host no command of this section runs as written. The archive holds
every NPZ: copy into each run dir the archive member whose `dataset_id` the run's `manifest.json` names, as
`<run>/binaries/data/<dataset_id>.npz` in the harcot store or `<run>/data/<dataset_id>.npz` in a rehomed suite, and
point `parity` (or `holdout-parity`) at that store or suite dir. Round 2 reproduced two harcot cells this way (parity
and holdout-parity) and five L1 and C3 cells, C3's `c001` included, all exactly.

### 3. The sweeps (notes C to F)

```bash
for G in g01_ofat_service_knobs g02_prototypes g03_volatility_control_trends g04_std_guard_abstain g05_clamp; do
  $PY $H sweep --registry $REG --grid $R/grids/$G.json --out tmp/$G.jsonl --workers 12
done
```

A sweep is resume-safe: a task already in `--out` is skipped. It refuses to resume into records written by another
harness version unless given `--allow-foreign-resume`. To compare a fresh sweep with a committed file, task by task
and ignoring wall-clock, use `python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py tmp/X.jsonl $R/results/X.jsonl.gz`
(for g01 the committed file is `results/s1_ofat.jsonl.gz`). It pairs sweep records by `task_id` and holdout records by
dataset and configuration, requires every copy of a repeated task to agree, and exits 1 on a difference, a missing
task or an extra one (round 2 fixed all three; it used to keep only the last copy and pass an extra task).

### 4. Selection, confirmation, held-out (note G)

```bash
# BYTE only with --top 12 (the default 15 differs); the inputs may be the .gz files
python3 $S $R/results/s1_ofat.jsonl.gz $R/results/g02_prototypes.jsonl.gz $R/results/g04_std_guard_abstain.jsonl.gz $R/results/g05_clamp.jsonl.gz --registry $R/datasets.json --top 12 --out tmp/selection.json
# The confirmation grid embeds its own command line in "description", so it is BYTE (sha256 eed0c0a0...) only when
# the four inputs are passed exactly as these UNCOMPRESSED relative paths. Decompress copies under a scratch root
# rather than beside the .gz files (21 MB of untracked .jsonl in the evidence directory is one `git add` away from
# being committed), and run from that root:
X=$PWD/tmp/g06root; mkdir -p $X/$R/results
for F in s1_ofat g02_prototypes g04_std_guard_abstain g05_clamp; do gzip -dc $R/results/$F.jsonl.gz > $X/$R/results/$F.jsonl; done
(cd $X && python3 $OLDPWD/$S reports/2026-12-01_lmu-equities-skill-study/results/s1_ofat.jsonl reports/2026-12-01_lmu-equities-skill-study/results/g02_prototypes.jsonl reports/2026-12-01_lmu-equities-skill-study/results/g04_std_guard_abstain.jsonl reports/2026-12-01_lmu-equities-skill-study/results/g05_clamp.jsonl --registry $OLDPWD/$R/datasets.json --emit-grid g06_confirmation.json --confirm-datasets $CONF)
cmp $X/g06_confirmation.json $R/grids/g06_confirmation.json
$PY $H sweep --registry $REGC --grid $R/grids/g06_confirmation.json --out tmp/g06_confirmation.jsonl --workers 10
$PY $H holdout --registry $REG --grid $R/grids/g07_holdout_dev.json --out tmp/g07_holdout_dev.jsonl > tmp/g07_holdout_dev.console.log
cmp tmp/g07_holdout_dev.console.log $R/results/g07_holdout_dev.console.log   # BYTE
python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py tmp/g07_holdout_dev.jsonl $R/results/g07_holdout_dev.jsonl.gz   # 48 of 48 equal
```

### 5. References, lags and the post-hoc rows (note B.4, F.1, F.2, D)

```bash
$PY $H null --registry $REG --datasets $DEV --out tmp/null_reference_dev.json                          # BYTE
$PY $H null --registry $REG --datasets $DEV --ticker-mean --out tmp/null_reference_ticker_dev.json     # BYTE
$PY $H null --registry $REGC --ticker-mean --out tmp/null_reference_ticker_confirm.json                # BYTE
$PY $H dm-lags --registry $REG --grid $R/grids/g09_dm_lags_dev.json --out tmp/dm_lags_dev.jsonl
$PY $H dm-lags --registry $REGC --grid $R/grids/g09_dm_lags_confirm.json --out tmp/dm_lags_confirm.jsonl
cat tmp/dm_lags_dev.jsonl tmp/dm_lags_confirm.jsonl | cmp - $R/validation/dm_lags.jsonl                 # BYTE
# POST-HOC (after round 1, not pre-registered): the grid names no datasets; the registry decides
$PY $H sweep --registry $REG --grid $R/grids/g10_posthoc.json --out tmp/g10_posthoc_dev.jsonl --workers 8
$PY $H sweep --registry $REGC --grid $R/grids/g10_posthoc.json --out tmp/g10_posthoc_confirm.jsonl --workers 8
```

`null` needs `--datasets` for the development references, because the registry holds all 36 look-backs. The g10
grid names no datasets, so the development g10 sweep runs all 36: 108 records (3 rows x 36), 72 of them on look-backs
8, 16, 128 and 256, which are not development datasets. The note reads the 12 D datasets only (K11); an `analyze.py`
table over the whole file would average all 36.
`bash util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash` runs the last six commands and checks each one
(note B.5; `validation/rerun_late_evidence.txt` holds its comparisons section). It reads `REG` and `REGC` from the
environment, and the assignments above are not exported: run `export REG REGC` first, or it uses the committed
registries. It exits 1 at the first difference (round 2: its `cmp ... && echo` checks used to let one through).

### 6. Tables (all BYTE)

```bash
python3 $A $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --markdown tmp/s1_ofat_tables.md
python3 $A $R/results/g02_prototypes.jsonl.gz --grid $R/grids/g02_prototypes.json --registry $R/datasets.json --markdown tmp/s2_prototypes_tables.md
python3 $A $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --markdown tmp/s3_volatility_tables.md
python3 $A $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --by universe --markdown tmp/s3_volatility_tables_by_universe.md
python3 $A $R/results/g04_std_guard_abstain.jsonl.gz --grid $R/grids/g04_std_guard_abstain.json --registry $R/datasets.json --markdown tmp/s4_guard_tables.md
python3 $A $R/results/g05_clamp.jsonl.gz --grid $R/grids/g05_clamp.json --registry $R/datasets.json --markdown tmp/s4b_clamp_tables.md
python3 $A $R/results/g06_confirmation.jsonl.gz --grid $R/grids/g06_confirmation.json --registry $R/datasets_confirmation.json --by dataset --markdown tmp/g06_confirmation_tables.md
```

The tables read only the committed registries' names and checksums, so they need no NPZ and no rehoming.

### 7. The service suites and their tables (note B.2, G.3, G.3a)

```bash
$PY util/experiments/run_suite.py --suite util/experiments/suites/lmu-equities/c1-confirmation-2015-2022.yaml --shared-equities-cache "$CACHE"
$PY util/experiments/run_suite.py --suite util/experiments/suites/lmu-equities/c3-confirmation-2019-2026.yaml --shared-equities-cache "$CACHE"
# SUITE_DIR = a live suite dir (~/.local/state/juniper-experiments/suites/<suite_id>) or a rehomed archive (tmp/lmu-cells/<suite_id>)
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite <L1 SUITE_DIR> --harcot-study $HARCOT --out tmp/l1_service_tables.json   # stdout = l1_service_tables.md
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite <C3 SUITE_DIR> --compare-harness $R/results/g06_confirmation.jsonl.gz --registry $R/datasets_confirmation.json --out tmp/c3_confirmation_service_tables.json
python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite <C1 rerun SUITE_DIR> --compare-harness $R/results/g06_confirmation.jsonl.gz --registry $R/datasets_confirmation.json --out tmp/c1_confirmation_service_tables.json
```

Built from the archived suites (rehomed), the service tables are CONTENT-identical (their `suite`, `run` and
`stored_run` paths differ); built from the study's live suite dirs they are BYTE. The L1 table's `duplicates` come
from the harcot store: without it the script writes none and still exits 0. A fresh run of the suites above has new
cell ids (below), so its tables differ in every `cell_id`; it also runs C3 at native threads instead of 2 (not
measured). `run_suite` hashes the suite's
`base_config` string (the relative reference as written, not the resolved path) into each cell id, so round 1's move of the base configs changed every id.
`service/cell_id_mapping_base_move.json` maps the archived runs' ids to today's (69 ids). The overrides are unchanged;
the materialized configs differ only in `experiment.name`, which embeds the cell id.

### 8. Probes (note C.3, E.1; all BYTE)

```bash
for T in 5 10 21; do
  $PY util/ad-hoc/2026-12-01_lmu_equities_gcv_abstention_probe.py --registry $REG --dataset aapl_2017-2024_lb64 --d 16 --theta $T --feature-ratios week52_low --out tmp/gcv_abstention_aapl2017lb64_d16_theta$T.json
done
$PY util/ad-hoc/2026-12-01_lmu_equities_gcv_abstention_probe.py --registry $REG --dataset aapl_2017-2024_lb64 --d 2 --out tmp/gcv_abstention_aapl2017lb64_d2_thetaauto.json
```

### 9. Figures (note C.2, D, F.2)

```bash
P=util/ad-hoc/2026-12-01_lmu_equities_plots.py
$PY $P $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --block rff-ridge --block rff-features-r1 --block rff-gamma-r1 --block d-rff-r1 --block theta-rff-r1 --metrics cv_r2,ic,dm_t --clip -0.3 --out tmp/s1_rff_knobs.png --title "S1: RFF readout knobs (mean over each universe's 4 datasets; cv r2 clipped at -0.3)"
$PY $P $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --block linear-ridge --block d-linear-gcv --block theta-linear-gcv --metrics cv_r2,ic,dm_t --clip -1.0 --out tmp/s1_linear_knobs.png --title "S1: linear readout knobs (cv r2 clipped at -1.0; the clipped points are catastrophic folds)"
$PY $P $R/results/g02_prototypes.jsonl.gz --grid $R/grids/g02_prototypes.json --registry $R/datasets.json --block feat-linear-1000 --block feat-rff-1 --block subset-linear-gcv --metrics cv_r2,ic,dm_t --clip -0.3 --out tmp/s2_return_prototypes.png --title "S2: input representations on the return target, one row per alignment (cv r2 clipped at -0.3)"
$PY $P $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --block vol-d --block vol-theta --block vol-readout-linear --block vol-benchmark-rollmean --metrics cv_r2,r2os,ic,dm_t --out tmp/s3_volatility_trends.png --title "S3: positive control (target |next-day log return|; absret_range inputs, alignment current) -- LMU trends where signal exists"
```

They are BYTE in the study's environment (matplotlib in `JuniperCascor1`); another matplotlib version may differ
in bytes but not in content.

### 10. The round-1 re-derivations (note Part J)

```bash
$PY util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py > tmp/corrections_check_round1.txt   # BYTE vs validation/corrections_check_round1.txt
```

Section K15 opens the NPZs through BOTH committed registries' paths. On another host, copy the two rehomed
registries over `datasets.json` and `datasets_confirmation.json` in a scratch checkout: replacing `datasets.json`
alone fails in K15 (`FileNotFoundError` on a confirmation NPZ, exit 1). Section K21 reads
`juniper_data/generators/equities/defaults.py` from a juniper-data checkout beside the juniper-ml checkout (beside the
primary checkout when run from a worktree); without one it fails too.

## Bit-exactness

Numbers reproduce bit for bit at the BLAS thread count the service used. "Native" is OpenBLAS's default: 16 threads
on the study host's 16 logical CPUs, and only while `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS`
are unset (`--blas-threads native` leaves the caller's environment alone). On another host pass `--blas-threads 16`;
bit-exactness on another CPU was not tested.
- the harcot cells, 36 of 36 at native threads;
- L1, 36 of 36 at 2 threads;
- C3, 11 of 11 at 2 threads (its `c001` has no NPZ of its own to re-read; given the archive's NPZ for the dataset
  its manifest names, it is exact too, round 2);
- the C1 rerun, 12 of 12 at native threads.

A run-root suite's manifests carry `cell_id: null`. The harness then names a run by the cell directory of its
materialized config (round 2), so `--cells` selects run-root cells. `parity_l1_blas2.jsonl` and
`validation/parity_confirmation_service_threads.jsonl` predate that fix: their records say `juniper-experiments`, and
each record's `run` maps to its cell through the suite's `registry.jsonl`.

Across thread counts, fold r2 values moved by at most 5.3e-15, except one linear/gcv cell (C3 `c011`, 6.9e-13 at 1
thread against the service's 2), where GCV amplifies the summation order (note B.1, G.3).

## Known traps

- Run recurrence suites sequentially: parallel launches can be given the same ports (note G.3).
- Extract the archive with `tar -xzmf`, or a re-mint from 2026-12-09T00:34Z (UTC) refetches SEC share counts; with
  `-m`, a re-mint more than 7 days after the extraction still does.
- Register the harcot store before L1.
- `select.py` is BYTE only with `--top 12`; the emitted grid only with the uncompressed relative input paths.
- The registries' absolute paths must be rehomed on any other host; `parity` and `registry` exit 1 when they find
  nothing.
- `--shared-equities-cache` must be an absolute path (run_suite exits 2 otherwise).
- `parity`, `holdout-parity`, `holdout`, `fast-check` and `dm-lags` append to `--out`, and `registry` merges into it:
  start each from an absent output, or its BYTE comparison fails.
