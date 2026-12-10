# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/banner_opens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each banner line after the first, report whether its text after "> " would open a block by the archived
builder's opens() rule, and whether any line carries an odd count of backticks (a split code span).
Usage: python3 -B banner_opens.py <builder.py> <file> [...]"""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b30", sys.argv[1])
b30 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b30)
for name in sys.argv[2:]:
    lines = Path(name).read_text(encoding="utf-8").split("\n")
    i = 1
    while not lines[i].startswith(">"):
        i += 1
    j = i
    while j < len(lines) and lines[j].startswith(">"):
        j += 1
    opens = [k + 1 for k in range(i + 1, j) if b30.opens(lines[k][2:], "> ")]
    odd = [k + 1 for k in range(i, j) if lines[k].count("`") % 2]
    print(f"{Path(name).name[:60]}: banner {i + 1}-{j}; continuation lines opening a block: {opens}; odd-backtick lines: {odd}")
