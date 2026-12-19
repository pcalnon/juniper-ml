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
# F-CANOPY-055's status-bar census (`2026-09-23_status_bar_apply_census.py`, rule unchanged) on canopy#731's merge
# and then on its first parent, one browser at a time, with identical settings: GPU, the Training Metrics tab, a
# 45 s settle, and the 150 s window that census's second fix run used, so a self-clocked lane can deliver the
# rule's floor of 10 responses. Each run goes through `2026-10-10_run_in_canopy_env.bash`, which brackets it with
# the host's load.
#
# Usage (from the juniper-ml worktree root):
#   bash util/ad-hoc/2026-10-10_pacer_merged_f055_census_pair.bash <merge-url> <parent-url> <out-dir>
#   e.g. ... http://127.0.0.1:8052 http://127.0.0.1:8053 reports/e2e-canopy-2026-09-02/pacer-merged-live
# ---------------------------------------------------------------------------
set -uo pipefail

MERGE="${1:?merge leg url}"
PARENT="${2:?parent leg url}"
OUT="${3:?out dir}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for url in "$MERGE" "$PARENT"; do
    case "$url" in
    *:8051*)
        echo "refusing :8051 (the trio's canopy)" >&2
        exit 2
        ;;
    esac
done
export JUNIPER_E2E_BROWSER_GPU=1

JUNIPER_E2E_CANOPY_URL="$MERGE" bash "$HERE/2026-10-10_run_in_canopy_env.bash" "$OUT/2026-10-10_status_bar_apply_census_merge_25c5c887.log.txt" \
    "$HERE/2026-09-23_status_bar_apply_census.py" --seconds 150 --out "$OUT/2026-10-10_status_bar_apply_census_merge_25c5c887.json"
S1=$?
JUNIPER_E2E_CANOPY_URL="$PARENT" bash "$HERE/2026-10-10_run_in_canopy_env.bash" "$OUT/2026-10-10_status_bar_apply_census_parent_4f69524b.log.txt" \
    "$HERE/2026-09-23_status_bar_apply_census.py" --seconds 150 --out "$OUT/2026-10-10_status_bar_apply_census_parent_4f69524b.json"
S2=$?
echo "merge exit=$S1 parent exit=$S2"
[[ $S1 -eq 0 && $S2 -eq 0 ]]
