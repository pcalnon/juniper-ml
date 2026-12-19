#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q23_replay_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: compare the replayed eight files (under the replay directory) with the
freeze's blobs (extracted into ext dir by `git archive bec1f529 <paths>`), byte for byte.
Usage: q23_replay_cmp.py <replay dir> <bec extract dir> <path> [...]
"""
import sys
from pathlib import Path


def main():
    rep = Path(sys.argv[1])
    ext = Path(sys.argv[2])
    same = 0
    for p in sys.argv[3:]:
        a = (rep / p).read_bytes()
        b = (ext / p).read_bytes()
        ok = a == b
        same += ok
        print(f"{'SAME' if ok else 'DIFF'} {p}")
    print(f"{same} of {len(sys.argv) - 3} identical")


if __name__ == "__main__":
    main()
