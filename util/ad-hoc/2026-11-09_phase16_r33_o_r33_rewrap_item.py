# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rewrap_item.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 26 (orchestrator): rewrap one list item of a Markdown file in place by the spec builder's own rule (its
``wrap()``, greedy, code spans unbroken): the item whose first line starts with a given prefix, through the line before
the next line at its own or a shallower list indent, bulleted or numbered (or a blank line); continuation lines are
indented by the item's indent plus two, or by the optional rest indent. Used for the briefs, never for the artifact.
Prints the item's old and new line counts and widest line.
    python3 -B tmp/phase16-round33/o/r33_rewrap_item.py <file> <first-line prefix> <width> [rest indent]
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b26", Path(__file__).with_name("r33_spec_build.py"))
b26 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b26)

path, start, width = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
rest_indent = int(sys.argv[4]) if len(sys.argv) > 4 else None
lines = path.read_text(encoding="utf-8").split("\n")
hits = [i for i, ln in enumerate(lines) if ln.startswith(start)]
if len(hits) != 1:
    sys.exit(f"prefix matches {len(hits)} lines")
i = hits[0]
lead = len(lines[i]) - len(lines[i].lstrip(" "))
j = i + 1
while j < len(lines) and lines[j].strip() and not re.match(r"^ {0,%d}(- |\d+\. )" % lead, lines[j]):
    j += 1
text = " ".join(ln.strip() for ln in lines[i:j])
new = b26.wrap(text, width, b26.prefix(str(lead)), b26.prefix(str(lead + 2 if rest_indent is None else rest_indent)))
lines[i:j] = new
path.write_text("\n".join(lines), encoding="utf-8")
print(f"{j - i} -> {len(new)} lines, widest {max(map(len, new))}")
