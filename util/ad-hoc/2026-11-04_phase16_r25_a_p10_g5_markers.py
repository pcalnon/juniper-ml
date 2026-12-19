#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 10: count G5 markers in util/ad-hoc/ at a commit (from `git ls-tree -r` and a
`git cat-file --batch` dump): the rewrite tool's ('# Rewritten 2026-10-24 for gate G5 (decision D12) by
util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py') and the hand edits' ('# Edited <date> by hand for gate
G5 (decision D12)'), both within the first six lines and anywhere in the file, by file and by line.
Usage: python3 p10_g5_markers.py <ls-tree.txt> <batch.bin>"""
import re
import sys
from collections import Counter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from p08_probe_counts import blobs  # noqa: E402

TOOL = re.compile(r"^# Rewritten 2026-10-24 for gate G5 \(decision D12\) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite\.py")
HAND = re.compile(r"^# Edited [0-9-]+ by hand for gate G5 \(decision D12\)")
LOOSE = re.compile(r"for gate G5")

files = blobs(sys.argv[1], sys.argv[2])
tool6 = hand6 = 0
tool_any = hand_any = 0
loose_lines = 0
tool_lines = hand_lines = 0
hand_files = []
by_round = Counter()
for path, body in sorted(files.items()):
    lines = body.decode("utf-8", errors="replace").split("\n")
    head = lines[:6]
    t6 = any(TOOL.match(x) for x in head)
    h6 = any(HAND.match(x) for x in head)
    ta = sum(1 for x in lines if TOOL.match(x))
    ha = sum(1 for x in lines if HAND.match(x))
    loose_lines += sum(1 for x in lines if LOOSE.search(x) and x.lstrip().startswith("#"))
    tool6 += t6
    hand6 += h6
    tool_any += bool(ta)
    hand_any += bool(ha)
    tool_lines += ta
    hand_lines += ha
    if ha:
        hand_files.append(path.rsplit("/", 1)[-1])
    if ta:
        m = re.search(r"_phase1[26]_(r\d+)_", path)
        by_round[m.group(1) if m else path.rsplit("/", 1)[-1][:10]] += 1
print(f"files {len(files)}")
print(f"tool marker: files (first 6 lines) {tool6}, files (anywhere) {tool_any}, lines {tool_lines}")
print(f"hand marker: files (first 6 lines) {hand6}, files (anywhere) {hand_any}, lines {hand_lines}")
print(f"total: {tool6 + hand6} (first six lines), {tool_lines + hand_lines} (lines anywhere)")
print(f"comment lines containing 'for gate G5': {loose_lines}")
print("tool by round:", dict(sorted(by_round.items())))
print("hand files:", hand_files)
