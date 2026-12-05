#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p01_blob_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare files under a root with a `git ls-tree -r` listing by git blob id, and optionally byte for byte with a second tree.

Usage: p01_blob_compare.py LSTREE ROOT [OTHER_ROOT]
"""
import hashlib
import sys
from pathlib import Path


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    lstree, root = Path(sys.argv[1]), Path(sys.argv[2])
    other = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    bad = 0
    for line in lstree.read_text().splitlines():
        meta, path = line.split("\t", 1)
        want = meta.split()[2]
        data = (root / path).read_bytes()
        got = blob_id(data)
        ok = got == want
        extra = ""
        if other is not None:
            odata = (other / path).read_bytes()
            extra = f" bytes-equal={odata == data} len={len(data)}/{len(odata)}"
        print(f"{'OK ' if ok else 'BAD'} {got[:12]} want {want[:12]} {path}{extra}")
        bad += not ok
    print(f"mismatches={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
