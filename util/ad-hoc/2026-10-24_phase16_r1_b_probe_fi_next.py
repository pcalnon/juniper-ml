# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-B (adversarial: what the port adds, and how it fits main) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probe_fi_next.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-B probe: for each merge injection, print the 'fail', 'next' and 'after' records, and derive the gap
from the failure to the first later request whose reason is 'tick' (from the leg's request list)."""
import json
import sys

for p in sys.argv[1:]:
    print("=" * 20, p.rsplit("/", 1)[-1])
    with open(p) as f:
        d = json.load(f)
    for leg in d["legs"]:
        reqs = leg.get("requests", [])
        if reqs:
            print(f"-- leg {leg['label']}: request keys {sorted(reqs[0].keys())}")
        for i, r in enumerate(leg.get("injections", [])):
            fail = r.get("fail")
            nxt = r.get("next")
            after = r.get("after")
            print(f"   [{i}] {r['lane']}/{r['kind']} gap={r['gap_s']}")
            print(f"       fail={json.dumps(fail)[:300]}")
            print(f"       next={json.dumps(nxt)[:300]}")
            if isinstance(after, list):
                print(f"       after[{len(after)}]: " + json.dumps(after[:4])[:600])
            else:
                print(f"       after={json.dumps(after)[:400]}")
