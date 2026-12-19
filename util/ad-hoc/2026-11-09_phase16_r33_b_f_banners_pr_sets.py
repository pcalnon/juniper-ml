#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_banners/pr_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R33B (banners fork) probe: the PR numbers in open-PR stdout listings ('#NNNN branch: N path(s)' lines), and
the differences between consecutive listings.

Usage: python3 pr_sets.py <listing> [<listing> ...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


prev = None
for p in sys.argv[1:]:
    nums = set(int(m) for m in re.findall(r"^#(\d+) ", _p16_read(p, encoding="utf-8"), re.M))
    tail = _p16_read(p, encoding="utf-8").strip().splitlines()[-1]
    print(p.split("/")[-1], len(nums), "|", tail[:120])
    if prev is not None:
        print("   added", sorted(nums - prev), "removed", sorted(prev - nums))
    prev = nums
