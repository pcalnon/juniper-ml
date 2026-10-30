# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_header_tmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 13: archived headers that name /tmp, at 7b300397.

For every .py file in <dir> whose leading comment block (after any shebang) holds an archiver line ("# Archived "),
print each header line holding "/tmp" (as a path: not preceded by a word character, '.', '-' or '~'), grouped by the
header line's kind (archiver line 1/2/3, CodeQL fixer, G5 rewrite marker, hand edit, 2026-10-10 archive block, other).
Also prints the counts for the 27 files round 18 added.

Usage: python3 p13_header_tmp.py <util/ad-hoc dir> <file listing the 27 new names>
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

d = Path(sys.argv[1])
new27 = {Path(x).name for x in Path(sys.argv[2]).read_text(encoding="utf-8").split()}
TMP = re.compile(r"(?<![\w.~-])/tmp\b")


def kind(line):
    if line.startswith("# Archived "):
        return "archiver-1"
    if line.startswith("# Its own probe, copied from"):
        return "archiver-2"
    if line.startswith("# Paths and ports inside"):
        return "archiver-3"
    if line.startswith("# CodeQL fixes by"):
        return "codeql"
    if line.startswith("# Rewritten 2026-10-24 for gate G5"):
        return "g5-marker"
    if line.startswith("# Edited "):
        return "hand-edit"
    return "other"


per_kind = Counter()
examples = defaultdict(list)
files_hit = set()
for f in sorted(d.glob("*.py")):
    lines = f.read_text(encoding="utf-8", errors="replace").split("\n")
    k = 1 if lines and lines[0].startswith("#!") else 0
    block = []
    while k < len(lines) and lines[k].startswith("#"):
        block.append((k + 1, lines[k]))
        k += 1
    if not any(x.startswith("# Archived ") for _i, x in block):
        continue
    for i, x in block:
        if TMP.search(x):
            kk = kind(x)
            per_kind[kk] += 1
            files_hit.add(f.name)
            if len(examples[kk]) < 6:
                examples[kk].append(f"{f.name}:{i}: {x[:170]}")
print(f"archived files whose header names /tmp: {len(files_hit)}; header lines by kind: {dict(per_kind)}")
for kk, ex in examples.items():
    print(f"== {kk}")
    for e in ex:
        print("   ", e)
print(f"of the 27 new: {sorted(files_hit & new27)}")
