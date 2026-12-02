#!/usr/bin/env bash
# Lane D validation: re-derive each committed *_tables.md with the analyze script and compare bytes.
set -u
W=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver
R=$W/reports/2026-12-01_lmu-equities-skill-study
A=$W/util/ad-hoc/2026-12-01_lmu_equities_analyze.py
O=$W/tmp/validation-laneD/tables
mkdir -p "$O"

try() {
    local name=$1
    shift
    python3 -I "$A" "$@" --markdown "$O/$name" > "$O/$name.stdout" 2>&1
    if cmp -s "$O/$name" "$R/results/$name"; then
        echo "IDENTICAL  $name  <- $*"
    else
        echo "DIFFERENT  $name  <- $* ($(diff "$O/$name" "$R/results/$name" | wc -l) diff lines)"
    fi
}

try s1_ofat_tables.md "$R/results/s1_ofat.jsonl.gz" --grid "$R/grids/g01_ofat_service_knobs.json" --registry "$R/datasets.json"
try s2_prototypes_tables.md "$R/results/g02_prototypes.jsonl.gz" --grid "$R/grids/g02_prototypes.json" --registry "$R/datasets.json"
try s3_volatility_tables.md "$R/results/g03_volatility_control_trends.jsonl.gz" --grid "$R/grids/g03_volatility_control_trends.json" --registry "$R/datasets.json"
try s3_volatility_tables_by_universe.md "$R/results/g03_volatility_control_trends.jsonl.gz" --grid "$R/grids/g03_volatility_control_trends.json" --registry "$R/datasets.json" --by universe
try s4_guard_tables.md "$R/results/g04_std_guard_abstain.jsonl.gz" --grid "$R/grids/g04_std_guard_abstain.json" --registry "$R/datasets.json"
try s4b_clamp_tables.md "$R/results/g05_clamp.jsonl.gz" --grid "$R/grids/g05_clamp.json" --registry "$R/datasets.json"
try g06_confirmation_tables.md "$R/results/g06_confirmation.jsonl.gz" --grid "$R/grids/g06_confirmation.json" --registry "$R/datasets_confirmation.json"
# variants without --grid
try s1_ofat_tables.md "$R/results/s1_ofat.jsonl.gz"
try s2_prototypes_tables.md "$R/results/g02_prototypes.jsonl.gz"
try s3_volatility_tables.md "$R/results/g03_volatility_control_trends.jsonl.gz"
try s3_volatility_tables_by_universe.md "$R/results/g03_volatility_control_trends.jsonl.gz" --by universe
try s4_guard_tables.md "$R/results/g04_std_guard_abstain.jsonl.gz"
try s4b_clamp_tables.md "$R/results/g05_clamp.jsonl.gz"
try g06_confirmation_tables.md "$R/results/g06_confirmation.jsonl.gz"
