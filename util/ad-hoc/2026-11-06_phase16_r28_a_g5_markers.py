# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: count G5 marker lines in a util/ad-hoc tree: the tool's ("# Rewritten 2026-10-24 for gate G5" as a
file's first line, or second after a shebang) and hand edits ("# Edited <date> by hand for gate G5" within a file's
first eight lines), listing the hand-edited files and the tool's by round.
Usage: python3 g5_markers.py <util/ad-hoc dir>
"""

import re
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
tool, hand = [], []
for f in sorted(d.glob("*.py")):
    lines = f.read_text(encoding="utf-8", errors="replace").split("\n")
    i = 1 if lines and lines[0].startswith("#!") else 0
    if len(lines) > i and lines[i].startswith("# Rewritten 2026-10-24 for gate G5"):
        tool.append(f.name)
    if any(ln.startswith("# Edited ") and "by hand for gate G5" in ln for ln in lines[:8]):
        hand.append(f.name)
rounds = Counter()
for n in tool:
    m = re.match(r"(\d{4}-\d\d-\d\d)_phase(\d+)_r(\d+)_", n)
    rounds[(m.group(2), int(m.group(3))) if m else n] += 1
print(f"tool markers: {len(tool)}; hand markers: {len(hand)}; total {len(tool) + len(hand)}")
print("tool markers by (phase, round):", dict(sorted(rounds.items(), key=lambda kv: str(kv[0]))))
for n in hand:
    print("  hand:", n)
for n in tool:
    if "_phase16_" in n:
        print("  tool (phase 16):", n)
