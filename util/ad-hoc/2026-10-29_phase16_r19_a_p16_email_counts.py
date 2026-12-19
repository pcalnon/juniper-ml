# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_email_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 16: email-address shapes, counted only, in round 18's new files and added lines.

Prints, per file with any, the count of email-shaped strings (nothing from the files is printed), for each FILE given,
and for the '+' lines of a saved -U0 diff.

Usage: python3 p16_email_counts.py <diff.txt> FILE [FILE ...]
"""

import re
import sys
from pathlib import Path

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
diff = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
added = [ln[1:] for ln in diff if ln.startswith("+") and not ln.startswith("+++ ")]
n = sum(len(EMAIL.findall(x)) for x in added)
print(f"added lines of the six files: {len(added)}; email shapes: {n}")
total = 0
for f in sys.argv[2:]:
    c = len(EMAIL.findall(Path(f).read_text(encoding="utf-8", errors="replace")))
    total += c
    if c:
        print(f"  {f}: {c}")
print(f"files: {len(sys.argv) - 2}; email shapes: {total}")
