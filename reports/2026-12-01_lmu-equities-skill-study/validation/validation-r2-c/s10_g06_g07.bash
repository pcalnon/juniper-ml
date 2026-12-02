#!/usr/bin/env bash
# Round-2 lane c: README section 4, the last two commands (g06 confirmation sweep, g07 held-out), with the REHOMED
# registries; then the task-by-task comparison the README offers (section 3's compare script).
# Substitutions: tmp/ -> tmp/validation-r2-c/; REG/REGC -> the rehomed copies.
# GIT_OPTIONAL_LOCKS=0: the harness's fingerprint runs `git status` in the juniper-recurrence checkout; this keeps
# that read from refreshing (writing) that checkout's index. It changes no output.
set -u
export GIT_OPTIONAL_LOCKS=0
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
R=reports/2026-12-01_lmu-equities-skill-study
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
REG=$V/datasets.rehomed.json
REGC=$V/datasets_confirmation.rehomed.json
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ) harness $(sha256sum $H | cut -c1-12)"
case "${1:-both}" in
  g06|both)
    echo "+ sweep g06_confirmation (workers 10)"
    $PY $H sweep --registry $REGC --grid $R/grids/g06_confirmation.json --out $V/g06_confirmation.jsonl --workers 10
    echo "g06 sweep exit $?  $(date -u +%H:%M:%SZ)"
    echo "+ compare g06"
    python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py $V/g06_confirmation.jsonl $R/results/g06_confirmation.jsonl.gz
    echo "g06 compare exit $?"
    ;;
esac
case "${1:-both}" in
  g07|both)
    echo "+ holdout g07_holdout_dev"
    $PY $H holdout --registry $REG --grid $R/grids/g07_holdout_dev.json --out $V/g07_holdout_dev.jsonl > $V/g07_holdout_dev.console.log
    echo "g07 holdout exit $?  $(date -u +%H:%M:%SZ)"
    echo "+ console log vs committed console log"
    cmp $V/g07_holdout_dev.console.log $R/results/g07_holdout_dev.console.log && echo "g07 console log: BYTE"
    echo "+ compare g07 with the README's compare script"
    python3 util/ad-hoc/2026-12-02_lmu_equities_compare_results.py $V/g07_holdout_dev.jsonl $R/results/g07_holdout_dev.jsonl.gz
    echo "g07 compare exit $?"
    ;;
esac
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)"
