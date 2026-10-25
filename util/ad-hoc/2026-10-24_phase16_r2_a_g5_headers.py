#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A: parse a `git cat-file --batch` output of the 70 rewritten probes and count their header forms
("unmodified" / "modified 2026-10-10 only for CodeQL"), and which carry the rewrite's marked import line."""
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
paths = (d / "g5_paths.txt").read_text(encoding="utf-8").split()
data = (d / "g5_blobs_486.bin").read_bytes()
pos, blobs = 0, []
while pos < len(data):
    nl = data.index(b"\n", pos)
    header = data[pos:nl].decode()
    sha, typ, size = header.split()
    size = int(size)
    blobs.append(data[nl + 1: nl + 1 + size].decode("utf-8"))
    pos = nl + 1 + size + 1
assert len(blobs) == len(paths), (len(blobs), len(paths))
forms = Counter()
nomark = []
for p, t in zip(paths, blobs):
    head = t[:3000]
    if "the lane's file, unmodified" in head:
        f = "unmodified"
    elif "only for CodeQL" in head:
        f = "CodeQL"
    else:
        f = "other"
    marked = "# added by 2026-10-24_phase16_home_path_literal_rewrite.py" in t
    forms[(f, marked)] += 1
    if not marked:
        nomark.append((f, p.split("/")[-1]))
print(forms)
print("no in-file mark:", len(nomark), Counter(f for f, _ in nomark))
