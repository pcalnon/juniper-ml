# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): count the G5 account on disk in util/ad-hoc/ (tracked and untracked files
alike): files whose line 1 or 2 carries the rewrite tool's marker ("Rewritten ... for gate G5 ... by
util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py"), files whose first five lines carry another "gate G5"
marker (the hand edits), and files that name "gate G5" only further down. Writes nothing; prints the counts and, with
--list, each file.
    python3 -B tmp/phase16-round31/orch/fork_rd/g5_markers.py [--list]
"""

import sys
from pathlib import Path

tool, hand, other = [], [], []
for p in sorted(Path("util/ad-hoc").glob("*")):
    if not p.is_file():
        continue
    try:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        continue
    head = lines[:5]
    if any("for gate G5" in ln and "2026-10-24_phase16_home_path_literal_rewrite.py" in ln for ln in lines[:2]):
        tool.append(p.name)
    elif any("gate G5" in ln for ln in head):
        hand.append(p.name)
    elif any("gate G5" in ln for ln in lines):
        other.append(p.name)
print(f"tool markers (line 1 or 2): {len(tool)}; other gate-G5 marker in the first five lines: {len(hand)}; named only further down: {len(other)}")
if "--list" in sys.argv:
    for name in hand:
        print(f"HAND  {name}")
    for name in other:
        print(f"OTHER {name}")
    for name in tool:
        print(f"TOOL  {name}")
