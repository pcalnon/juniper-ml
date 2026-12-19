# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork2/f2_g5_classify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F2: classify the util/ad-hoc files that carry a G5 rewrite marker, from a ``git grep -n 'gate G5' <rev> --
util/ad-hoc`` listing: the tool's exact marker line (as its first line, or its second after a shebang, by line
number 1 or 2) versus any other marker-shaped comment line (a hand edit's), versus mere mentions (passes, records,
docstrings). Prints the counts by round prefix and every hand-marker file.

    python3 -B f2_g5_classify.py <listing.txt>
"""

import re
import sys
from collections import Counter


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


TOOL = (
    "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
    " its home-directory path constants derive from Path.home(); --reverse restores the archived text."
)
LINE = re.compile(r"^[0-9a-f]{8,40}:(?P<path>[^:]+):(?P<n>\d+):(?P<text>.*)$")

tool, hand, other = {}, {}, {}
for raw in _p16_lines(sys.argv[1], encoding="utf-8"):
    m = LINE.match(raw.rstrip("\n"))
    if not m:
        continue
    path, n, text = m.group("path"), int(m.group("n")), m.group("text")
    if text == TOOL:
        tool.setdefault(path, []).append(n)
    elif text.lstrip().startswith("#") and re.search(r"(?i)(edited|rewritten|rewrite).*gate G5|gate G5.*(by hand|hand)", text):
        hand.setdefault(path, []).append((n, text.strip()[:200]))
    else:
        other.setdefault(path, []).append(n)


def round_of(path):
    name = path.rsplit("/", 1)[-1]
    m = re.match(r"(\d{4}-\d{2}-\d{2})_phase16_(r\d+)_([a-z]+)_", name)
    if m:
        return f"{m.group(2)} lane {m.group(3)}"
    m = re.match(r"(\d{4}-\d{2}-\d{2})_", name)
    return m.group(1) if m else name


print(f"tool-marker files: {len(tool)}; hand-marker files: {len(hand)}; files with only other mentions: "
      f"{len(set(other) - set(tool) - set(hand))}")
bad_pos = [(p, ns) for p, ns in tool.items() if not set(ns) & {1, 2}]
print(f"tool markers not at line 1 or 2: {bad_pos}")
both = sorted(set(tool) & set(hand))
print(f"files with both a tool and a hand marker: {both}")
c = Counter(round_of(p) for p in tool)
print("tool-marker files by round/date:")
for k in sorted(c):
    print(f"  {k}: {c[k]}")
print("hand-marker files:")
for p in sorted(hand):
    for n, t in hand[p]:
        print(f"  {p}:{n}: {t}")
print("other-mention files (not tool, not hand):")
for p in sorted(set(other) - set(tool) - set(hand)):
    print(f"  {p}")
