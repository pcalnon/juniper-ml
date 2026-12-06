# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_archived_counts_and_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count archived lane probes in an extracted util/ad-hoc tree (Phase 16's <date>_phase16_r<N>_<lane>_*.py and the
2026-10-10 <date>_phase12_r<N>_<lane>_*.py), by round; and list every file with an archiver header ("# Archived ")
whose header block (the leading comment lines, after any shebang) holds the substring /tmp, with the line numbers.

Usage: python3 p13_archived_counts_and_headers.py <util/ad-hoc dir> [<round to break down by lane>]
"""

import re
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
P16 = re.compile(r"^\d{4}-\d{2}-\d{2}_phase16_r(\d+)_([a-z0-9]+)_.*\.py$")
P12 = re.compile(r"^2026-10-10_phase12_r(\d+)_([a-z0-9]+)_.*\.py$")
names = sorted(p.name for p in d.iterdir() if p.is_file())
p16 = [n for n in names if P16.match(n)]
p12 = [n for n in names if P12.match(n)]
by = Counter((int(P16.match(n).group(1)), P16.match(n).group(2)) for n in p16)
rounds = Counter()
for (r, _l), n in by.items():
    rounds[r] += n
print(f"2026-10-10: {len(p12)}; Phase 16: {len(p16)}; total {len(p12) + len(p16)}")
print("by round:", dict(sorted(rounds.items())))
if len(sys.argv) > 2:
    r = int(sys.argv[2])
    print(f"round {r} by lane:", {k[1]: v for k, v in sorted(by.items()) if k[0] == r})
hits = []
for n in names:
    if not n.endswith(".py"):
        continue
    lines = (d / n).read_text(encoding="utf-8", errors="replace").split("\n")
    k = 1 if lines and lines[0].startswith("#!") else 0
    block = []
    while k < len(lines) and lines[k].startswith("#"):
        block.append((k + 1, lines[k]))
        k += 1
    if not any(x.startswith("# Archived ") for _i, x in block):
        continue
    tmp = [i for i, x in block if "/tmp" in x]
    if tmp:
        hits.append((n, tmp))
print(f"archived files whose header block holds /tmp: {len(hits)}")
fam = Counter()
for n, tmp in hits:
    m = P16.match(n) or P12.match(n)
    key = (n.split("_")[1], int(m.group(1)), m.group(2)) if m else ("other", 0, "")
    fam[key] += 1
for k, v in sorted(fam.items()):
    print("  ", k, v)
for n, tmp in hits[:400]:
    print("   ", n, tmp)
