#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q22_banners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: for each round handoff the branch adds (names from a saved list), read its
bec1f529 blob through `git cat-file --batch` input prepared beforehand (a file of `bec1f529:<path>`
lines piped in by the caller), and report whether a `> **SUPERSEDED**` banner sits in its first 6
lines, and whether its title says "ruled" without "in part" anywhere in the title line.
Usage: git cat-file --batch < q22_in.txt > q22_batch.bin; q22_banners.py q22_batch.bin
"""
import sys
from pathlib import Path


def main():
    data = Path(sys.argv[1]).read_bytes()
    pos = 0
    while pos < len(data):
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode()
        parts = header.split()
        size = int(parts[2])
        body = data[nl + 1: nl + 1 + size].decode("utf-8")
        pos = nl + 1 + size + 1
        lines = body.split("\n")
        banner = any(l.startswith("> **SUPERSEDED**") for l in lines[:6])
        title = lines[0]
        ruled = "ruled" in title and "in part" not in title
        print(f"{parts[0][:8]} banner={banner} title_ruled_unqualified={ruled} | {title[:150]}")


if __name__ == "__main__":
    main()
