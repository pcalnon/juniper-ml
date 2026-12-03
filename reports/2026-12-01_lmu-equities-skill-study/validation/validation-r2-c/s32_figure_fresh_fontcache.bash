#!/usr/bin/env bash
# Round-2 lane c: section 9's BYTE claim with a FRESH matplotlib cache (an empty MPLCONFIGDIR, so matplotlib rebuilds its
# font list from the system fonts) -- what a new user of the same environment gets.
set -u
export PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
export MPLCONFIGDIR=$PWD/$V/mplconfig_fresh
rm -rf $MPLCONFIGDIR && mkdir -p $MPLCONFIGDIR
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
P=util/ad-hoc/2026-12-01_lmu_equities_plots.py
F9=$V/figures_fresh; mkdir -p $F9
$PY $P $R/results/s1_ofat.jsonl.gz --grid $R/grids/g01_ofat_service_knobs.json --registry $R/datasets.json --block linear-ridge --block d-linear-gcv --block theta-linear-gcv --metrics cv_r2,ic,dm_t --clip -1.0 --out $F9/s1_linear_knobs.png --title "S1: linear readout knobs (cv r2 clipped at -1.0; the clipped points are catastrophic folds)"; echo "fig2 exit $?"
cmp $F9/s1_linear_knobs.png $R/figures/s1_linear_knobs.png && echo "s1_linear_knobs.png with a fresh font cache: BYTE"
ls $MPLCONFIGDIR
