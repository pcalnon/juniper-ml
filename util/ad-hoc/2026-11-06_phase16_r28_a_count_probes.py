# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'count_probes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: other_headers -> _other_headers.
"""Lane 16P-R28A: count the archived probes in a util/ad-hoc tree: Phase 12's (2026-10-10_phase12_r*_*.py) and Phase
16's (any file whose header, within its first three lines, says "Phase 16 review"), by extension and by round, and
the G5 marker lines among them.
Usage: python3 count_probes.py <util/ad-hoc dir>
"""

import re
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
p12 = sorted(d.glob("2026-10-10_phase12_r*_*.py"))
p16 = []
_other_headers = Counter()
for f in sorted(d.iterdir()):
    if not f.is_file():
        continue
    head = f.read_text(encoding="utf-8", errors="replace").split("\n")[:4]
    if any(ln.startswith("# Archived ") and "Phase 16 review" in ln for ln in head):
        p16.append(f)
by_ext = Counter(f.suffix for f in p16)
by_round = Counter()
for f in p16:
    m = re.search(r"_phase16_r(\d+)_", f.name)
    by_round[int(m.group(1)) if m else -1] += 1
print(f"Phase 12 probes (2026-10-10_phase12_r*_*.py): {len(p12)}")
print(f"Phase 16 archived (header 'Phase 16 review'): {len(p16)} by extension {dict(by_ext)}")
print(f"  by round: {dict(sorted(by_round.items()))}")
std = [f for f in p16 if f.suffix == ".py" and "Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py" in f.read_text(encoding="utf-8", errors="replace").split("\n", 5)[-2] + "".join(f.read_text(encoding="utf-8", errors="replace").split("\n")[:5])]
print(f"  .py with the standard archiver line in the first five lines: {len(std)}")
g5 = [f for f in d.glob("*.py") if f.read_text(encoding="utf-8", errors="replace").split("\n")[:3] and any(ln.startswith("# Rewritten 2026-10-24 for gate G5") for ln in f.read_text(encoding="utf-8", errors="replace").split("\n")[:3])]
print(f"G5 tool marker lines ('# Rewritten 2026-10-24 for gate G5' in the first three lines): {len(g5)}")
hand = [f for f in d.glob("*.py") if "G5 (decision D12)" in f.read_text(encoding="utf-8", errors="replace") and f not in g5]
print(f"other files naming 'G5 (decision D12)': {len(hand)}")
for f in hand:
    print("   ", f.name)
