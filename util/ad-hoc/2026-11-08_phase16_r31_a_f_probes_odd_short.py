# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/odd_short.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List a Markdown file's odd-backtick lines (outside fences) and the lengths of given lines.
Usage: python3 -B odd_short.py <file> [line ...]"""
import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
fence = False
odd = []
for n, ln in enumerate(lines, 1):
    if ln.lstrip().startswith("```"):
        fence = not fence
        continue
    if not fence and ln.count("`") % 2:
        odd.append(n)
print(f"{Path(sys.argv[1]).name[:60]}: odd-backtick lines {odd}")
for a in sys.argv[2:]:
    k = int(a)
    print(f"  line {k}: len {len(lines[k - 1])}; next line's first word {lines[k].split()[0] if k < len(lines) and lines[k].split() else None!r}")
