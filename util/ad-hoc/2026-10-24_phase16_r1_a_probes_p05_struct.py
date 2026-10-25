# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p05_struct.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 05: print the structure of a JSON evidence file (keys, sizes, short scalars)."""
import json
import sys
from pathlib import Path


def show(o, pre="", depth=0, maxdepth=4):
    if isinstance(o, dict):
        for k, v in o.items():
            s = json.dumps(v)
            if isinstance(v, (dict, list)) and len(s) > 240:
                print(f"{pre}{k}: <{type(v).__name__} len {len(v)}>")
                if depth < maxdepth:
                    if isinstance(v, dict):
                        show(v, pre + "  ", depth + 1, maxdepth)
                    elif v and isinstance(v[0], (dict, list)):
                        print(f"{pre}  [0]: {json.dumps(v[0])[:300]}")
                        if len(v) > 1:
                            print(f"{pre}  [-1]: {json.dumps(v[-1])[:300]}")
                    else:
                        print(f"{pre}  {s[:240]}")
            else:
                print(f"{pre}{k}: {s[:300]}")
    elif isinstance(o, list):
        print(f"{pre}<list len {len(o)}>")
        for i, v in enumerate(o[:3]):
            print(f"{pre}[{i}]")
            show(v, pre + "  ", depth + 1, maxdepth)


d = json.loads(Path(sys.argv[1]).read_text())
md = int(sys.argv[2]) if len(sys.argv) > 2 else 4
show(d, maxdepth=md)
