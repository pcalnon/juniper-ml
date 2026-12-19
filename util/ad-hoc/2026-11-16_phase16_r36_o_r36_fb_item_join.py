# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_item_join.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork: print one list item of a Markdown file joined into one line (its first line's indent kept,
each continuation line stripped and joined with a space), the item found by its first line's prefix and ended, as
``r36_rewrap_item.py`` ends it, at the next line at its own or a shallower list indent, a blank line or a heading, so
that an edit can quote the item's words exactly whatever its wrap. Writes the joined item to the output file given,
and prints its line span and length. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_item_join.py <file> "<first-line prefix>" <out>
"""

import re
import sys
from pathlib import Path

path, start, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
lines = path.read_text(encoding="utf-8").split("\n")
hits = [i for i, ln in enumerate(lines) if ln.startswith(start)]
if len(hits) != 1:
    sys.exit(f"prefix matches {len(hits)} lines")
i = hits[0]
lead = len(lines[i]) - len(lines[i].lstrip(" "))
j = i + 1
while j < len(lines) and lines[j].strip() and not lines[j].startswith("#") and not re.match(r"^ {0,%d}(- |\d+\. )" % lead, lines[j]):
    j += 1
joined = lines[i] + "".join(" " + ln.strip() for ln in lines[i + 1 : j])
out.write_text(joined + "\n", encoding="utf-8")
print(f"lines {i + 1}-{j}: {j - i} lines, joined {len(joined)} characters")
