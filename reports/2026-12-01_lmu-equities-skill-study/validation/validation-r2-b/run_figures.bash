#!/usr/bin/env bash
# Round-2 lane b: regenerate the four committed figures with the committed plots script (README section 9) into
# tmp/validation-r2-b/figures/ and cmp each with the committed PNG. Run from the worktree root.
set -uo pipefail
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
P=util/ad-hoc/2026-12-01_lmu_equities_plots.py
O=tmp/validation-r2-b/figures
mkdir -p "$O"
"$PY" $P $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --block rff-ridge --block rff-features-r1 --block rff-gamma-r1 --block d-rff-r1 --block theta-rff-r1 --metrics cv_r2,ic,dm_t --clip -0.3 --out $O/s1_rff_knobs.png --title "S1: RFF readout knobs (mean over each universe's 4 datasets; cv r2 clipped at -0.3)"
"$PY" $P $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --block linear-ridge --block d-linear-gcv --block theta-linear-gcv --metrics cv_r2,ic,dm_t --clip -1.0 --out $O/s1_linear_knobs.png --title "S1: linear readout knobs (cv r2 clipped at -1.0; the clipped points are catastrophic folds)"
"$PY" $P $R/results/g02_prototypes.jsonl.gz --grid $R/grids/g02_prototypes.json --registry $R/datasets.json --block feat-linear-1000 --block feat-rff-1 --block subset-linear-gcv --metrics cv_r2,ic,dm_t --clip -0.3 --out $O/s2_return_prototypes.png --title "S2: input representations on the return target, one row per alignment (cv r2 clipped at -0.3)"
"$PY" $P $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --block vol-d --block vol-theta --block vol-readout-linear --block vol-benchmark-rollmean --metrics cv_r2,r2os,ic,dm_t --out $O/s3_volatility_trends.png --title "S3: positive control (target |next-day log return|; absret_range inputs, alignment current) -- LMU trends where signal exists"
for F in s1_rff_knobs s1_linear_knobs s2_return_prototypes s3_volatility_trends; do
  if cmp -s $O/$F.png $R/figures/$F.png; then echo "$F.png: BYTE-identical"; else echo "$F.png: DIFFERS"; fi
done
