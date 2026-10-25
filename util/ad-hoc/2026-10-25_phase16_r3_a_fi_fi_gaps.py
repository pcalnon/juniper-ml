#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'fi/fi_gaps.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Per injection: leg, lane, kind, gap to the next request, and any watchdog fire the shim recorded (run 2 only).

Usage: fi_gaps.py <failure_injection.json> [...]
"""
import json
import sys

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    print("==", path.rsplit("/", 1)[-1], d.get("args"))
    for leg in d["legs"]:
        shim = leg.get("shim")
        print(f"  leg {leg['label']}  shim={'yes' if shim else 'no'}  shim-keys={sorted(shim.keys()) if isinstance(shim, dict) else type(shim).__name__}")
        for inj in leg["injections"]:
            t0 = inj["fail"]["t"]
            fires = inj.get("fires")
            nxt = inj.get("next") or (inj["after"][0] if inj.get("after") else None)
            gap = inj.get("gap_s", nxt["dt_s"] if nxt else None)
            extra = ""
            if fires is not None:
                rel = []
                for f in fires:
                    ft = f.get("t") if isinstance(f, dict) else f
                    rel.append(round(ft - t0, 2) if isinstance(ft, (int, float)) else f)
                extra = f" fires(rel s)={rel}"
                if nxt and rel and isinstance(rel[0], float):
                    extra += f" next-after-fire={round(nxt['t'] - (t0 + rel[0]), 2)}"
            keys = sorted(k for k in inj if k not in ("after",))
            print(f"    {inj['lane']:<8} {inj['kind']:<6} gap={gap}{extra}  keys={keys}")
