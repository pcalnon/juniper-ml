#!/usr/bin/env bash
# Round-2 lane c: parity from the EVIDENCE ALONE (archived cells + archive NPZs placed by s25_archive_parity.py), at the
# thread count each suite's service used (2 for L1 and C3).
set -u
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
PY=/opt/miniforge3/envs/JuniperCascor1/bin/python
H=util/ad-hoc/2026-12-01_lmu_equities_harness.py
rm -f $V/archparity/*.jsonl
echo "start $(date -u +%H:%M:%SZ)"
$PY $H --blas-threads 2 parity --harcot-study $V/archparity/lmu-equities-l1-lookback-datasets-20261202T003343Z --out $V/archparity/l1_blas2.jsonl; echo "L1 from the archive (2 threads) exit $?"
$PY $H --blas-threads 2 parity --harcot-study $V/archparity/lmu-equities-c3-confirmation-2019-2026-20261202T013704Z --out $V/archparity/c3_blas2.jsonl; echo "C3 from the archive (2 threads) exit $?"
echo "end $(date -u +%H:%M:%SZ)"
