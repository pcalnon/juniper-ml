# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_parent_hunks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 18: for each hunk of a -U0 diff of the parent handoff, the new line range, the nearest heading
or bold label at or above it in the new file, and the first 100 characters of its first added line, so each hunk can
be matched to a named part in h1025's Changed list and the PR body draft's Files.

Usage: python3 p18_parent_hunks.py <u0 diff> <new file>
"""

import re
import sys
from pathlib import Path

new = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
LABEL = re.compile(r"^(#{1,4} .*|\s*- \*\*[^*]+\*\*|\*\*[A-Z][^*]{0,40}\*\*|\| *[A-Za-z0-9]|```)")
hunks = re.findall(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", Path(sys.argv[1]).read_text(encoding="utf-8"), re.M)
for start, count in hunks:
    s = int(start)
    c = int(count) if count != "" else 1
    k = s - 1
    label = ""
    while k >= 0:
        if LABEL.match(new[k]):
            label = new[k].strip()[:70]
            break
        k -= 1
    first = new[s - 1][:100] if c else "(deletion only)"
    print(f"+{s},{c}: under [{k + 1}] {label!r}\n        {first!r}")
