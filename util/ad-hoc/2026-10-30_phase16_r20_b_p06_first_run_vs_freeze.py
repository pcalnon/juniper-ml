#!/usr/bin/env python3
# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20B (adversarial on round 19's changes, and on what the trio's stop and main's move make of the artifact: the f039 relaunch's bar, revert with apply, the census's screenshots and TMPDIR, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_first_run_vs_freeze.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20B probe p06: round 19's moved-aside first-run archive files against the freeze.

Usage: p06_first_run_vs_freeze.py LS_TREE_LISTING FIRST_RUN_DIR
Computes each first-run file's git blob id (sha1 of "blob <len>\\0" + bytes, no git) and
compares it with the blob the freeze lists at util/ad-hoc/<same name>. Prints counts and any
mismatch. Also counts the freeze's archived probes by family (182 of 2026-10-10, the rest
Phase 16's lane probes, by name pattern).
"""
import hashlib
import os
import re
import sys


def blob_id(path):
    with open(path, "rb") as fh:
        data = fh.read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    listing, first_dir = sys.argv[1], sys.argv[2]
    tree = {}
    with open(listing, encoding="utf-8") as fh:
        for line in fh:
            oid, path = line.rstrip("\n").split(" ", 1)
            tree[path] = oid
    same = diff = missing = 0
    for name in sorted(os.listdir(first_dir)):
        key = "util/ad-hoc/" + name
        if key not in tree:
            missing += 1
            print("MISSING in freeze:", name)
        elif tree[key] == blob_id(os.path.join(first_dir, name)):
            same += 1
        else:
            diff += 1
            print("DIFFERS:", name)
    print(f"first-run files: same={same} differ={diff} missing={missing}")
    p10 = sum(1 for p in tree if re.match(r"util/ad-hoc/2026-10-10_phase12_r[0-9]+_.*\.py$", p))
    p16 = sum(1 for p in tree if re.match(r"util/ad-hoc/2026-10-2[4-9]_phase16_r[0-9]+_[ab]_.*\.py$", p))
    p16o = sum(1 for p in tree if re.match(r"util/ad-hoc/2026-10-2[4-9]_phase16_r[0-9]+_o_.*\.py$", p))
    print(f"archived lane probes: 2026-10-10 {p10}, Phase 16 lanes a/b {p16}, Phase 16 lane o {p16o}")


if __name__ == "__main__":
    main()
