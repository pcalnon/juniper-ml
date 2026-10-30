# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_pr_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 04: the PR body draft's two lines split in round 18.

Joins frozen lines 22-23 and 51-52 of the PR body draft and compares each, word for word and as text with the line
break taken as one space, with (a) the spec's EXACT new text for that block and (b) the unsplit line round 18's width
gate saw (r18_added_lines.txt). Also prints each line's backtick count.

Usage: python3 p04_pr_split.py <frozen PR draft> <r18_spec.txt> <r18_added_lines.txt>
"""

import sys
from pathlib import Path

draft = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
spec = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
gate = [ln[1:] for ln in Path(sys.argv[3]).read_text(encoding="utf-8").split("\n") if ln.startswith("+")]

# The spec's PR_DRAFT EXACT blocks, in order.
blocks = []
cur = None
for line in spec:
    if line.startswith("@@ "):
        cur = {"head": line, "body": []}
        blocks.append(cur)
    elif cur is not None:
        cur["body"].append(line)
pr = [b for b in blocks if b["head"].startswith("@@ EXACT PR_DRAFT")]
for (a, b), blk in zip(((22, 23), (51, 52)), pr):
    body = blk["body"]
    while body and not body[-1].strip():
        body.pop()
    j = body.index(">>>")
    new = "\n".join(body[j + 1:])
    first, second = draft[a - 1], draft[b - 1]
    joined = first + " " + second.lstrip(" ")
    print(f"lines {a}-{b}: widths {len(first)}, {len(second)}; backticks {first.count('`')}, {second.count('`')}; indent of {b}: {len(second) - len(second.lstrip(' '))}")
    new_joined = " ".join(x.strip() for x in new.split("\n"))
    print(f"  spec new text found in joined line (as one-space text): {new_joined in joined}")
    print(f"  spec new text words in frozen lines' words: {' '.join(new.split()) in ' '.join((first + ' ' + second).split())}")
    match = [g for g in gate if g.split() == joined.split()]
    print(f"  gate held the unsplit line word for word: {len(match)} (gate widths: {[len(g) for g in match]}); text equal: {[g == joined for g in match]}")
