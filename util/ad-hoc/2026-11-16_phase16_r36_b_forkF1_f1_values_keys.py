#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF1/f1_values_keys.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 of Lane 16P-R36B: list the keys whose values differ between pairs of values files (JSON objects), and
their files' modification times.  Prints key names, value lengths and times only, never a value.

Usage: f1_values_keys.py <a.json> <b.json> [<c.json> ...]   (compares a with each later file)
"""
import json
import os
import sys
import time


def main():
    files = sys.argv[1:]
    data = []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            data.append(json.load(fh))
        mt = time.strftime("%H:%M:%SZ", time.gmtime(os.stat(f).st_mtime))
        print(f"{os.path.basename(f)}: {len(data[-1])} keys, mtime {mt}")
    base = data[0]
    for f, d in zip(files[1:], data[1:]):
        diff = sorted(k for k in set(base) | set(d) if base.get(k) != d.get(k))
        print(f"{os.path.basename(files[0])} vs {os.path.basename(f)}: {len(diff)} differ: {', '.join(diff)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
