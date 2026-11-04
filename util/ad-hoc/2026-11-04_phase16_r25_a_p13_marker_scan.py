#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 13: read detect-private-key's marker list from pre-commit's cached pre-commit-hooks v6.0.0
(read-only, parsed with ast so this file never holds a marker whole), and report whether any of the given blobs
holds one whole, and how many hold an email-address shape (count only; no address is printed).
Usage: python3 p13_marker_scan.py <hook .py> <ls-tree.txt> <batch.bin>"""
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from p08_probe_counts import blobs  # noqa: E402

tree = ast.parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
markers = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "BLACKLIST" for t in node.targets):
        markers = [elt.value for elt in node.value.elts]
print(f"{len(markers)} markers read from the cached hook")
files = blobs(sys.argv[2], sys.argv[3])
EMAIL = re.compile(rb"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")
hits = 0
for path, body in sorted(files.items()):
    found = [i for i, m in enumerate(markers) if m in body]
    if found:
        hits += 1
        print(f"WHOLE MARKER in {path}: marker indexes {found}")
    em = [m for m in EMAIL.findall(body) if not m.lower().split(b"@")[0].endswith(b"noreply")]
    if em:
        print(f"email-address shapes in {path}: {len(em)}")
print(f"{len(files)} files scanned; {hits} with a whole marker")
