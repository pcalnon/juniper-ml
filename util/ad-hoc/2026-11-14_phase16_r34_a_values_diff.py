#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'values_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A: compare the pre-launch pass's three values files key by key (values printed up to 150 chars)."""
import json
import sys
from pathlib import Path

base = Path(sys.argv[1])
names = ["r34_pre_values_trial.json", "r34_pre_values_trial2.json", "r34_pre_values_final.json"]
vals = [json.loads((base / n).read_text(encoding="utf-8")) for n in names]
keys = sorted(set().union(*vals))
print("keys:", len(keys), [len(v) for v in vals])
for k in keys:
    row = [v.get(k) for v in vals]
    same12 = row[1] == row[2]
    print(f"{k}: trial2==final {same12}; trial==final {row[0] == row[2]}")
    if not same12:
        print(f"    trial2: {str(row[1])[:150]}")
        print(f"    final : {str(row[2])[:150]}")
    if row[0] != row[2]:
        print(f"    trial : {str(row[0])[:150]}")
        if same12:
            print(f"    final : {str(row[2])[:150]}")
