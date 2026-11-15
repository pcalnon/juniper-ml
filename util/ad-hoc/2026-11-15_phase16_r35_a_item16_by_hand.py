# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'item16_by_hand.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, item 16: the files round 34 archived by hand, each against its source below the archiver's header.

Prints, per file: where the three header lines sit, the third header line's text (cut), and whether the rest equals
the source. Usage: python3 -B item16_by_hand.py <worktree> <arch root>
"""

import re
import sys
from pathlib import Path

W, A = Path(sys.argv[1]), Path(sys.argv[2]) / "util/ad-hoc"
R34 = W / "tmp/phase16-round34"
H1 = re.compile(r"^# Archived 2026-11-1[45]: Phase 16 review, round 34, ")
H2 = re.compile(r"^# Its own probe, copied from the lane's scratch path '([^']+)'; content unchanged below this header\.$")
pairs = [(A / "2026-11-15_phase16_r34_o_r34_rebuild_and_gate.bash", R34 / "o/r34_rebuild_and_gate.bash"),
         (A / "2026-11-15_phase16_r34_o_r34_pre_rebuild_and_gate.bash", R34 / "o/r34_pre_rebuild_and_gate.bash")]
for p in sorted(A.glob("2026-11-15_phase16_r34_o_r34_fc_*.py")):
    pairs.append((p, R34 / "orch/fork_check" / p.name.replace("2026-11-15_phase16_r34_o_r34_", "")))
for arch, src in pairs:
    lines = arch.read_text(encoding="utf-8").split("\n")
    i = next((k for k in range(len(lines) - 2) if H1.match(lines[k]) and H2.match(lines[k + 1])), None)
    body = "\n".join(lines[:i] + lines[i + 3:]) if i is not None else None
    sp = H2.match(lines[i + 1]).group(1) if i is not None else None
    ok = src.is_file() and body == src.read_text(encoding="utf-8")
    print(f"{arch.name}: header at {i}, names {sp!r}; source {src.relative_to(R34)} equal: {ok}")
    print(f"    line 3 of header: {lines[i + 2][:150] if i is not None else None}")
