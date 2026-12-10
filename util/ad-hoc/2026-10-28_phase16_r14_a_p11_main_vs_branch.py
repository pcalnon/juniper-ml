#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_main_vs_branch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p11: do main's paths since f694a450 (git diff --name-only f694a450 origin/main, saved) intersect the
branch's 799 (git diff --name-only f694a450 c5bb0300, saved), and do main's paths between c77b7be5 and a9a2db52 (the
two commits since round 13's launch) intersect them? Also prints the PR numbers in main's commit subjects since
c77b7be5 (saved git log)."""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def lines(name):
    return {ln.strip() for ln in (HERE / name).read_text(encoding="utf-8").splitlines() if ln.strip()}


def main():
    branch = lines("paths_f694_c5bb.txt")
    main_all = lines("main_paths_since_f694.txt")
    since = lines("main_paths_c77b_a9a2.txt")
    print(f"branch {len(branch)}; main since f694a450 {len(main_all)}; shared {sorted(branch & main_all)}")
    print(f"main c77b7be5..a9a2db52 {len(since)}; shared with branch {sorted(branch & since)}")
    for ln in (HERE / "main_since_c77b.txt").read_text(encoding="utf-8").splitlines():
        print(ln.split(" ", 1)[0], re.findall(r"\(#(\d+)\)\s*$", ln))


if __name__ == "__main__":
    main()
