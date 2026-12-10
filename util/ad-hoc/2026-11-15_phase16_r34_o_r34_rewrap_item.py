# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rewrap_item.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 26 (orchestrator): rewrap one list item of a Markdown file in place by the spec builder's own rule (its
``wrap()``, greedy, code spans unbroken): the item whose first line starts with a given prefix, through the line before
the next line at its own or a shallower list indent, bulleted or numbered (or a blank line); continuation lines are
indented by the item's indent plus two, or by the optional rest indent. Used for the briefs, never for the artifact.
Prints the item's old and new line counts and widest line.
    python3 -B tmp/phase16-round34/o/r34_rewrap_item.py <file> <first-line prefix> <width> [rest indent]
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b26", Path(__file__).with_name("r34_spec_build.py"))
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
