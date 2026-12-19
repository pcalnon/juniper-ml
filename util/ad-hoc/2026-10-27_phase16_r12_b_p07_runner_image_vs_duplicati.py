#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_runner_image_vs_duplicati.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 07: per downloaded Regression Tests job log, the runner image version, how many suites ran,
and whether the duplicati suite refused a tmpfs staging dir.

Prints only the image line, counts and booleans (no environment values).
"""

import re
import sys
from pathlib import Path

for path in sorted(Path(sys.argv[1]).glob("job_regr3*_*.log.txt")):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    image = version = None
    for i, line in enumerate(lines):
        if line.endswith("##[group]Runner Image"):
            for nxt in lines[i + 1:i + 4]:
                if "Image:" in nxt:
                    image = nxt.split("Image:", 1)[1].strip()
                if "Version:" in nxt:
                    version = nxt.split("Version:", 1)[1].strip()
            break
    ran = sum(1 for line in lines if re.search(r"\bRan \d+ tests? in ", line))
    tmpfs = sum(1 for line in lines if "is tmpfs (RAM-backed)" in line)
    failed = any("##[error]Process completed with exit code" in line for line in lines)
    print(f"{path.name}: image={image} version={version} suites_ran={ran} tmpfs_refusals={tmpfs} step_failed={failed}")
