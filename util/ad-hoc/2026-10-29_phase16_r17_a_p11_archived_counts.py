# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_archived_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R17A probe 11: count the archived lane probes in a commit's tree listing, by family and by round.

Phase 16's archived probes are util/ad-hoc/<date>_phase16_r<N>_<lane>_*.py (the archiver's target form); the
2026-10-10 ones are util/ad-hoc/2026-10-10_phase12_r<N>_<lane>_*.py. Prints both totals, the sum, and Phase 16's by
round and lane.

Usage: python3 p11_archived_counts.py <ls-tree listing (oid path, or path)> [...]
"""

import re
import sys
from collections import Counter


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


P16 = re.compile(r"^util/ad-hoc/\d{4}-\d{2}-\d{2}_phase16_r(\d+)_([a-z0-9]+)_.*\.py$")
P12 = re.compile(r"^util/ad-hoc/2026-10-10_phase12_r(\d+)_([a-z0-9]+)_.*\.py$")
for listing in sys.argv[1:]:
    paths = []
    for line in _p16_lines(listing, encoding="utf-8"):
        line = line.rstrip("\n")
        if re.match(r"^[0-9a-f]{40} ", line):
            line = line.split(" ", 1)[1]
        paths.append(line)
    p16 = [p for p in paths if P16.match(p)]
    p12 = [p for p in paths if P12.match(p)]
    by = Counter((int(P16.match(p).group(1)), P16.match(p).group(2)) for p in p16)
    print(f"{listing.rsplit('/', 1)[-1]}: 2026-10-10 {len(p12)}, Phase 16 {len(p16)}, total {len(p12) + len(p16)}")
    rounds = Counter()
    for (r, _lane), n in by.items():
        rounds[r] += n
    print("   by round:", dict(sorted(rounds.items())))
    print("   round 15 by lane:", {k[1]: v for k, v in sorted(by.items()) if k[0] == 15}, " round 16 by lane:", {k[1]: v for k, v in sorted(by.items()) if k[0] == 16})
