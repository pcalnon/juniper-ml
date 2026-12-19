# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'marker_scan_mine.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: read detect_private_key.py's marker list from pre-commit's cached copy (by ast, at run time, so this
file holds no marker), and report how many of the given files hold any marker whole. Prints counts and file names
only, never a marker. Usage: python3 -B marker_scan_mine.py <detect_private_key.py> <root> <path list>
"""

import ast
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8")
markers = None
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
        markers = [ast.literal_eval(e) for e in node.value.elts]
print(f"markers read: {len(markers) if markers else 0}")
root = Path(sys.argv[2])
paths = [p for p in Path(sys.argv[3]).read_text(encoding="utf-8").splitlines() if p]
hits = []
for p in paths:
    data = (root / p).read_bytes()
    if any(m in data for m in markers):
        hits.append(p)
print(f"files scanned {len(paths)}; holding a marker whole: {len(hits)} {hits}")
