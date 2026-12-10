#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'dpk_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read the markers of pre-commit-hooks v6.0.0's detect_private_key.py from pre-commit's cache (read-only, by parsing
its BLACKLIST with ast, so this file holds no marker), and report how many files under the given roots hold any marker
whole. Prints counts and file names only, never a marker.

    python3 dpk_scan.py <cached detect_private_key.py> <root> [<root> ...]
"""
import ast
import sys
from pathlib import Path

hook = Path(sys.argv[1]).read_text(encoding="utf-8")
markers = []
for node in ast.walk(ast.parse(hook)):
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
        markers = [ast.literal_eval(e) for e in node.value.elts]
print("markers read:", len(markers), "all bytes:", all(isinstance(m, bytes) for m in markers))
n_files = hits = 0
for root in sys.argv[2:]:
    for f in sorted(Path(root).rglob("*")):
        if not f.is_file():
            continue
        n_files += 1
        data = f.read_bytes()
        found = [i for i, m in enumerate(markers) if m in data]
        if found:
            hits += 1
            print("WHOLE MARKER in", f, "marker indexes", found)
print(f"files scanned {n_files}; with a whole marker {hits}")
