# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-B (adversarial: what the port adds, and how it fits main) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probe_fi_bounds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-B probe: print max_rtt_ms_before (and the implied stale bound max(30000, 3*maxRtt) capped at
120000) for each merge injection, plus the shim's lane_changes/fires for run 2."""
import json
import sys

for p in sys.argv[1:]:
    print("=" * 20, p.rsplit("/", 1)[-1])
    with open(p) as f:
        d = json.load(f)
    for leg in d["legs"]:
        for i, r in enumerate(leg.get("injections", [])):
            mr = r.get("max_rtt_ms_before")
            bound = None
            if isinstance(mr, dict):
                key = "metrics-store-request" if r["lane"] == "metrics" else "status-bar-request"
                v = mr.get(key)
                if isinstance(v, (int, float)):
                    bound = min(120000.0, max(30000.0, 3 * v))
            print(f"{leg['label']}[{i}] {r['lane']}/{r['kind']} gap={r['gap_s']} max_rtt_before={mr} bound_ms={bound}")
            if "lane_changes" in r or "fires_s" in r:
                print(f"     lane_changes={json.dumps(r.get('lane_changes'))[:300]} fires_s={r.get('fires_s')}")
            print(f"     why={str(r.get('why'))[:300]}")
