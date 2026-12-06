# Archived 2026-10-29: Phase 16 review, round 16, The orchestrator of round 16 (its assembly of the round-16 common brief and pass template, its check of archived probes against their sources, and its printer of the paragraphs the pass spec's windows join) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r16_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 16's common brief: the new head and "Since the freeze", then round 15's tail with exact edits."""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
ORCH = ROOT / "tmp/phase16-round16/orch"
R15 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR15_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR16_common_brief.md"

text = R15.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "`987ce3c1` (from 2026-10-28 12:42:02Z) and `86e831f8` (canopy `main` from 2026-10-28 20:56:50Z, canopy#770), all\n    held locally;",
        "`987ce3c1` (from 2026-10-28 12:42:02Z) and `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770), all held\n    locally, and `7fb3a159` (canopy `main` from 2026-10-29 19:41:23Z, canopy#766), not held locally;",
    ),
    ("tmp/phase16-round15/<your lane>/", "tmp/phase16-round16/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
tail = tail[:cut] + (ORCH / "r16_common_since.md").read_text() + tail[rest:]
OUT.write_text((ORCH / "r16_common_head.md").read_text() + tail)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
