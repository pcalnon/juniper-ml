#!/usr/bin/env python3
# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20B (adversarial on round 19's changes, and on what the trio's stop and main's move make of the artifact: the f039 relaunch's bar, revert with apply, the census's screenshots and TMPDIR, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_email_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20B probe p07: count email-shaped strings per file in this lane's scratch.

Usage: p07_email_scan.py DIR
Prints each file holding an email-shaped string with its count, and the domain of each
match only (never the local part), so no address is printed.
"""
import os
import re
import sys

RX = re.compile(rb"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")


def main():
    root = sys.argv[1]
    total = 0
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            path = os.path.join(dirpath, name)
            try:
                with open(path, "rb") as fh:
                    data = fh.read()
            except OSError:
                continue
            doms = [m.group(1).decode(errors="replace") for m in RX.finditer(data)]
            if doms:
                total += len(doms)
                print(f"{os.path.relpath(path, root)}: {len(doms)} ({sorted(set(doms))})")
    print(f"TOTAL email-shaped strings: {total}")


if __name__ == "__main__":
    main()
