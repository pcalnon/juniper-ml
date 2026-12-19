#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p18_fi_fires.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 18: the parent's metrics-store network-abort gaps, and the watchdog fires before them.

Reads both failure-injection JSONs from the reports tar. For every injection on the parent leg (label != pacer)
prints its kind, lane, and every numeric or list field, so the gap (failure -> next request) and any recorded fire
times can be read directly; then, for aborts on the metrics store, prints gap - last fire before the next request.
"""
import json
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
names = {"run1": "reports/e2e-canopy-2026-09-02/pacer-merged-live/2026-10-10_failure_injection.json",
         "run2": "reports/e2e-canopy-2026-09-02/pacer-merged-live/2026-10-10_failure_injection_run2_shim.json"}
with tarfile.open(D / "freeze/reports_45f3.tar") as t:
    for run, n in names.items():
        doc = json.load(t.extractfile(n))
        for leg in doc["legs"]:
            if leg["label"] == "pacer":
                continue
            print(f"==== {run} leg={leg['label']} injections={len(leg['injections'])}")
            for k, inj in enumerate(leg["injections"]):
                keys = list(inj)
                print(f"  [{k}] keys={keys}")
                for key in keys:
                    v = inj[key]
                    if isinstance(v, (int, float, str, bool)) or v is None:
                        print(f"      {key} = {v}")
                    elif isinstance(v, list):
                        print(f"      {key} = list[{len(v)}] {str(v)[:240]}")
                    elif isinstance(v, dict):
                        print(f"      {key} = dict {str(v)[:240]}")
