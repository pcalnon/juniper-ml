#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'catbatch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15B helper: split a `git cat-file --batch` dump into {oid: bytes}, and map paths to blobs.

Used by the other probes in this directory; writes nothing.
"""

from pathlib import Path


def read_batch(path):
    data = Path(path).read_bytes()
    out = {}
    i = 0
    while i < len(data):
        nl = data.index(b"\n", i)
        header = data[i:nl].decode()
        parts = header.split()
        if len(parts) == 2 and parts[1] == "missing":
            i = nl + 1
            continue
        oid, _typ, size = parts[0], parts[1], int(parts[2])
        out[oid] = data[nl + 1 : nl + 1 + size]
        i = nl + 1 + size + 1
    return out


def read_lstree(path):
    """`git ls-tree -r --format='%(objectmode) %(objecttype) %(objectname) %(path)'` -> {path: (mode, oid)}."""
    out = {}
    for line in Path(path).read_text().splitlines():
        if not line:
            continue
        mode, _typ, oid, p = line.split(" ", 3)
        out[p] = (mode, oid)
    return out
