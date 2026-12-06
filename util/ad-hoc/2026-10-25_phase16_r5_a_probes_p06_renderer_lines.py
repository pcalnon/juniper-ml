#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p06_renderer_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check dash's dash_renderer.dev.js against its wheel RECORD, then print numbered line ranges.

Usage: p06_renderer_lines.py SITE_PACKAGES DIST_INFO RANGE [RANGE ...]   (RANGE = a-b)
"""
import base64
import csv
import hashlib
import sys
from pathlib import Path

REL = "dash/dash-renderer/build/dash_renderer.dev.js"


def main():
    sp, di = Path(sys.argv[1]), Path(sys.argv[2])
    data = (sp / REL).read_bytes()
    digest = "sha256=" + base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
    want = None
    with open(di / "RECORD", newline="") as fh:
        for row in csv.reader(fh):
            if row and row[0] == REL:
                want = row[1]
    print(f"RECORD {want}\nfile   {digest}\nmatch  {want == digest}  bytes={len(data)}")
    lines = data.decode("utf-8").splitlines()
    print(f"lines={len(lines)}")
    for rng in sys.argv[3:]:
        a, b = (int(x) for x in rng.split("-"))
        print(f"\n---- {a}-{b}")
        for n in range(a, b + 1):
            print(f"{n:5}: {lines[n - 1][:200]}")


if __name__ == "__main__":
    main()
