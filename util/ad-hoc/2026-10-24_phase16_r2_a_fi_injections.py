#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'fi_injections.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R2A: print every injection record of a failure-injection JSON, and per leg the request list around
each injection (to read the gap to the next request and to the next tick)."""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


d = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))
for leg in d["legs"]:
    print("=== leg", leg["label"], leg["base"], leg.get("served", {}).get("git_sha", "")[:8])
    for inj in leg["injections"]:
        print("  INJ", json.dumps(inj)[:1500])
    reqs = leg["requests"]
    print("  request[0] keys:", sorted(reqs[0].keys()))
