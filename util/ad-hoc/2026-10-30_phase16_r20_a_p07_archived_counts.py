# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_archived_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p07: archived lane probes by round 19 lane A's two name patterns (Phase 16
``<date>_phase16_r<N>_<lane>_*.py`` and ``2026-10-10_phase12_r<N>_<lane>_*.py``), in two extracted util/ad-hoc trees,
plus a count by the archiver's header line, which does not depend on the name.

Usage: python3 p07_archived_counts.py <util/ad-hoc at 7b300397> <util/ad-hoc at bc31fc3c>
"""

import re
import sys
from collections import Counter
from pathlib import Path

P16 = re.compile(r"^\d{4}-\d{2}-\d{2}_phase16_r(\d+)_([a-z0-9]+)_.*\.py$")
P12 = re.compile(r"^2026-10-10_phase12_r(\d+)_([a-z0-9]+)_.*\.py$")
HDR = "Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py."
sets = {}
for label, d in (("7b300397", Path(sys.argv[1])), ("bc31fc3c", Path(sys.argv[2]))):
    names = sorted(p.name for p in d.iterdir() if p.is_file())
    p16 = [n for n in names if P16.match(n)]
    p12 = [n for n in names if P12.match(n)]
    hdr = [n for n in names if n.endswith(".py") and HDR in (d / n).read_text(encoding="utf-8", errors="replace")[:4000]]
    r = Counter(int(P16.match(n).group(1)) for n in p16)
    print(f"{label}: 2026-10-10 {len(p12)}; Phase 16 {len(p16)}; total {len(p12) + len(p16)}; round 19: {r.get(19, 0)} "
          f"by lane {dict(Counter(P16.match(n).group(2) for n in p16 if int(P16.match(n).group(1)) == 19))}; with the archiver's header: {len(hdr)}")
    sets[label] = (set(p16) | set(p12), set(hdr))
print("added by name:", len(sets["bc31fc3c"][0] - sets["7b300397"][0]), "removed:", len(sets["7b300397"][0] - sets["bc31fc3c"][0]))
print("header but not by name (bc31fc3c):", sorted(sets["bc31fc3c"][1] - sets["bc31fc3c"][0])[:10])
print("by name but no header (bc31fc3c):", len(sets["bc31fc3c"][0] - sets["bc31fc3c"][1]), sorted(sets["bc31fc3c"][0] - sets["bc31fc3c"][1])[:8])
