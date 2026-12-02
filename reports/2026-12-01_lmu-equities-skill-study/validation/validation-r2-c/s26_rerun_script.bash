#!/usr/bin/env bash
# Round-2 lane c: README section 5's last paragraph, util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash.
#  1) run as intended: REG/REGC EXPORTED (the rehomed registries), OUT_DIR under tmp/validation-r2-c/;
#  2) the README's own variable style (REG=... without export) -- does the script see it? (prints set/unset only);
#  3) the script's "Exits 1 on the first difference": the real script, run from a scratch copy of the tree in which ONE
#     committed comparison file is altered (a trailing newline appended to null_reference_ticker_dev.json).
set -u
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
R=reports/2026-12-01_lmu-equities-skill-study
echo "=== 1) as intended $(date -u +%H:%M:%SZ)"
REG=$PWD/$V/datasets.rehomed.json REGC=$PWD/$V/datasets_confirmation.rehomed.json bash util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash $V/rerun > $V/rerun.stdout 2> $V/rerun.stderr
echo "rerun script exit $?"
sed -n '/^--- comparisons/,$p' $V/rerun.stdout > $V/rerun.comparisons.txt
sed -n '/^--- comparisons/,$p' $R/validation/rerun_late_evidence.txt > $V/rerun.committed_comparisons.txt
cmp $V/rerun.comparisons.txt $V/rerun.committed_comparisons.txt && echo "comparisons section == validation/rerun_late_evidence.txt's: BYTE"
echo "whole stdout lines: $(wc -l < $V/rerun.stdout); committed rerun_late_evidence.txt lines: $(wc -l < $R/validation/rerun_late_evidence.txt)"
echo "=== 2) the README's non-exported assignment"
bash $V/s26b_export_demo.bash
echo "=== 3) tampered committed copy in a scratch tree $(date -u +%H:%M:%SZ)"
SC=$V/scratch3
rm -rf $SC && mkdir -p $SC/util/ad-hoc $SC/$R/validation
cp -p util/ad-hoc/2026-12-01_lmu_equities_harness.py util/ad-hoc/2026-12-02_lmu_equities_compare_results.py util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash $SC/util/ad-hoc/
cp -rp $R/grids $R/results $SC/$R/
cp -p $R/validation/dm_lags.jsonl $SC/$R/validation/
cp -p $R/datasets.json $R/datasets_confirmation.json $SC/$R/
echo "" >> $SC/$R/results/null_reference_ticker_dev.json
cmp -s $SC/$R/results/null_reference_ticker_dev.json $R/results/null_reference_ticker_dev.json || echo "scratch copy of null_reference_ticker_dev.json now differs from the committed file (by design)"
(cd $SC && REG=$OLDPWD/$V/datasets.rehomed.json REGC=$OLDPWD/$V/datasets_confirmation.rehomed.json bash util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash tmp/rerun > ../scratch3.stdout 2> ../scratch3.stderr)
echo "rerun script on the tampered tree: exit $?"
sed -n '/^--- comparisons/,$p' $V/scratch3.stdout
echo "end $(date -u +%H:%M:%SZ)"
