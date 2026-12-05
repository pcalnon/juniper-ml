#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — run wrapper for one phase's live checks; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
# Run one F-CANOPY-058 census v2 on a verify leg serving canopy's request/ack pacer, unchanged, and bracket it with
# the host's load, so a run's cadence can be read against what else the host was doing.
#
# It runs `2026-10-08_f058_census_v2_on_pacer_leg.py` (the census with the paced feeder's multi-output key) with
# its default windows (settle 45 s, baseline 240 s, each trigger 180 s, idle 600 s). It never touches :8051 (the
# census itself refuses it) and writes nothing to cascor or juniper-data.
#
# Writes, under <out-dir>:
#   f058-census-<label>.json            the census transcript
#   f058-census-<label>.log.txt         its console output (the repository ignores *.log), with the exit status last
#   f058-census-<label>.load.txt        `uptime` immediately before and immediately after, each stamped in UTC
#
# Usage (from the juniper-ml worktree root):
#   bash util/ad-hoc/2026-10-10_pacer_merged_census_run.bash <canopy-url> <out-dir> <label>
#   e.g. bash util/ad-hoc/2026-10-10_pacer_merged_census_run.bash http://127.0.0.1:8052 \
#            reports/e2e-canopy-2026-09-02/pacer-merged-live 25c5c887-run1
# ---------------------------------------------------------------------------
set -uo pipefail

URL="${1:?canopy url}"
OUT="${2:?out dir}"
LABEL="${3:?label}"
case "$URL" in
*:8051*)
    echo "refusing :8051 (the trio's canopy)" >&2
    exit 2
    ;;
esac
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY=/opt/miniforge3/envs/JuniperCanopy1/bin/python
mkdir -p "$OUT"
LOAD="$OUT/f058-census-$LABEL.load.txt"
LOG="$OUT/f058-census-$LABEL.log.txt"

{
    printf 'before %s  ' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    uptime
} >"$LOAD"

# JuniperCanopy1 must not see rust_mudgeon's libtorch (the conda hooks that strip these do not run when the
# interpreter is called directly).
unset LD_LIBRARY_PATH LIBTORCH LIBTORCH_LIB
export JUNIPER_E2E_CANOPY_URL="$URL"
"$PY" -B "$HERE/2026-10-08_f058_census_v2_on_pacer_leg.py" --out "$OUT/f058-census-$LABEL.json" >"$LOG" 2>&1
STATUS=$?
echo "exit=$STATUS" >>"$LOG"

{
    printf 'after  %s  ' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    uptime
} >>"$LOAD"
exit "$STATUS"
