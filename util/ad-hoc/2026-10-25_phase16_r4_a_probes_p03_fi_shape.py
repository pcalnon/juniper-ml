# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p03_fi_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p03: print the shape of the two failure-injection JSONs (keys, nesting, list lengths), so the
gap and fire readings in p04 are written against the real structure, not a guess."""
import json
from pathlib import Path

EV = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A/evidence/reports/e2e-canopy-2026-09-02/pacer-merged-live")


def shape(x, depth=0, key="root", maxdepth=5):
    pad = "  " * depth
    if isinstance(x, dict):
        print(f"{pad}{key}: dict[{len(x)}] keys={list(x)[:25]}")
        if depth < maxdepth:
            for k, v in list(x.items())[:25]:
                if isinstance(v, (dict, list)):
                    shape(v, depth + 1, k, maxdepth)
    elif isinstance(x, list):
        kinds = sorted({type(e).__name__ for e in x})
        print(f"{pad}{key}: list[{len(x)}] of {kinds}")
        if x and isinstance(x[0], (dict, list)) and depth < maxdepth:
            shape(x[0], depth + 1, key + "[0]", maxdepth)


for name in ["2026-10-10_failure_injection.json", "2026-10-10_failure_injection_run2_shim.json"]:
    print("=====", name)
    shape(json.loads((EV / name).read_text(encoding="utf-8")))
