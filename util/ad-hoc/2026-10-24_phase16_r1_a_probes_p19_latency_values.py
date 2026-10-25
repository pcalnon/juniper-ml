# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p19_latency_values.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed, 1 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-A probe 19: every latency-display value recorded in the 2026-10-10 evidence JSONs (the "4-8 ms, green"
claim), searching recursively for strings matching 'Latency: Nms'."""
import re
import sys
from pathlib import Path

PAT = re.compile(r"Latency: (\d+)ms")
for fn in sys.argv[1:]:
    txt = Path(fn).read_text()
    vals = [int(v) for v in PAT.findall(txt)]
    if vals:
        print(f"{Path(fn).name}: n {len(vals)} min {min(vals)} max {max(vals)} distinct {sorted(set(vals))}")
    else:
        print(f"{Path(fn).name}: none")
