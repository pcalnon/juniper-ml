#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p13_own_scratch_email_shapes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 13: which files in this lane's scratch hold an email-shaped string or a home-path literal?

Prints file names and counts only, never a match, so Housekeeping can say which downloads to keep out of any archive.
"""

import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
HOME = "/home/" + "pcalnon"
for f in sorted(p for p in ROOT.rglob("*") if p.is_file()):
    text = f.read_text(encoding="utf-8", errors="replace")
    e = len(EMAIL.findall(text))
    h = text.count(HOME)
    if e or (f.suffix == ".py" and h):
        print(f"{f.relative_to(ROOT)}: email-shaped {e}; home-path literals {h}")
