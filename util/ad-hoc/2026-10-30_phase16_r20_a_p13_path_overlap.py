# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_path_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p13: path-list sizes and overlaps (Python sets, no collation): the branch's paths at 7b300397 and
bc31fc3c against main's paths since f694a450 at 56697c4d and at origin/main, and any further lists given.

Usage: python3 p13_path_overlap.py <name>=<file> [<name>=<file> ...]
"""

import itertools
import sys
from pathlib import Path

sets = {}
for arg in sys.argv[1:]:
    name, f = arg.split("=", 1)
    sets[name] = {ln for ln in Path(f).read_text(encoding="utf-8").split("\n") if ln}
for name, s in sets.items():
    print(f"{name}: {len(s)}")
for a, b in itertools.combinations(sets, 2):
    inter = sets[a] & sets[b]
    print(f"{a} & {b}: {len(inter)} {sorted(inter)[:5]}")
