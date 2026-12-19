#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_qg5/g5_classify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork probe: classify the G5 account from `git grep -n` outputs at a revision.

Inputs: the tool-marker grep (exact marker text) and the 'gate G5' grep, both `<rev>:<path>:<line>:<text>`.
Prints: files with the tool's marker on line 1 or 2 (the tool's rewrites), grouped by round prefix; files whose
'gate G5' line sits on lines 2-5 without the tool's exact marker text (hand-edit markers), with the marker's first
words; and the tool-marker lines found deeper than line 2 (inside strings, e.g. passes and probes quoting it).

Usage: python3 g5_classify.py <tool_markers.txt> <any_g5.txt>
"""
import re
import sys
from collections import Counter


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()



def parse(path):
    rows = []
    for raw in _p16_lines(path, encoding="utf-8", errors="replace"):
        m = re.match(r"^[0-9a-f]+:(util/ad-hoc/[^:]+):(\d+):(.*)$", raw.rstrip("\n"))
        if m:
            rows.append((m.group(1), int(m.group(2)), m.group(3)))
    return rows


def group(path):
    name = path.rsplit("/", 1)[1]
    m = re.match(r"(\d{4}-\d{2}-\d{2})_phase16_r(\d+)_([a-z])_", name)
    if m:
        return f"phase16 r{m.group(2)} lane {m.group(3)}"
    m = re.match(r"(\d{4}-\d{2}-\d{2})_phase12_r(\d+)_", name)
    if m:
        return f"2026-10-10 phase12 r{m.group(2)}"
    m = re.match(r"(\d{4}-\d{2}-\d{2})_", name)
    return f"{m.group(1)} other" if m else "undated"


tool = parse(sys.argv[1])
anyg5 = parse(sys.argv[2])
top = sorted({p for p, n, t in tool if n <= 2})
deep = sorted({(p, n) for p, n, t in tool if n > 2})
print("tool marker on line 1 or 2:", len(top))
c = Counter(group(p) for p in top)
for k in sorted(c):
    print(f"   {k}: {c[k]}")
toolset = set(top)
hand = []
for p, n, t in anyg5:
    if 2 <= n <= 5 and p not in toolset and t.lstrip().startswith("#"):
        hand.append((p, n, t[:110]))
print("hand-marker candidates (a '#' line naming gate G5 on lines 2-5, no tool marker on line 1-2):", len(hand))
for h in hand:
    print("  ", h[0].rsplit("/", 1)[1], f":{h[1]}", h[2])
print("tool-marker text deeper than line 2:", len(deep))
for p, n in deep[:40]:
    print("  ", p.rsplit("/", 1)[1], f":{n}")
print("files with 'gate G5' anywhere:", len({p for p, n, t in anyg5}))
