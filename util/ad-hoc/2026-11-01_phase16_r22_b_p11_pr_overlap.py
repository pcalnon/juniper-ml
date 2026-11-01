#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p11_pr_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: created -> _created.
"""Lane 16P-R22B p11: intersect each open PR's files (from open_prs.txt, "<n> <head> <created> <a,b,...>") with the
branch's paths (branch_paths.txt).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    with open(os.path.join(HERE, "branch_paths.txt"), encoding="utf-8") as fh:
        branch = {ln.strip() for ln in fh if ln.strip()}
    with open(os.path.join(HERE, "open_prs.txt"), encoding="utf-8") as fh:
        for ln in fh:
            num, head, _created, files = ln.rstrip("\n").split(" ", 3)
            fs = [f for f in files.split(",") if f]
            both = sorted(set(fs) & branch)
            print(f"#{num} ({head}): {len(fs)} files, {len(both)} shared with the branch {both}")


if __name__ == "__main__":
    main()
