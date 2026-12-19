# Archived 2026-10-29: Phase 16 review, round 19, The orchestrator of round 19 (its assembly of the round-19 common brief and pass template, its span-safe wrapping of the pass's hand-written texts, and its runs of the report and lane archives with their excludes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r19_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 19's common brief: the new head and "Since the freeze", then round 18's tail with exact edits."""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
ORCH = ROOT / "tmp/phase16-round19/orch"
R18 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR18_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR19_common_brief.md"

text = R18.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "`987ce3c1` (from 2026-10-28 12:42:02Z), `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770) and `7fb3a159`\n    (from 2026-10-29 19:41:23Z, canopy#766, and the canopy primary's head from 20:48:20Z), all held locally, and\n    `18a49c85` (canopy `main` from 2026-10-29 23:41:18Z, canopy#780), not held locally;",
        "`987ce3c1` (from 2026-10-28 12:42:02Z), `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770), `7fb3a159`\n    (from 2026-10-29 19:41:23Z, canopy#766, and the canopy primary's head from 20:48:20Z) and `18a49c85` (canopy\n    `main` from 2026-10-29 23:41:18Z, canopy#780, and the primary's `origin/main` from 2026-10-30 02:02:50Z), all\n    held locally;",
    ),
    ("tmp/phase16-round18/<your lane>/", "tmp/phase16-round19/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
tail = tail[:cut] + (ORCH / "r19_common_since.md").read_text() + tail[rest:]
OUT.write_text((ORCH / "r19_common_head.md").read_text() + tail)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
