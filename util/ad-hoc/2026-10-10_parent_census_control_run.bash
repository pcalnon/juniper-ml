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
# A same-day control for Phase 12's two F-CANOPY-058 census runs on canopy#731's merge: one census v2 run on the
# verify leg serving the merge's first parent `4f69524b`, with the same default windows (settle 45 s, baseline
# 240 s, each trigger 180 s, idle 600 s), through `2026-10-04_f058_census_v2_live.py` itself (the parent's feeder
# has a single Output, the census's own key).
#
# Round 1 of Phase 12's review (Lane 12-B2) found the ledger's "each beside its first parent" false for those two
# runs: both ran on the merge's leg `:8052` only, and their parent controls were Phase 11's 2026-10-05 runs on the
# `main` of that day. This run supplies the contrast on the same legs, the same trio and the same day, hours after
# the merge's runs, not beside them.
#
# PREDICTION, fixed before the run; it is the first line of the log, stamped when written: on `4f69524b`, as in
# both 2026-10-05 runs (18 and 11 evicted; 13 and 15 watchdog fires), at least one eviction in the run, and at
# least one watchdog fire that the release trace reads as false (the lane enabled within the 30 s before it).
#
# Writes, under <out-dir>:
#   f058-census-<label>.json      the census transcript
#   f058-census-<label>.log.txt   the prediction, `uptime` before, the census's console output, its exit status and
#                                 `uptime` after, each stamped in UTC
#
# Usage (from the juniper-ml worktree root):
#   bash util/ad-hoc/2026-10-10_parent_census_control_run.bash <parent-leg-url> <out-dir> <label>
#   e.g. bash util/ad-hoc/2026-10-10_parent_census_control_run.bash http://127.0.0.1:8053 \
#            reports/e2e-canopy-2026-09-02/pacer-merged-live 4f69524b-control
# ---------------------------------------------------------------------------
set -uo pipefail

URL="${1:?canopy url}"
OUT="${2:?out dir}"
LABEL="${3:?label}"
case "$URL" in
*:8051* | *:8202* | *:8101*)
    echo "refusing the trio's ports" >&2
    exit 2
    ;;
esac
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY=/opt/miniforge3/envs/JuniperCanopy1/bin/python
mkdir -p "$OUT"
LOG="$OUT/f058-census-$LABEL.log.txt"
PREDICTION="at least one eviction in the run, and at least one watchdog fire the release trace reads as false (the lane enabled within the 30 s before it), as in both 2026-10-05 runs"

printf 'PREDICTION (fixed before this run, written %s): %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$PREDICTION" >"$LOG"
{
    printf 'load before %s  ' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    uptime
} >>"$LOG"
# JuniperCanopy1 must not see rust_mudgeon's libtorch (the conda hooks that strip these do not run when the
# interpreter is called directly).
unset LD_LIBRARY_PATH LIBTORCH LIBTORCH_LIB
export JUNIPER_E2E_CANOPY_URL="$URL"
"$PY" -B "$HERE/2026-10-04_f058_census_v2_live.py" --out "$OUT/f058-census-$LABEL.json" >>"$LOG" 2>&1
STATUS=$?
{
    echo "exit=$STATUS"
    printf 'load after  %s  ' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    uptime
} >>"$LOG"
exit "$STATUS"
