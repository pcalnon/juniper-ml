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
# A short F-CANOPY-058 census v2 on two DEMO legs while each trains: canopy#731's merge, then its first parent.
#
# Demo legs (`2026-09-04_canopy_verify_instance.bash` with CANOPY_VERIFY_DEMO_MODE=1 and both service URLs pointed
# at nothing) run canopy's own simulated training and broadcast its metrics over canopy's WebSocket, so the page's
# metrics stream is live and the window view's feeder answers without fetching: a regime no census on the trio's
# idle legs reached. This starts each demo leg's training (`POST /api/train/start` on the demo leg itself; no cascor
# and no juniper-data are involved), checks `/api/status` reads `is_running`, and runs the census with shortened
# windows (settle 45 s, baseline 120 s, each trigger 60 s, idle 120 s): the merge through
# `2026-10-08_f058_census_v2_on_pacer_leg.py` (the paced feeder's key), the parent through
# `2026-10-04_f058_census_v2_live.py` itself. Each run goes through `2026-10-10_run_in_canopy_env.bash`. The legs'
# training is stopped afterwards.
#
# Usage (from the juniper-ml worktree root):
#   bash util/ad-hoc/2026-10-10_pacer_demo_training_census_pair.bash <merge-demo-url> <parent-demo-url> <out-dir>
# ---------------------------------------------------------------------------
set -uo pipefail

MERGE="${1:?merge demo leg url}"
PARENT="${2:?parent demo leg url}"
OUT="${3:?out dir}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for url in "$MERGE" "$PARENT"; do
    case "$url" in
    *:8051* | *:8202* | *:8101*)
        echo "refusing the trio's ports" >&2
        exit 2
        ;;
    esac
done
WINDOWS=(--settle 45 --baseline 120 --window 60 --idle 120)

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

start_training "$MERGE" || exit 1
JUNIPER_E2E_CANOPY_URL="$MERGE" bash "$HERE/2026-10-10_run_in_canopy_env.bash" "$OUT/f058-census-demo-training-merge-25c5c887.log.txt" \
    "$HERE/2026-10-08_f058_census_v2_on_pacer_leg.py" "${WINDOWS[@]}" --out "$OUT/f058-census-demo-training-merge-25c5c887.json"
S1=$?
curl -s --max-time 10 -X POST "$MERGE/api/train/stop" >/dev/null

start_training "$PARENT" || exit 1
JUNIPER_E2E_CANOPY_URL="$PARENT" bash "$HERE/2026-10-10_run_in_canopy_env.bash" "$OUT/f058-census-demo-training-parent-4f69524b.log.txt" \
    "$HERE/2026-10-04_f058_census_v2_live.py" "${WINDOWS[@]}" --out "$OUT/f058-census-demo-training-parent-4f69524b.json"
S2=$?
curl -s --max-time 10 -X POST "$PARENT/api/train/stop" >/dev/null
echo "merge exit=$S1 parent exit=$S2"
[[ $S1 -eq 0 && $S2 -eq 0 ]]
