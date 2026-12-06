# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork2/f2_g5_names.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F2: list, from a ``git grep -n 'gate G5' <rev> -- util/ad-hoc`` listing, the files whose line 1 or 2 is the
G5 tool's exact marker, as each round's probe names (prefix ``YYYY-MM-DD_phase16_rNN_`` stripped), for rounds given.

    python3 -B f2_g5_names.py <listing.txt> r32 r33 r34
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


TOOL = (
    "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
    " its home-directory path constants derive from Path.home(); --reverse restores the archived text."
)
LINE = re.compile(r"^[0-9a-f]{8,40}:(?P<path>[^:]+):(?P<n>\d+):(?P<text>.*)$")
want = set(sys.argv[2:])
rows = {}
for raw in _p16_lines(sys.argv[1], encoding="utf-8"):
    m = LINE.match(raw.rstrip("\n"))
    if not m or m.group("text") != TOOL or int(m.group("n")) > 2:
        continue
    name = m.group("path").rsplit("/", 1)[-1]
    r = re.match(r"\d{4}-\d{2}-\d{2}_phase16_(r\d+)_(.*)\.py$", name)
    if r and r.group(1) in want:
        rows.setdefault(r.group(1), []).append(r.group(2))
for k in sorted(rows, key=lambda s: int(s[1:])):
    print(f"{k} ({len(rows[k])}): {', '.join(sorted(rows[k]))}")
