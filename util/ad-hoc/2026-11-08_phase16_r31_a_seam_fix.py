#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'seam_fix.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For a seam at line S of a frozen file (a short line whose next continuation line's first token fits), rewrap
lines S..N greedily by the builder's span-safe rule (its own tokens() and wrap(), loaded from the archived builder
copy arch_spec_build.py) at WIDTH with INDENT spaces, for N from S+1 up to the paragraph's end, and print the first N
at which the rewrapped lines end exactly where line N ends (the breaks resync), with the old and new lines.
Usage: seam_fix.py FILE S INDENT WIDTH
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("b30", HERE / "arch_spec_build.py")
b30 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b30)

path, s, ind, width = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
lines = path.read_text(encoding="utf-8").split("\n")
pre = " " * ind
n = s
while True:
    n += 1
    if n > len(lines) or not lines[n - 1].startswith(pre) or not lines[n - 1].strip() or b30.opens(lines[n - 1][ind:], pre):
        print(f"paragraph ended at {n - 1} without a resync")
        n -= 1
        break
    text = " ".join(ln[ind:].strip() for ln in lines[s - 1:n])
    out = b30.wrap(text, width, pre, pre)
    if out[-1] == lines[n - 1] and len(out) <= n - s + 1:
        break
text = " ".join(ln[ind:].strip() for ln in lines[s - 1:n])
out = b30.wrap(text, width, pre, pre)
print(f"lines {s}-{n} ({n - s + 1}) -> {len(out)} lines; words equal: {text.split() == ' '.join(o.strip() for o in out).split()}")
print("OLD:")
for k in range(s, n + 1):
    print(f"  {k:5d} ({len(lines[k - 1]):3d}) {lines[k - 1]}")
print("NEW:")
for o in out:
    print(f"        ({len(o):3d}) {o}")
