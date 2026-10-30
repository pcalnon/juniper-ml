# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_g5_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 06: gate G5's marker census at 7b300397.

Reads a saved `git grep -n -F <the tool's full marker> 7b300397 -- 'util/ad-hoc/*.py'` output and classifies each hit:
exact whole-line marker at line 1, or at line 2 (which must follow a shebang, checked by the caller's second grep),
or elsewhere (a quote of it inside a probe). Then groups the marked files by the round their name gives
(2026-10-10 archive names carry no 'phase16_rN'), to re-derive the 70 / 6 / 7 / 2 split.

Usage: python3 p06_g5_census.py <grep.txt>
"""

import collections
import re
import sys
from pathlib import Path

MARKER = (
    "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
    " its home-directory path constants derive from Path.home(); --reverse restores the archived text."
)
hits = collections.defaultdict(list)
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    _rev, path, num, content = line.split(":", 3)
    hits[path].append((int(num), content == MARKER))
exact_top = {p: v for p, v in hits.items() if any(ok and n in (1, 2) for n, ok in v)}
other = {p: v for p, v in hits.items() if p not in exact_top}
print(f"files with a hit: {len(hits)}; exact marker at line 1 or 2: {len(exact_top)}; other: {len(other)}")
for p, v in other.items():
    print(f"  other: {p} {v}")
lines = collections.Counter(n for v in exact_top.values() for n, ok in v if ok)
print(f"  marker line numbers: {dict(lines)}")
groups = collections.Counter()
for p in exact_top:
    m = re.search(r"phase16_r(\d+)_([abo])_", p)
    if m:
        groups[f"round {m.group(1)} lane {m.group(2)}"] += 1
    else:
        groups["no phase16_rN (2026-10-10)"] += 1
for g, n in sorted(groups.items()):
    print(f"  {g}: {n}")
print("files at line 2:", sorted(p for p, v in exact_top.items() if any(ok and n == 2 for n, ok in v)))
