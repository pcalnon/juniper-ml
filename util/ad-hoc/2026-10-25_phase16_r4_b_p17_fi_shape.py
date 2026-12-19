#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p17_fi_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 17: the shape of the two failure-injection JSONs in pacer-merged-live/ (read from the tar).

Prints top-level keys, and for list/dict values their lengths and the first element's keys, two levels down, so a
reader of the fire timings can be written against the real structure.
"""
import json
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
names = ["reports/e2e-canopy-2026-09-02/pacer-merged-live/2026-10-10_failure_injection.json",
         "reports/e2e-canopy-2026-09-02/pacer-merged-live/2026-10-10_failure_injection_run2_shim.json"]


def shape(v, depth=0, key="root"):
    pad = "  " * depth
    if isinstance(v, dict):
        print(f"{pad}{key}: dict[{len(v)}] keys={list(v)[:14]}")
        if depth < 3:
            for k in list(v)[:8]:
                shape(v[k], depth + 1, k)
    elif isinstance(v, list):
        print(f"{pad}{key}: list[{len(v)}]")
        if v and depth < 3:
            shape(v[0], depth + 1, key + "[0]")
    else:
        print(f"{pad}{key}: {type(v).__name__} = {str(v)[:80]}")


with tarfile.open(D / "freeze/reports_45f3.tar") as t:
    for n in names:
        print("====", n)
        shape(json.load(t.extractfile(n)))
