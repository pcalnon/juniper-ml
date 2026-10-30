# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_compile.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compile each given Python file (no execution) and report failures; prints a count.

Usage: python3 p11_compile.py FILE [FILE ...]
"""

import sys

bad = []
for p in sys.argv[1:]:
    with open(p, encoding="utf-8") as fh:
        src = fh.read()
    try:
        compile(src, p, "exec")
    except SyntaxError as e:
        bad.append((p, str(e)))
print(f"compiled {len(sys.argv) - 1 - len(bad)} of {len(sys.argv) - 1}")
for p, e in bad:
    print("FAIL", p, e)
