#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_banners/banner_vs_before.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R33B (banners fork) probe: does the frozen handoff equal its kept pre-banner copy with only a banner block
(lines starting '> ') and one blank line inserted after line 2? Prints the banner's line span, the widths over 118,
lines (banner) starting with a digit followed by ')' or '.', and whether a blank line precedes **Written**.

Usage: python3 banner_vs_before.py <frozen.md> <before.md>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


fz = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
bf = _p16_read(sys.argv[2], encoding="utf-8").split("\n")
i = 2
while i < len(fz) and fz[i].startswith(">"):
    i += 1
banner = fz[2:i]
rest = fz[:2] + fz[i + 1:] if i < len(fz) and fz[i] == "" else None
print("banner lines", f":3-:{i}", len(banner))
print("line after banner blank:", i < len(fz) and fz[i] == "")
print("frozen minus banner == before:", rest == bf)
if rest != bf:
    for k, (a, b) in enumerate(zip(rest or [], bf), 1):
        if a != b:
            print("first diff at before-line", k)
            break
    print("lengths", len(rest or []), len(bf))
over = [(k + 3, len(s)) for k, s in enumerate(banner) if len(s) > 118]
print("banner lines over 118:", over)
num = [(k + 3, s[:20]) for k, s in enumerate(banner) if re.match(r"^>\s*\d+[.)](\s|$)", s)]
print("banner lines starting with a list-like number:", num)
print("Written preceded by blank:", any(fz[k].startswith("**Written**") and fz[k - 1] == "" for k in range(1, len(fz))))
