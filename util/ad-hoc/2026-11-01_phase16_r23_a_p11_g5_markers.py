# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 11: count the G5 markers in 7be65215's util/ad-hoc/ (extracted to adhoc7/), by round.

A tool marker: line 1 or 2 equal to the rewrite tool's MARKER. A hand marker: a line among the first eight starting
"# Edited " and holding "by hand for gate G5". Also counts files quoting the tool's marker elsewhere (not markers).
    python3 p11_g5_markers.py
"""

import collections
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AD = HERE / "adhoc7/util/ad-hoc"
MARKER = (
    "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
    " its home-directory path constants derive from Path.home(); --reverse restores the archived text."
)


def group(name):
    m = re.match(r"(2026-\d\d-\d\d)_phase16_r(\d+)_([abo])_", name)
    if m:
        return f"round {int(m.group(2))} lane {m.group(3)}"
    m = re.match(r"(2026-\d\d-\d\d)_phase16_r(\d+)_", name)
    if m:
        return f"round {int(m.group(2))}"
    m = re.match(r"(2026-\d\d-\d\d)_", name)
    return m.group(1) if m else "undated"


tool, hand, quoting = collections.Counter(), collections.Counter(), []
tool_files, hand_files = [], []
for p in sorted(AD.rglob("*")):
    if not p.is_file():
        continue
    try:
        lines = p.read_text(encoding="utf-8").split("\n")
    except UnicodeDecodeError:
        continue
    head = lines[:2]
    is_tool = MARKER in head
    is_hand = any(ln.startswith("# Edited ") and "by hand for gate G5" in ln for ln in lines[:8])
    if is_tool:
        tool[group(p.name)] += 1
        tool_files.append(p.name)
    if is_hand:
        hand[group(p.name)] += 1
        hand_files.append(p.name)
    if not is_tool and any(MARKER in ln for ln in lines):
        quoting.append(p.name)
print(f"tool markers: {sum(tool.values())}: {dict(sorted(tool.items()))}")
print(f"hand markers: {sum(hand.values())}: {dict(sorted(hand.items()))}")
for n in hand_files:
    print(f"   hand: {n}")
both = set(tool_files) & set(hand_files)
print(f"files with both: {sorted(both)}")
print(f"files quoting the tool's marker other than as a marker: {len(quoting)}: {quoting}")
print(f"total G5 files: {len(set(tool_files) | set(hand_files))}")
