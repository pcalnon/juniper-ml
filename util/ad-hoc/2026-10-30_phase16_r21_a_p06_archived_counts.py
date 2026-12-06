# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_archived_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 6: archived lane probes by the two name patterns round 20's Lane A used (Phase 16
``<date>_phase16_r<N>_<lane>_*.py`` and ``2026-10-10_phase12_r<N>_<lane>_*.py``), from two ls-tree name lists.

Usage: python3 p06_archived_counts.py <names at bc31fc3c> <names at 5c27a3a6>
"""

import re
import sys
from collections import Counter
from pathlib import Path

P16 = re.compile(r"^\d{4}-\d{2}-\d{2}_phase16_r(\d+)_([a-z0-9]+)_.*\.py$")
P12 = re.compile(r"^2026-10-10_phase12_r(\d+)_([a-z0-9]+)_.*\.py$")
sets = {}
for label, path in (("bc31fc3c", sys.argv[1]), ("5c27a3a6", sys.argv[2])):
    names = sorted(Path(x).name for x in Path(path).read_text(encoding="utf-8").split("\n") if x.strip())
    p16 = [n for n in names if P16.match(n)]
    p12 = [n for n in names if P12.match(n)]
    r20 = Counter(P16.match(n).group(2) for n in p16 if int(P16.match(n).group(1)) == 20)
    print(f"{label}: 2026-10-10 {len(p12)}; Phase 16 {len(p16)}; total {len(p12) + len(p16)}; round 20 by lane {dict(r20)}")
    sets[label] = set(p16) | set(p12)
print("added by name:", len(sets["5c27a3a6"] - sets["bc31fc3c"]), "removed:", len(sets["bc31fc3c"] - sets["5c27a3a6"]))
