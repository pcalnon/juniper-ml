# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_g5_rebuild_and_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p05: G5 rebuild of every marked file in a util/ tree, and --check-equivalent over the archived probes.

Imports the G5 tool from a given path. For every file under <tree>/util carrying the tool's MARKER line:
rewrite(reverse(f)) == f. Then rewrite() over every archived probe (2026-10-10_phase12_r<N>_* and
2026-10-2X_phase16_r<N>_<lane>_*): counts files it would change and files it refuses.

Usage: python3 p05_g5_rebuild_and_check.py <g5.py> <tree root containing util/>
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("g5", sys.argv[1])
g5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g5)
root = Path(sys.argv[2])

marked, ok, badr = 0, 0, []
for p in sorted((root / "util").rglob("*")):
    if not p.is_file():
        continue
    try:
        t = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    if g5.MARKER not in t.splitlines(keepends=True):
        continue
    marked += 1
    try:
        again, _ = g5.rewrite(g5.reverse(t))
    except ValueError as e:
        badr.append((p.name, f"refused: {e}"))
        continue
    if again == t:
        ok += 1
    else:
        badr.append((p.name, "differs"))
print(f"marked {marked}, rebuild exactly {ok}, bad {badr}")

P12 = re.compile(r"^2026-10-10_phase12_r\d+_")
P16 = re.compile(r"^2026-10-2\d_phase16_r\d+_[a-z]+_")
arch = [p for p in sorted((root / "util/ad-hoc").iterdir()) if P12.match(p.name) or P16.match(p.name)]
would, refused = [], []
for p in arch:
    t = p.read_text(encoding="utf-8")
    try:
        new, ch = g5.rewrite(t)
    except ValueError as e:
        refused.append((p.name, str(e)[:100]))
        continue
    if ch:
        would.append(p.name)
print(f"archived {len(arch)}: would change {len(would)} {would[:5]}, refused {len(refused)} {refused[:5]}")
needle = g5.NEEDLE
print("archived with needle:", sum(needle in p.read_text(encoding='utf-8') for p in arch))
