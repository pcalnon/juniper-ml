#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'cite_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: check dated line cites into round handoffs at 63129d40, 36f40700 and 1067347f.

Each check names a handoff, a revision's extraction root, a cited line (or range) and a substring the cited line must
hold. Prints, for each, whether the substring is on the cited line and where the substring is at each revision.

Usage: python3 cite_check.py <root63> <root36> <root10>
"""
import sys
from pathlib import Path

R = {"63129d40": Path(sys.argv[1]), "36f40700": Path(sys.argv[2]), "1067347f": Path(sys.argv[3])}
D = "prompts/thread-handoff_automated-prompts/"
R25F = D + "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md"
R28RP = D + "HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md"
R29RP = D + "HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md"
R29F = D + "HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md"
R30RP = D + "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md"

# (label, file, rev, line, substring)
CHECKS = [
    ("r25f Primaries bullet", R25F, "63129d40", 93, "**Primaries:**"),
    ("r25f Primaries bullet", R25F, "36f40700", 96, "**Primaries:**"),
    ("r28rp T1/T2 specs line", R28RP, "63129d40", 124, "10:16:38Z"),
    ("r28rp T1/T2 specs line", R28RP, "36f40700", 126, "10:16:38Z"),
    ("r28rp own command", R28RP, "63129d40", 209, "r28_"),
    ("r28rp own command", R28RP, "36f40700", 211, "r28_"),
    ("r29rp one-off copy", R29RP, "63129d40", 85, "r28_main_3_edits"),
    ("r29rp one-off copy", R29RP, "36f40700", 92, "r28_main_3_edits"),
    ("r29rp lanes' transcripts", R29RP, "63129d40", 133, "transcript"),
    ("r29rp lanes' transcripts", R29RP, "36f40700", 140, "transcript"),
    ("r29rp G5 owed 98", R29RP, "63129d40", 95, "98"),
    ("r29rp G5 owed 98", R29RP, "36f40700", 102, "98"),
    ("r29rp short line 71", R29RP, "63129d40", 71, ""),
    ("r29rp short line 78", R29RP, "36f40700", 78, ""),
    ("r29rp code span 40", R29RP, "63129d40", 40, "`"),
    ("r29rp code span 47", R29RP, "36f40700", 47, "`"),
    ("r29f no HEAD moved", R29F, "36f40700", 105, "no primary"),
    ("r29f no HEAD moved", R29F, "36f40700", 106, "13:21:41Z"),
    ("r30rp quotes ssh", R30RP, "36f40700", 95, "git@"),
    ("r29f short 36", R29F, "36f40700", 36, ""),
    ("r29f short 59", R29F, "36f40700", 59, ""),
    ("r29f short 87", R29F, "36f40700", 87, ""),
    ("r29f short 91", R29F, "36f40700", 91, ""),
    ("r29f span 46", R29F, "36f40700", 46, "`"),
    ("r30rp span 65", R30RP, "36f40700", 65, "`"),
]
for label, f, rev, line, sub in CHECKS:
    lines = (R[rev] / f).read_text(encoding="utf-8").splitlines()
    s = lines[line - 1]
    ok = (sub in s) if sub else None
    where = {r: [i + 1 for i, x in enumerate((R[r] / f).read_text(encoding="utf-8").splitlines()) if sub and sub in x][:6]
             for r in R} if sub else {}
    print(f"{label}: {Path(f).name[14:40]} {rev}:{line} len={len(s)} holds={ok} :: {s.strip()[:90]}")
    if where:
        print(f"    occurrences: {where}")
