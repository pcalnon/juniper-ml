# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_blob_listings.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 16: round 16's blob listings are round 15's 26 unchanged plus one of cb1186d2.

Compares each file in <r15 blobs> with the same name in <r16 blobs>, lists names only in one, and compares the r16
cb1186d2 listing with a listing made here from the git objects (passed as the last argument).

Usage: python3 p16_blob_listings.py <r15 blobs dir> <r16 blobs dir> <my cb1186d2 listing>
"""

import sys
from pathlib import Path

r15, r16, mine = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
n15 = {p.name for p in r15.glob("*.txt")}
n16 = {p.name for p in r16.glob("*.txt")}
print("r15:", len(n15), "r16:", len(n16), "only in r16:", sorted(n16 - n15), "only in r15:", sorted(n15 - n16))
diff = [n for n in sorted(n15 & n16) if (r15 / n).read_bytes() != (r16 / n).read_bytes()]
print("shared names whose bytes differ:", diff)
print("r16 cb1186d2 listing equals mine:", (r16 / "blobs_ml_cb1186d2.txt").read_bytes() == mine.read_bytes())
