# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'compile_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: compile every .py given (in memory, writing no .pyc) and report failures; print header-line widths.

Usage: python3 compile_all.py <file> ...
"""
import sys
from pathlib import Path

bad = 0
widest = 0
over = []
for p in sys.argv[1:]:
    src = Path(p).read_text(encoding="utf-8")
    try:
        compile(src, p, "exec")
    except SyntaxError as exc:
        bad += 1
        print(f"FAIL {p}: {exc}")
    for i, ln in enumerate(src.split("\n")[:3], 1):
        widest = max(widest, len(ln))
        if len(ln) > 512:
            over.append((Path(p).name, i, len(ln)))
print(f"compiled {len(sys.argv) - 1 - bad} of {len(sys.argv) - 1}; widest header line {widest}; header lines over 512: {over}")
