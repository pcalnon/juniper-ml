#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'fi/fi_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Print the structure of a failure-injection JSON: top keys, per-leg keys, an injection, a request, shim keys."""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


d = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))  # noqa: SIM115 - scratch reader
print("top:", sorted(d.keys()))
for leg in d["legs"]:
    print("leg", leg.get("label"), leg.get("base"), "keys:", sorted(leg.keys()))
    print("  injections:", len(leg["injections"]))
    for inj in leg["injections"][:2]:
        print("   ", json.dumps(inj)[:600])
    print("  request keys:", sorted(leg["requests"][0].keys()))
    print("  request[0]:", json.dumps(leg["requests"][0])[:400])
    for k in leg:
        if k not in ("injections", "requests") and isinstance(leg[k], (list, dict)):
            v = leg[k]
            print("  other", k, type(v).__name__, len(v), json.dumps(v)[:300])
