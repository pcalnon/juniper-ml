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
# The full-history refetch period on two DEMO legs while each trains: canopy#731's merge, then its first parent.
#
# Round 1 of Phase 12's review (Lane 12-B1) showed the period is 5 x the lane's cycle, which the page sets, so the
# 24.0 s measured on the trio's idle legs (cycle ~5 s) need not hold on a page whose lane cycles faster: the merge's
# demo census cycled at 1.27-1.44 s. This measures it there. For each leg in turn it starts that leg's demo training
# (`POST /api/train/start` on the leg itself; no cascor and no juniper-data are involved), checks `/api/status`
# reads `is_running`, runs `2026-10-10_pacer_full_mode_cadence.py` on that leg alone (default settle 45 s, window
# 150 s) in the JuniperCanopy1 interpreter with rust_mudgeon's libtorch variables unset (as
# `2026-10-10_run_in_canopy_env.bash` does), and stops its training. One leg trains at a time, so neither run shares
# the host with the other's training (Lane 12-B1 found run 1 of the failure injection overlapping the latency drive).
#
# PREDICTIONS, fixed before the first run; each is the first line of its leg's log, stamped when written:
#   merge  (pacer, :8058):  the full-refetch period is 5 x a cycle of about 1.3 s plus the fetches' own longer round
#                           trips: 6-10 s, inside canopy's "roughly every 5-10 s", so its verdict reads HOLDS.
#   parent (:8059):         about 5 x its own cycle (1.7-2.1 s in its demo census): 8-12 s.
#
# Writes, under <out-dir>:
#   2026-10-10_full_mode_cadence_demo_<label>.json      the probe's transcript
#   2026-10-10_full_mode_cadence_demo_<label>.log.txt   the prediction, `uptime` before, the probe's console output,
#                                                       its exit status and `uptime` after, each stamped in UTC
#
# Usage (from the juniper-ml worktree root):
#   bash util/ad-hoc/2026-10-10_pacer_demo_full_mode_cadence_pair.bash <merge-demo-url> <parent-demo-url> <out-dir>
# ---------------------------------------------------------------------------
set -uo pipefail

MERGE="${1:?merge demo leg url}"
PARENT="${2:?parent demo leg url}"
OUT="${3:?out dir}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY=/opt/miniforge3/envs/JuniperCanopy1/bin/python
for url in "$MERGE" "$PARENT"; do
    case "$url" in
    *:8051* | *:8202* | *:8101*)
        echo "refusing the trio's ports" >&2
        exit 2
        ;;
    esac
done
mkdir -p "$OUT"
unset LD_LIBRARY_PATH LIBTORCH LIBTORCH_LIB

start_training() {
    curl -s --max-time 10 -X POST "$1/api/train/start" >/dev/null
    for _ in $(seq 1 15); do
        if curl -s --max-time 5 "$1/api/status" | grep -q '"is_running": *true'; then
            echo "training on $1"
            return 0
        fi
        sleep 1
    done
    echo "training did NOT start on $1" >&2
    return 1
}

run_leg() {
    local label="$1" kind="$2" url="$3" prediction="$4"
    local log="$OUT/2026-10-10_full_mode_cadence_demo_${label}.log.txt"
    printf 'PREDICTION (fixed before this run, written %s): %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$prediction" >"$log"
    start_training "$url" >>"$log" 2>&1 || return 1
    {
        printf 'load before %s  ' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
        uptime
    } >>"$log"
    "$PY" -B "$HERE/2026-10-10_pacer_full_mode_cadence.py" --leg "$kind=$url" --out "$OUT/2026-10-10_full_mode_cadence_demo_${label}.json" >>"$log" 2>&1
    local status=$?
    {
        echo "exit=$status"
        printf 'load after  %s  ' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
        uptime
    } >>"$log"
    curl -s --max-time 10 -X POST "$url/api/train/stop" >/dev/null
    return "$status"
}

run_leg merge-25c5c887 pacer "$MERGE" "full-refetch period 6-10 s, inside canopy's 5-10 s (verdict HOLDS)"
S1=$?
run_leg parent-4f69524b parent "$PARENT" "full-refetch period about 5 x its own cycle, 8-12 s"
S2=$?
echo "merge exit=$S1 parent exit=$S2"
[[ $S1 -eq 0 && $S2 -eq 0 ]]
