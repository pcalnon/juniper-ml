#!/usr/bin/env bash
# Round-2 lane c: README section 8 (probes) and section 9 (figures), as written with REG = the rehomed registry and
# tmp/ -> tmp/validation-r2-c/. PYTHONDONTWRITEBYTECODE=1 keeps the probe/plots imports from writing .pyc files into
# util/ad-hoc/__pycache__; MPLCONFIGDIR points matplotlib's cache at this directory, seeded with a copy of the user's
# existing font cache (fontlist-v390.json) so fonts resolve as they did for the study.
set -u
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
export MPLCONFIGDIR=$PWD/$V/mplconfig
mkdir -p $MPLCONFIGDIR && cp -p ~/.cache/matplotlib/fontlist-v390.json $MPLCONFIGDIR/
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
REG=$V/datasets.rehomed.json
P8=$V/probes; mkdir -p $P8
echo "=== section 8 $(date -u +%H:%M:%SZ)"
for T in 5 10 21; do
  $PY util/ad-hoc/2026-12-01_lmu_equities_gcv_abstention_probe.py --registry $REG --dataset aapl_2017-2024_lb64 --d 16 --theta $T --feature-ratios week52_low --out $P8/gcv_abstention_aapl2017lb64_d16_theta$T.json > $P8/theta$T.stdout 2>&1
  echo "probe theta $T exit $?"
done
$PY util/ad-hoc/2026-12-01_lmu_equities_gcv_abstention_probe.py --registry $REG --dataset aapl_2017-2024_lb64 --d 2 --out $P8/gcv_abstention_aapl2017lb64_d2_thetaauto.json > $P8/d2.stdout 2>&1
echo "probe d2 exit $?"
for F in gcv_abstention_aapl2017lb64_d16_theta5 gcv_abstention_aapl2017lb64_d16_theta10 gcv_abstention_aapl2017lb64_d16_theta21 gcv_abstention_aapl2017lb64_d2_thetaauto; do
  cmp $P8/$F.json $R/probes/$F.json && echo "$F.json: BYTE"
done
echo "=== section 9 $(date -u +%H:%M:%SZ)"
F9=$V/figures; mkdir -p $F9
P=util/ad-hoc/2026-12-01_lmu_equities_plots.py
$PY $P $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --block rff-ridge --block rff-features-r1 --block rff-gamma-r1 --block d-rff-r1 --block theta-rff-r1 --metrics cv_r2,ic,dm_t --clip -0.3 --out $F9/s1_rff_knobs.png --title "S1: RFF readout knobs (mean over each universe's 4 datasets; cv r2 clipped at -0.3)"; echo "fig1 exit $?"
$PY $P $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --block linear-ridge --block d-linear-gcv --block theta-linear-gcv --metrics cv_r2,ic,dm_t --clip -1.0 --out $F9/s1_linear_knobs.png --title "S1: linear readout knobs (cv r2 clipped at -1.0; the clipped points are catastrophic folds)"; echo "fig2 exit $?"
$PY $P $R/results/g02_prototypes.jsonl.gz --grid $R/grids/g02_prototypes.json --registry $R/datasets.json --block feat-linear-1000 --block feat-rff-1 --block subset-linear-gcv --metrics cv_r2,ic,dm_t --clip -0.3 --out $F9/s2_return_prototypes.png --title "S2: input representations on the return target, one row per alignment (cv r2 clipped at -0.3)"; echo "fig3 exit $?"
$PY $P $R/results/g03_volatility_control_trends.jsonl.gz --grid $R/grids/g03_volatility_control_trends.json --registry $R/datasets.json --block vol-d --block vol-theta --block vol-readout-linear --block vol-benchmark-rollmean --metrics cv_r2,r2os,ic,dm_t --out $F9/s3_volatility_trends.png --title "S3: positive control (target |next-day log return|; absret_range inputs, alignment current) -- LMU trends where signal exists"; echo "fig4 exit $?"
for F in s1_rff_knobs s1_linear_knobs s2_return_prototypes s3_volatility_trends; do
  cmp $F9/$F.png $R/figures/$F.png && echo "$F.png: BYTE"
done
echo "end $(date -u +%H:%M:%SZ)"
