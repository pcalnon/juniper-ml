#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'blobcheck.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check files in a tree against a `git ls-tree -r` listing by computing git blob ids locally.

Usage: blobcheck.py <tree_root> <ls_tree_listing>
"""
import hashlib
import sys
from pathlib import Path


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    root = Path(sys.argv[1])
    ok = True
    for line in Path(sys.argv[2]).read_text().splitlines():
        meta, path = line.split("\t", 1)
        _mode, _typ, oid = meta.split()
        p = root / path
        if not p.exists():
            print("MISSING", path)
            ok = False
            continue
        got = blob_id(p.read_bytes())
        same = got == oid
        ok &= same
        print("MATCH  " if same else "DIFFER ", oid[:12], got[:12], path)
    print("ALL MATCH" if ok else "NOT ALL MATCH")


if __name__ == "__main__":
    main()
