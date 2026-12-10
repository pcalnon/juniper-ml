# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-B (adversarial: what the port adds, and how it fits main) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probe_fi_structure.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-B probe: print the structure of the failure-injection JSON files (keys, types, sizes)."""
import json
import sys


def walk(obj, path="", depth=0, maxdepth=4):
    if depth > maxdepth:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            desc = type(v).__name__
            if isinstance(v, (list, dict)):
                desc += f"[{len(v)}]"
            else:
                s = repr(v)
                desc += " " + (s[:80] + "..." if len(s) > 80 else s)
            print("  " * depth + f"{path}.{k}: {desc}")
            if isinstance(v, (dict, list)):
                walk(v, f"{path}.{k}", depth + 1, maxdepth)
    elif isinstance(obj, list):
        if obj:
            print("  " * depth + f"{path}[0] of {len(obj)}:")
            walk(obj[0], f"{path}[0]", depth + 1, maxdepth)


for p in sys.argv[1:]:
    print("=" * 30, p)
    with open(p) as f:
        d = json.load(f)
    walk(d, maxdepth=int(3))
