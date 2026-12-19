# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'item16_fix_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, item 16: compare a rebuilt fixer run (fixroot/) with round 34's archived files and before-G5 copies.

Each 2026-11-1[45]_phase16_r34_*.py in <fixroot> is compared with: its g5_before/ copy if the G5 tool edited it, its
g5_before_hand/ (or g5_before_hand_o/) copy if a G5 hand edit followed, else the archived file. Prints counts and
the names of any that differ. Usage: python3 -B item16_fix_compare.py <worktree> <arch root> <fixroot>
"""

import sys
from pathlib import Path

W, A, F = Path(sys.argv[1]), Path(sys.argv[2]) / "util/ad-hoc", Path(sys.argv[3])
R34 = W / "tmp/phase16-round34"
g5_tool = {p.name: p for p in (R34 / "g5_before").iterdir()}
g5_hand = {p.name: p for p in (R34 / "g5_before_hand").iterdir() if p.suffix == ".py"}
g5_hand.update({p.name: p for p in (R34 / "g5_before_hand_o").iterdir() if p.suffix == ".py"})
same, diff, via = 0, [], {"archived": 0, "g5_before": 0, "g5_before_hand": 0}
for p in sorted(F.glob("2026-11-1[45]_phase16_r34_*.py")):
    if p.name in g5_tool:
        ref, k = g5_tool[p.name], "g5_before"
    elif p.name in g5_hand:
        ref, k = g5_hand[p.name], "g5_before_hand"
    else:
        ref, k = A / p.name, "archived"
    via[k] += 1
    if ref.read_bytes() == p.read_bytes():
        same += 1
    else:
        diff.append((p.name, k))
print(f"compared {same + len(diff)}: equal {same}, differ {len(diff)}; by reference {via}")
for d in diff:
    print("  DIFFERS", d)
