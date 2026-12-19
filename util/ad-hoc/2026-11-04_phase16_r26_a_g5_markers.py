# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: key -> _key.
"""Lane 16P-R26A: count the files at a commit that carry the G5 tool's marker as a whole line, at line 1 or (after a
shebang) line 2, as the tool inserts it, and list the other files whose text merely contains the marker's words.

The marker is built here by concatenation, so this file does not carry it.

Usage: python3 g5_markers.py <list of paths> <extraction root>
"""

import sys
from pathlib import Path

MARKER = (
    "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_" + "rewrite.py:"
    " its home-directory path constants derive from Path.home(); --reverse restores the archived text."
)
HEAD = MARKER[:60]

paths = [p for p in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n") if p]
root = Path(sys.argv[2])
placed, elsewhere, mentions = [], [], []
for p in paths:
    lines = (root / p).read_text(encoding="utf-8", errors="replace").split("\n")
    hits = [i for i, ln in enumerate(lines, 1) if ln == MARKER]
    if hits and (hits[0] == 1 or (hits[0] == 2 and lines[0].startswith("#!"))):
        placed.append((p, hits[0]))
    elif hits:
        elsewhere.append((p, hits))
    elif any(HEAD in ln for ln in lines):
        mentions.append(p)
print(f"marker as the tool places it: {len(placed)}")
by_round = {}
for p, _ in placed:
    name = Path(p).name
    _key = name[:10] + " " + ("_".join(name.split("_")[1:4]) if "phase16_r" in name else name[11:40])
    by_round.setdefault(name[:10], []).append(name)
for day, names in sorted(by_round.items()):
    print(f"  {day}: {len(names)}")
print(f"marker line elsewhere in the file: {elsewhere}")
print(f"files that only mention the marker's words: {len(mentions)}")
for p in mentions:
    print(f"  {p}")
for p, n in placed:
    if "2026-11-04" in p:
        print(f"  round 25 file with the marker: {p} at line {n}")
