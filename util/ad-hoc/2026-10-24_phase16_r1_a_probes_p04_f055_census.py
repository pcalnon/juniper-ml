# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p04_f055_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 04: F-CANOPY-055 census transcripts: verdicts, counts, and which bar fields changed."""
import json
import sys
import collections
from pathlib import Path

EV = Path(sys.argv[1])
for f in ["2026-10-10_status_bar_apply_census_merge_25c5c887.json", "2026-10-10_status_bar_apply_census_parent_4f69524b.json"]:
    d = json.loads((EV / f).read_text())
    b = d["baseline"]
    print("=====", f)
    print(" verdict", b["verdict"], "wire", b["wire"], "renderer", b["renderer"])
    print(" latency_display_changes", b["latency_display_changes"], "dom_bar", b["dom_bar"])
    sc = b["store_changes"]
    print(" store_changes", len(sc))
    for s in sc[:4]:
        print("   ", json.dumps(s)[:400])
    c = collections.Counter()
    for s in sc:
        if isinstance(s, dict):
            for k, v in s.items():
                c[k] += 1
        elif isinstance(s, list):
            c["list:" + str(len(s))] += 1
    print(" keys", dict(c))
    print(" elapsed", b["elapsed_s"], "executed/elapsed period", round(b["elapsed_s"] / max(1, b["renderer"]["executed_entries"]), 2), "150/exec", round(150 / max(1, b["renderer"]["executed_entries"]), 2))
