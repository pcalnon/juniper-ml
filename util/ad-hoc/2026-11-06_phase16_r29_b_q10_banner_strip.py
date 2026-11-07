#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q10_banner_strip.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare a bannered handoff (argv[1]) with its writer's copy (argv[2]): remove the first block of lines starting
with '> ' that follows the title, and the blank line after it, then report whether the rest equals the writer's copy
byte for byte. Also print the banner's line count, its longest line and its lines' lengths."""
import sys
from pathlib import Path

a = Path(sys.argv[1]).read_text()
b = Path(sys.argv[2]).read_text()
la = a.split("\n")
start = next(i for i, ln in enumerate(la) if ln.startswith("> "))
end = start
while end < len(la) and la[end].startswith(">"):
    end += 1
banner = la[start:end]
rest = la[:start] + la[end + 1:] if end < len(la) and la[end] == "" else la[:start] + la[end:]
print("banner lines", start + 1, "to", end, "count", len(banner), "max len", max(len(x) for x in banner))
print("lens", [len(x) for x in banner])
print("rest == writer's copy:", "\n".join(rest) == b)
if "\n".join(rest) != b:
    import difflib
    for d in list(difflib.unified_diff(b.split("\n"), rest, lineterm="", n=0))[:20]:
        print("   ", d[:160])
