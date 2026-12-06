# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 21's common brief: the new head and "Since the freeze", then round 20's tail with exact edits.
Run from the juniper-ml worktree root: python3 tmp/phase16-round21/o/r21_build_common_brief.py <root> <launch HH:MM>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAUNCH = sys.argv[2]
ORCH = ROOT / "tmp/phase16-round21/orch"
R20 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR20_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR21_common_brief.md"

text = R20.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "`7fb3a159`\n"
        "    (from 2026-10-29 19:41:23Z, canopy#766, and the canopy primary's head from 20:48:20Z) and `18a49c85` (canopy\n"
        "    `main` from 2026-10-29 23:41:18Z, canopy#780, and the primary's `origin/main` from 2026-10-30 02:02:50Z), all\n"
        "    held locally;\n",
        "`7fb3a159`\n"
        "    (from 2026-10-29 19:41:23Z, canopy#766, and the canopy primary's head from 20:48:20Z to 2026-10-30 18:18:34Z)\n"
        "    and `18a49c85` (canopy `main` from 2026-10-29 23:41:18Z, canopy#780, the primary's `origin/main` from\n"
        "    2026-10-30 02:02:50Z and its head from 18:18:34Z), all held locally;\n",
    ),
    ("tmp/phase16-round20/<your lane>/", "tmp/phase16-round21/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
since = (ORCH / "r21_common_since.md").read_text()
if since.count("@@LAUNCH@@") != 1:
    sys.exit("the launch placeholder does not occur once")
tail = tail[:cut] + since.replace("@@LAUNCH@@", LAUNCH) + tail[rest:]
OUT.write_text((ORCH / "r21_common_head.md").read_text() + tail)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
