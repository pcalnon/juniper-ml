# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p08_injection_dump.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 08: dump the structure of one injection record from the failure-injection JSONs."""
import json
import sys
from pathlib import Path

d = json.loads(Path(sys.argv[1]).read_text())
for leg in d["legs"]:
    print("=====", leg["label"], leg["served"]["git_sha"][:8], "keys", list(leg.keys()))
    for k, v in leg.items():
        if k != "injections":
            print(f"  {k}: {json.dumps(v)[:400]}")
    for inj in leg["injections"][:1]:
        for k, v in inj.items():
            print(f"    inj.{k}: {json.dumps(v)[:700]}")
    print("  n injections", len(leg["injections"]))
