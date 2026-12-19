#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_blob_table.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): tabulate the blobs of the landing's and step 2's scripts across commits.

Reads the ``lstree_*.txt`` files (``git ls-tree <rev> -- <paths>`` output) beside this script and prints
one row per path with the first 8 hex of its blob at each commit, ``-`` where absent.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ["f694", "187e", "57ab", "9645", "eeb5", "main"]


def load(tag):
    p = HERE / f"lstree_{tag}.txt"
    out = {}
    for line in p.read_text().splitlines():
        meta, path = line.split("\t", 1)
        _mode, _typ, sha = meta.split()
        out[path] = sha[:8]
    return out


tables = {t: load(t) for t in ORDER}
paths = sorted(set().union(*[set(v) for v in tables.values()]))
print("path".ljust(58) + " ".join(t.ljust(8) for t in ORDER))
for p in paths:
    print(p.ljust(58) + " ".join(tables[t].get(p, "-").ljust(8) for t in ORDER))
