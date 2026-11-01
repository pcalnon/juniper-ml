# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_gate_vs_freeze.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 13: did round 20's width gate see the frozen added lines? Compares the multiset of lines in
the gate's input files with the lines added at the freeze (from a -U0 diff), per file group, and lists lines over
each limit in the gate's inputs.

Usage: python3 p13_gate_vs_freeze.py <u0 diff> <added_118.txt> <added_parent.txt> <added_all.txt>
"""

import importlib.util
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p12", HERE / "p12_shape.py")
p12 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p12)

adds = p12.added(sys.argv[1])
g118 = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
gpar = Path(sys.argv[3]).read_text(encoding="utf-8").split("\n")
gall = Path(sys.argv[4]).read_text(encoding="utf-8").split("\n")
f118 = [t for p, ls in adds.items() if p12.LIMITS.get(p) == 118 for _n, t in ls]
fpar = [t for p, ls in adds.items() if p12.LIMITS.get(p) == 140 for _n, t in ls]
fall = [t for _p, ls in adds.items() for _n, t in ls]
for label, gate, froz in (("118 group", g118, f118), ("parent", gpar, fpar), ("all", gall, fall)):
    g, f = Counter(x for x in gate if x != ""), Counter(x for x in froz if x != "")
    print(f"{label}: gate lines {sum(g.values())}, frozen added lines {sum(f.values())}; in freeze not gate {sum((f - g).values())}; in gate not freeze {sum((g - f).values())}")
    for x in list((f - g).elements())[:6]:
        print("    freeze-only:", len(x), x[:110])
    for x in list((g - f).elements())[:6]:
        print("    gate-only:  ", len(x), x[:110])
print("gate's 118 input over 118:", [(len(x), x[:60]) for x in g118 if len(x) > 118])
print("gate's parent input over 140:", [(len(x), x[:60]) for x in gpar if len(x) > 140])
print("gate's all input over 512:", [(len(x), x[:60]) for x in gall if len(x) > 512])
