# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rl_mask_email_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's relaunch (fork of session 07e7105d, phase 3): for each file given, print the number of every line that
holds an email-shaped string, with each such string replaced by ``<email>`` and the line cut to 160 characters, so
that a brief can say where one stands without printing it. Reads only; writes nothing. Usage:
    python3 -B tmp/phase16-round34/orch/fork_relaunch/rl_mask_email_lines.py <file> [<file> ...]
"""

import re
import sys
from pathlib import Path

PAT = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
for name in sys.argv[1:]:
    for n, line in enumerate(Path(name).read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if PAT.search(line):
            print(f"{name}:{n}: {PAT.sub('<email>', line).strip()[:160]}")
