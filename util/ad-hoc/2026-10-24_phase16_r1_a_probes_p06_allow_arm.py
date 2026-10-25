# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p06_allow_arm.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed, 1 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-A probe 06: re-derive the allow-arm drive's figures from 2026-10-10_allow_arm_latency_drive.json.

Figures checked: 35.0 s first enabled; 54 of 84 samples; 10.5 s deny; BAR 3.3 s; 0 of 85 parent; status-bar round
trips 4.5-29.5 s (7) and 4.6-54.6 s (65); second status-bar request 30.6 s and 29.9 s after the first; 31.7 s gap
between bar and button; 192 and 212 epochs in 89.8 s.
"""
import json
import sys
from pathlib import Path

d = json.loads(Path(sys.argv[1]).read_text())
for leg in d["legs"]:
    print("=====", leg["label"], leg["base"], leg["served"])
    for k, v in leg.items():
        s = json.dumps(v)
        print(f"  {k}: {type(v).__name__} len {len(v) if hasattr(v, '__len__') else ''} :: {s[:600]}")
