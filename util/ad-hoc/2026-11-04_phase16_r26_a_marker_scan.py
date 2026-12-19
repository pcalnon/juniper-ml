# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: read detect-private-key's BLACKLIST from a cached pre-commit-hooks copy (read-only, parsed, never
imported) and report which of the given files hold any of its markers whole. The markers are never printed or written.

Usage: python3 marker_scan.py <detect_private_key.py> <root> <list of paths>
"""

import ast
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8")
markers = []
for node in ast.parse(src).body:
    if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "BLACKLIST" for t in node.targets):
        markers = list(ast.literal_eval(node.value))
root = Path(sys.argv[2])
paths = [p for p in Path(sys.argv[3]).read_text(encoding="utf-8").split("\n") if p]
hits = 0
for p in paths:
    f = root / p
    if not f.is_file():
        print(f"missing: {p}")
        continue
    data = f.read_bytes()
    found = [i for i, m in enumerate(markers) if m in data]
    if found:
        hits += 1
        print(f"HOLDS marker(s) #{found}: {p}")
print(f"{len(markers)} markers; {len(paths)} files scanned; {hits} with a whole marker")
