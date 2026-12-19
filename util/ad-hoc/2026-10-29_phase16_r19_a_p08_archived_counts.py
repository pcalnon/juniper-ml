# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_archived_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 08: archived lane probes by round 18 lane A's own patterns, from ls-tree listings.

Applies round 18 lane A p13's two name patterns (Phase 16 `<date>_phase16_r<N>_<lane>_*.py` and 2026-10-10
`2026-10-10_phase12_r<N>_<lane>_*.py`) to the util/ad-hoc/ files of each listing, and prints the totals, the Phase 16
count by round, round 18's by lane, and the files added between the two listings that match.

Usage: python3 p08_archived_counts.py <ls-tree 8471c092> <ls-tree 7b300397>
"""

import re
import sys
from collections import Counter
from pathlib import Path

P16 = re.compile(r"^\d{4}-\d{2}-\d{2}_phase16_r(\d+)_([a-z0-9]+)_.*\.py$")
P12 = re.compile(r"^2026-10-10_phase12_r(\d+)_([a-z0-9]+)_.*\.py$")


def load(path):
    return sorted(p[len("util/ad-hoc/"):] for p in Path(path).read_text(encoding="utf-8").splitlines() if p.startswith("util/ad-hoc/") and p.count("/") == 2)


res = {}
for label, path in (("8471c092", sys.argv[1]), ("7b300397", sys.argv[2])):
    names = load(path)
    p16 = [n for n in names if P16.match(n)]
    p12 = [n for n in names if P12.match(n)]
    rounds = Counter(int(P16.match(n).group(1)) for n in p16)
    lanes = Counter(P16.match(n).group(2) for n in p16)
    print(f"{label}: 2026-10-10 {len(p12)}; Phase 16 {len(p16)}; total {len(p12) + len(p16)}")
    print(f"   by round: {dict(sorted(rounds.items()))}")
    print(f"   by lane id: {dict(sorted(lanes.items()))}")
    res[label] = set(p16) | set(p12)
new = sorted(res["7b300397"] - res["8471c092"])
gone = sorted(res["8471c092"] - res["7b300397"])
print(f"added matching: {len(new)}; removed: {len(gone)}")
print("   by prefix:", dict(Counter(re.sub(r"_p?\d+.*|_[a-z].*", "", n.split("phase16_")[1]) if "phase16_" in n else n for n in new)))
