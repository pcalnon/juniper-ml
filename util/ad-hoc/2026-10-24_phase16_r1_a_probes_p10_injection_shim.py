# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p10_injection_shim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 10: the run-2 shim records around each parent injection (lane changes and fires),
and the route-delay / failure-arrival fields if the injector recorded them."""
import json
import sys
from pathlib import Path

d = json.loads(Path(sys.argv[1]).read_text())
for leg in d["legs"]:
    print("=====", leg["label"])
    print("  leg keys:", list(leg.keys()))
    for inj in leg["injections"]:
        print(f"  {inj['lane']} {inj['kind']} gap {inj['gap_s']} fires {inj.get('fires_s')} keys {list(inj.keys())}")
        for ch in inj.get("lane_changes", []):
            if -1 <= ch["dt_s"] <= inj["gap_s"] + 1:
                print(f"      lane dt {ch['dt_s']:8.3f} {ch['before']} -> {ch['after']} [{ch['actions']}]")
        for k in inj:
            if k not in ("lane", "kind", "max_rtt_ms_before", "fail", "after", "gap_s", "next", "verdict", "why", "fires_s", "lane_changes"):
                print("     ", k, json.dumps(inj[k])[:300])
