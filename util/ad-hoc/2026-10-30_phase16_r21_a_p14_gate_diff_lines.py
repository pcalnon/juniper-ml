# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_gate_diff_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 14: the frozen added lines (118-limit files) that round 20's width gate never saw, with their
file and line number and width, and the gate's lines that are not in the freeze, with their width.

Usage: python3 p14_gate_diff_lines.py <u0 diff> <added_118.txt> <added_118.diff>
"""

import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p12", HERE / "p12_shape.py")
p12 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p12)

adds = p12.added(sys.argv[1])
gate = Counter(x for x in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n") if x)
for p, ls in adds.items():
    if p12.LIMITS.get(p) != 118:
        continue
    for n, t in ls:
        if gate[t] > 0:
            gate[t] -= 1
        else:
            print(f"FREEZE-ONLY {Path(p).name[:40]}:{n} ({len(t)}) {t[:100]}")
for t, c in gate.items():
    for _ in range(c):
        print(f"GATE-ONLY ({len(t)}) {t[:100]}")
heads = re.findall(r"^index (\S+)", Path(sys.argv[3]).read_text(encoding="utf-8"), re.M)
files = re.findall(r"^\+\+\+ b/(\S+)", Path(sys.argv[3]).read_text(encoding="utf-8"), re.M)
for f, h in zip(files, heads):
    print("gate diff:", f[-60:], h)
