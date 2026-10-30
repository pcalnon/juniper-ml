# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_added_backticks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""From a `git diff -U0` file, list every added line with an odd number of backticks (a code span broken across a line
end), per file, with the line number in the new file; and the same count for removed lines, to compare.

Usage: python3 p17_added_backticks.py <diff -U0 file>
"""

import re
import sys
from pathlib import Path

cur, new_no, old_no = None, 0, 0
added, removed = {}, {}
for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    if line.startswith("+++ b/"):
        cur = line[6:]
        continue
    if line.startswith("--- "):
        continue
    m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
    if m:
        old_no, new_no = int(m.group(1)), int(m.group(2))
        continue
    if cur is None:
        continue
    if line.startswith("+"):
        if line[1:].count("`") % 2:
            added.setdefault(cur, []).append(new_no)
        new_no += 1
    elif line.startswith("-"):
        if line[1:].count("`") % 2:
            removed.setdefault(cur, []).append(old_no)
        old_no += 1
for f in sorted(set(added) | set(removed)):
    print(f.rsplit("/", 1)[-1], "added odd:", added.get(f, []), "removed odd:", removed.get(f, []))
