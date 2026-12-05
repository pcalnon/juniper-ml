#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p14_archived_vs_scratch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p14: diff an archived lane probe (extracted from the freeze) against the lane's scratch original,
skipping the archive header lines (leading '# ' lines before the original's first line). Prints a unified diff."""

import difflib
import sys
from pathlib import Path


def main():
    arch = Path(sys.argv[1]).read_text(errors="replace").splitlines()
    orig = Path(sys.argv[2]).read_text(errors="replace").splitlines()
    # drop archive header: lines starting with '# Archived', '# Its own probe', '# Paths and ports', '# Edited', '# Rewritten'
    i = 0
    while i < len(arch) and arch[i].startswith(("# Archived", "# Its own probe", "# Paths and ports", "# Edited", "# Rewritten")):
        i += 1
    body = arch[i:]
    d = list(difflib.unified_diff(orig, body, "scratch", "archived", lineterm="", n=0))
    print(f"header lines: {i}; diff lines: {len(d)}")
    for ln in d:
        print(ln[:160])


if __name__ == "__main__":
    main()
