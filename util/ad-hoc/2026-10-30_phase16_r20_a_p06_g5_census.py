# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_g5_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p06: gate G5's markers in a util/ad-hoc tree: files carrying the rewrite tool's marker line, by
group (2026-10-10, round 8, 9, 11, other), and files carrying a hand edit's marker; compared with round 19's lists.
Also: any file under the tree holding a home-directory literal, among the given new files.

Usage: python3 p06_g5_census.py <util/ad-hoc dir> <g5_tool_marked.txt> <g5_hand_marked.txt> [<new file name> ...]
"""

import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
tool_list = set(Path(sys.argv[2]).read_text(encoding="utf-8").split())
hand_list = set(Path(sys.argv[3]).read_text(encoding="utf-8").split())
new_names = sys.argv[4:]
MARKER = ("# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
          " its home-directory path constants derive from Path.home(); --reverse restores the archived text.")
NEEDLE = "/home/" + "pcalnon"
tool, hand = [], []
for p in sorted(root.iterdir()):
    if not p.is_file():
        continue
    try:
        lines = p.read_text(encoding="utf-8").split("\n")
    except UnicodeDecodeError:
        continue
    if MARKER in lines:
        tool.append(p.name)
    if any(ln.startswith("# Edited ") and "by hand for gate G5 (decision D12)" in ln for ln in lines):
        hand.append(p.name)


def group(n):
    if n.startswith("2026-10-10_"):
        return "2026-10-10"
    m = re.search(r"_r(\d+)_[abo]_", n)
    return f"round {m.group(1)}" if m else "other"


groups = {}
for n in tool:
    groups.setdefault(group(n), []).append(n)
print("tool-marked:", len(tool), {g: len(v) for g, v in sorted(groups.items())})
print("hand-marked:", len(hand), hand)
print("both:", sorted(set(tool) & set(hand)))
print("tool list equal to round 19's:", {"util/ad-hoc/" + n for n in tool} == tool_list, "hand list equal:", {"util/ad-hoc/" + n for n in hand} == hand_list)
for g in ("round 8", "round 9", "round 11", "other"):
    print(f"  {g}: {groups.get(g, [])}")
hits = [n for n in new_names if NEEDLE in (root / n).read_text(encoding="utf-8")]
print(f"home-directory literal in the {len(new_names)} named new files: {hits}")
