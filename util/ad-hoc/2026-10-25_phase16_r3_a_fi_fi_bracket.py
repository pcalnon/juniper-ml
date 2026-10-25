#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'fi/fi_bracket.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""The merge's nine injections: gap to the next request (must be a stale re-issue) and to the next tick after it."""
import json
import sys

gaps, ticks = [], []
for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    for leg in d["legs"]:
        if leg["label"] != "pacer":
            continue
        for inj in leg["injections"]:
            after = inj["after"]
            first = after[0]
            nxt_tick = next((a for a in after if a.get("reason") == "tick"), None)
            gaps.append(first["dt_s"])
            ticks.append(nxt_tick["dt_s"] if nxt_tick else None)
            print(f"{path.rsplit('/', 1)[-1][:38]:<38} {inj['lane']:<7} {inj['kind']:<5} first={first['dt_s']:.3f} ({first.get('reason')}) next tick={nxt_tick['dt_s'] if nxt_tick else None}")
print("n", len(gaps), "first-request range", min(gaps), max(gaps), "tick range", min(t for t in ticks if t), max(t for t in ticks if t))
