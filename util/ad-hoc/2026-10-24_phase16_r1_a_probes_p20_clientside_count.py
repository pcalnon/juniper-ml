# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p20_clientside_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 20: count callbacks and clientside callbacks in each captured _dash-dependencies."""
import json
import sys
from pathlib import Path

for fn in sys.argv[1:]:
    d = json.loads(Path(fn).read_text())
    deps = d if isinstance(d, list) else d.get("dependencies") or d.get("data") or d
    cs = [x for x in deps if isinstance(x, dict) and x.get("clientside_function")]
    print(f"{Path(fn).name}: callbacks {len(deps)}; clientside {len(cs)}; running= {sum(1 for x in deps if isinstance(x, dict) and x.get('running'))}")
