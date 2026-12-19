# Archived 2026-10-28: Phase 16 review, round 14, The orchestrator of round 14 (its reads: the round-13 pass's substitutions by section, the excluded files no listing recognises by blob id, the CodeQL fixer's edits, G5 and G-TMP on named files, and the util/ad-hoc census of the E2E run directory's defaults) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r14_e2e_default_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count util/ad-hoc/ files whose lines name juniper-e2e beside a system temp root (/tmp, gettempdir, TMPDIR), from
`git grep -n juniper-e2e <rev> -- util/ad-hoc/` outputs, and split them into undated e2e_* drivers and dated files.

Usage: python3 r14_e2e_default_census.py <grep output> [<grep output> ...]
"""

import re
import sys
from pathlib import Path

for out in sys.argv[1:]:
    files = {}
    for line in Path(out).read_text(encoding="utf-8").splitlines():
        rev, path, _no, text = line.split(":", 3)
        if "/tmp" in text or "gettempdir" in text or "TMPDIR" in text:
            files.setdefault(path, []).append(text.strip()[:100])
    undated = sorted(p for p in files if re.match(r"util/ad-hoc/e2e_", p))
    dated = sorted(p for p in files if p not in undated)
    print(f"{rev[:8]}: {len(files)} files ({len(undated)} undated e2e_*, {len(dated)} other)")
    for p in dated:
        print("   dated:", p)
