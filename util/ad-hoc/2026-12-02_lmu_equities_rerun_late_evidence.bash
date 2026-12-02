#!/usr/bin/env bash
#####################################################################################################################
# Project: juniper-ml
# Sub-Project: ad-hoc tooling
# Author: Paul Calnon
# Created: 2026-12-02
# Status: ad-hoc -- investigation (LMU equities skill study, round-1 corrections)
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
# Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (Part B.5, Part J)
#
# Re-run, with the COMMITTED harness, the evidence written after the last recompute of the earlier files: the post-hoc
# g10 sweeps (written by harness fb82353a), the own-ticker null references and validation/dm_lags.jsonl. The null and
# dm-lags outputs must be byte-identical to the committed files; the sweeps must equal them task by task (all of
# `result` except wall-clock). Run from the juniper-ml checkout root:
#
#     bash util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash [OUT_DIR]     # default tmp/lmu-equities-rerun
#
# Needs the registered NPZs (the registries' "path" values, or a rehomed registry: see the study README). Exits 1 on
# the first difference.
#####################################################################################################################
set -euo pipefail
PY=${PY:-/opt/miniforge3/envs/JuniperCascor1/bin/python}
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
C=util/ad-hoc/2026-12-02_lmu_equities_compare_results.py
O=${1:-tmp/lmu-equities-rerun}
REG=${REG:-$R/datasets.json}
REGC=${REGC:-$R/datasets_confirmation.json}
DEV=(aapl_2015-2022_lb32 aapl_2015-2022_lb64 aapl_2017-2024_lb32 aapl_2017-2024_lb64 megacap5_2015-2022_lb32 megacap5_2015-2022_lb64 megacap5_2017-2024_lb32 megacap5_2017-2024_lb64 sector5_2015-2022_lb32 sector5_2015-2022_lb64 sector5_2017-2024_lb32 sector5_2017-2024_lb64)
mkdir -p "$O"
rm -f "$O"/g10_dev.jsonl "$O"/g10_confirm.jsonl "$O"/dm_lags_dev.jsonl "$O"/dm_lags_confirm.jsonl "$O"/dm_lags.jsonl
"$PY" "$H" sweep --registry "$REG" --grid $R/grids/g10_posthoc.json --out "$O"/g10_dev.jsonl --workers 8 --progress-every 200
"$PY" "$H" sweep --registry "$REGC" --grid $R/grids/g10_posthoc.json --out "$O"/g10_confirm.jsonl --workers 8 --progress-every 200
"$PY" "$H" null --registry "$REG" --datasets "${DEV[@]}" --ticker-mean --out "$O"/null_reference_ticker_dev.json
"$PY" "$H" null --registry "$REGC" --ticker-mean --out "$O"/null_reference_ticker_confirm.json
"$PY" "$H" dm-lags --registry "$REG" --grid $R/grids/g09_dm_lags_dev.json --out "$O"/dm_lags_dev.jsonl > /dev/null
"$PY" "$H" dm-lags --registry "$REGC" --grid $R/grids/g09_dm_lags_confirm.json --out "$O"/dm_lags_confirm.jsonl > /dev/null
cat "$O"/dm_lags_dev.jsonl "$O"/dm_lags_confirm.jsonl > "$O"/dm_lags.jsonl
echo "--- comparisons (committed harness $(sha256sum "$H" | cut -c1-12))"
# Each cmp stands alone. A failing command on the left of `&&` does not trip `set -e`, so `cmp A B && echo ...` let
# a difference through with exit status 0 (round-2 lane b). Alone, a differing cmp ends the script with status 1.
cmp "$O"/null_reference_ticker_dev.json $R/results/null_reference_ticker_dev.json
echo "null_reference_ticker_dev.json: byte-identical"
cmp "$O"/null_reference_ticker_confirm.json $R/results/null_reference_ticker_confirm.json
echo "null_reference_ticker_confirm.json: byte-identical"
cmp "$O"/dm_lags.jsonl $R/validation/dm_lags.jsonl
echo "dm_lags.jsonl (dev then confirmation): byte-identical"
python3 "$C" "$O"/g10_dev.jsonl $R/results/g10_posthoc_dev.jsonl.gz
python3 "$C" "$O"/g10_confirm.jsonl $R/results/g10_posthoc_confirm.jsonl.gz
