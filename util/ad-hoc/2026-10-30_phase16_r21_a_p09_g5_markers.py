# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 9: G5 markers in util/ad-hoc's file headers: the rewrite tool's exact marker line (its first
line, or its second after a shebang) and hand-edit marker lines (``# Edited <date> by hand for gate G5`` within the
first ten lines). Also counts files that still hold the home directory literally, built so this file holds none.

Usage: python3 p09_g5_markers.py <extracted util/ad-hoc dir>
"""

import sys
from collections import Counter
from pathlib import Path

MARKER = (
    "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
    " its home-directory path constants derive from Path.home(); --reverse restores the archived text."
)
NEEDLE = "/home/" + "pcalnon"
root = Path(sys.argv[1])
tool, hand, lit = [], [], []
for p in sorted(root.rglob("*")):
    if not p.is_file():
        continue
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    lines = text.split("\n")
    head = lines[:10]
    pos = 1 if lines and lines[0].startswith("#!") else 0
    if len(lines) > pos and lines[pos] == MARKER:
        tool.append(p.relative_to(root).as_posix())
    elif MARKER in head:
        tool.append(p.relative_to(root).as_posix() + "  (marker not at its first/second line)")
    for ln in head:
        if ln.startswith("# Edited ") and "by hand for gate G5" in ln:
            hand.append(p.relative_to(root).as_posix())
            break
    if NEEDLE in text and p.suffix == ".py" and "_phase1" in p.name:
        lit.append(p.relative_to(root).as_posix())
print("tool markers:", len(tool))
by_prefix = Counter()
for t in tool:
    name = Path(t.split()[0]).name
    if name.startswith("2026-10-10_"):
        by_prefix["2026-10-10"] += 1
    else:
        by_prefix[name.split("_phase16_")[1].split("_")[0] if "_phase16_" in name else name[:10]] += 1
print("  by group:", dict(by_prefix))
for t in tool:
    if "(" in t:
        print("  ", t)
print("hand markers:", len(hand))
for h in hand:
    print("  ", h)
both = set(x.split()[0] for x in tool) & set(hand)
print("files with both:", sorted(both))
print("total G5-marked files:", len(set(x.split()[0] for x in tool) | set(hand)))
print("phase1x .py files still holding the home directory literally:", len(lit))
for x in lit[:20]:
    print("  ", x)
