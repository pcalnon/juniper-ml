#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'fi/fi_fires.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run 2's shim records: each parent abort's gap, its recorded fires (s after the failure), the next request after
the fire, and the lane's disabled changes; plus whether run 1 records any fire or lane change at all."""
import json
import sys

r1, r2 = sys.argv[1], sys.argv[2]
with open(r1, encoding="utf-8") as fh:
    d1 = json.load(fh)
for leg in d1["legs"]:
    for inj in leg["injections"]:
        if leg["label"] == "parent" and inj["lane"] == "metrics" and inj["kind"] == "abort":
            print("run 1 parent metrics abort: gap", inj["gap_s"], "| fire keys present:", [k for k in inj if "fire" in k or "lane_changes" in k], "| why:", str(inj.get("why"))[:300])
with open(r2, encoding="utf-8") as fh:
    d2 = json.load(fh)
for leg in d2["legs"]:
    for inj in leg["injections"]:
        fires = inj.get("fires_s")
        lc = inj.get("lane_changes")
        line = f"run 2 {leg['label']:<6} {inj['lane']} {inj['kind']:<5} gap {inj['gap_s']:7.3f} fires_s {fires}"
        if fires:
            line += f"  next-after-first-fire {inj['gap_s'] - fires[0]:.2f}"
        if lc is not None:
            line += f"  lane_changes {json.dumps(lc)[:160]}"
        print(line)
