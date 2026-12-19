# Archived 2026-10-29: Phase 16 review, round 17, The orchestrator of round 17 (its assembly of the round-17 common brief and pass template, its run of the lane archive with its excludes, its count of the primaries' reflog entries, and its diagnosis of a pass window's wrap) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r17_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-29 by hand for gate G5 (decision D12): line 24's cascor primary path derives from Path.home() (the rewrite tool refuses a path inside a longer string); as archived it read "- **juniper-cascor and juniper-data**, the primaries at `<home>/Development/python/Juniper/juniper-cascor`\n  and `…/juniper-data`. Read them ONLY with `git -C … log` (including `log -g`), `… rev-parse …`,\n  `… diff --stat …` and `… show <rev>:<path>`. Never check out, fetch, pull or write there.\n- **The canopy verify worktrees' files**,",
"""Assemble round 17's common brief: the new head and "Since the freeze", then round 16's tail with exact edits."""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
ORCH = ROOT / "tmp/phase16-round17/orch"
R16 = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR16_common_brief.md"
OUT = ROOT / "reports/e2e-canopy-2026-09-02/drafts/lane16PR17_common_brief.md"

text = R16.read_text()
tail = text[text.index("## Sources you may read") :]
EDITS = [
    (
        "`987ce3c1` (from 2026-10-28 12:42:02Z) and `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770), all held\n    locally, and `7fb3a159` (canopy `main` from 2026-10-29 19:41:23Z, canopy#766), not held locally;",
        "`987ce3c1` (from 2026-10-28 12:42:02Z), `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770) and `7fb3a159`\n    (canopy `main` from 2026-10-29 19:41:23Z, canopy#766, and the canopy primary's head from 20:48:20Z), all held\n    locally;",
    ),
    (
        "- **The canopy verify worktrees' files**,",
        f"- **juniper-cascor and juniper-data**, the primaries at `{Path.home()}/Development/python/Juniper/juniper-cascor`\n  and `…/juniper-data`. Read them ONLY with `git -C … log` (including `log -g`), `… rev-parse …`,\n  `… diff --stat …` and `… show <rev>:<path>`. Never check out, fetch, pull or write there.\n- **The canopy verify worktrees' files**,",
    ),
    ("tmp/phase16-round16/<your lane>/", "tmp/phase16-round17/<your lane>/"),
]
for old, new in EDITS:
    if tail.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({tail.count(old)})")
    tail = tail.replace(old, new)
cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
tail = tail[:cut] + (ORCH / "r17_common_since.md").read_text() + tail[rest:]
OUT.write_text((ORCH / "r17_common_head.md").read_text() + tail)
print("wrote", OUT, len(OUT.read_text().splitlines()), "lines")
