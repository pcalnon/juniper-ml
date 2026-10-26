#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_split_batch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 10: split a `git cat-file --batch` output into files named by an id -> path map, under an
output directory (basename only), checking each blob's id.

usage: p10_split_batch.py <batch output> <id map: "sha path" lines> <out dir>
"""

import hashlib
import sys
from pathlib import Path


def main():
    data = Path(sys.argv[1]).read_bytes()
    names = {}
    for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
        sha, path = line.split(" ", 1)
        names[sha] = path
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    i = n = bad = 0
    while i < len(data):
        nl = data.index(b"\n", i)
        sha, kind, size = data[i:nl].decode().split()
        size = int(size)
        body = data[nl + 1:nl + 1 + size]
        i = nl + 1 + size + 1
        if hashlib.sha1(b"blob %d\0" % len(body) + body).hexdigest() != sha or kind != "blob":
            bad += 1
        (out / Path(names[sha]).name).write_bytes(body)
        n += 1
    print(f"wrote {n} files to {out}; id mismatches {bad}")


if __name__ == "__main__":
    sys.exit(main())
