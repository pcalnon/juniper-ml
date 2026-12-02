#!/usr/bin/env bash
# Round-2 lane c: README section 5, as written with REG/REGC = the rehomed registries and tmp/ -> tmp/validation-r2-c/sec5/.
set -u
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
O=$V/sec5; mkdir -p $O; rm -f $O/*.jsonl $O/*.json
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
REG=$V/datasets.rehomed.json
REGC=$V/datasets_confirmation.rehomed.json
DEV="aapl_2015-2022_lb32 aapl_2015-2022_lb64 aapl_2017-2024_lb32 aapl_2017-2024_lb64 megacap5_2015-2022_lb32 megacap5_2015-2022_lb64 megacap5_2017-2024_lb32 megacap5_2017-2024_lb64 sector5_2015-2022_lb32 sector5_2015-2022_lb64 sector5_2017-2024_lb32 sector5_2017-2024_lb64"
echo "start $(date -u +%H:%M:%SZ)"
$PY $H null --registry $REG --datasets $DEV --out $O/null_reference_dev.json > $O/null_dev.stdout; echo "null dev exit $?"
$PY $H null --registry $REG --datasets $DEV --ticker-mean --out $O/null_reference_ticker_dev.json > $O/null_tdev.stdout; echo "null ticker dev exit $?"
$PY $H null --registry $REGC --ticker-mean --out $O/null_reference_ticker_confirm.json > $O/null_tconf.stdout; echo "null ticker confirm exit $?"
$PY $H dm-lags --registry $REG --grid $R/grids/g09_dm_lags_dev.json --out $O/dm_lags_dev.jsonl > $O/dm_dev.stdout; echo "dm-lags dev exit $?"
$PY $H dm-lags --registry $REGC --grid $R/grids/g09_dm_lags_confirm.json --out $O/dm_lags_confirm.jsonl > $O/dm_conf.stdout; echo "dm-lags confirm exit $?"
cat $O/dm_lags_dev.jsonl $O/dm_lags_confirm.jsonl | cmp - $R/validation/dm_lags.jsonl && echo "dm_lags (dev then confirm): BYTE"
cmp $O/null_reference_dev.json $R/results/null_reference_dev.json && echo "null_reference_dev.json: BYTE"
cmp $O/null_reference_ticker_dev.json $R/results/null_reference_ticker_dev.json && echo "null_reference_ticker_dev.json: BYTE"
cmp $O/null_reference_ticker_confirm.json $R/results/null_reference_ticker_confirm.json && echo "null_reference_ticker_confirm.json: BYTE"
echo "--- null without --datasets on REG (README: needed because the registry holds all 36 look-backs)"
$PY $H null --registry $REG --out $O/null_reference_dev_alldatasets.json > /dev/null; echo "exit $?"
cmp -s $O/null_reference_dev_alldatasets.json $R/results/null_reference_dev.json && echo "without --datasets: BYTE" || echo "without --datasets: differs ($(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))), 'records')" $O/null_reference_dev_alldatasets.json))"
echo "--- g10 sweeps $(date -u +%H:%M:%SZ)"
$PY $H sweep --registry $REG --grid $R/grids/g10_posthoc.json --out $O/g10_posthoc_dev.jsonl --workers 8 > $O/g10_dev.stdout 2>&1; echo "g10 dev exit $?"
$PY $H sweep --registry $REGC --grid $R/grids/g10_posthoc.json --out $O/g10_posthoc_confirm.jsonl --workers 8 > $O/g10_conf.stdout 2>&1; echo "g10 confirm exit $?"
python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py $O/g10_posthoc_dev.jsonl $R/results/g10_posthoc_dev.jsonl.gz; echo "compare dev exit $?"
python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py $O/g10_posthoc_confirm.jsonl $R/results/g10_posthoc_confirm.jsonl.gz; echo "compare confirm exit $?"
python3 -I $V/s13_strict_compare.py $O/g10_posthoc_dev.jsonl $R/results/g10_posthoc_dev.jsonl.gz; echo "strict dev exit $?"
python3 -I $V/s13_strict_compare.py $O/g10_posthoc_confirm.jsonl $R/results/g10_posthoc_confirm.jsonl.gz; echo "strict confirm exit $?"
echo "end $(date -u +%H:%M:%SZ)"
