#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_e2e_defaults.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p03: list every line in the undated util/ad-hoc/e2e_* files (as extracted from da8a682d)
that names a trio or leg port, or /tmp/juniper-e2e, or the canopy primary's logs, so their defaults can be
checked against h1025's outputs rule. Prints file:line and the line (repo text, no secrets)."""

import re
import sys
from pathlib import Path

PAT = re.compile(r"(805[123]|805[89]|8101|8202|/tmp/juniper-e2e|juniper-canopy/logs|TMPDIR:-/tmp|\$\{TMPDIR)")


def main():
    d = Path(sys.argv[1])
    for f in sorted(d.iterdir()):
        name = f.name.replace("__", "/")[:-4]
        lines = f.read_text(errors="replace").splitlines()
        hits = [(i + 1, ln) for i, ln in enumerate(lines) if PAT.search(ln)]
        if not hits:
            print(f"== {name}: none")
            continue
        print(f"== {name}: {len(hits)}")
        for n, ln in hits:
            print(f"   {n}: {ln.strip()[:200]}")


if __name__ == "__main__":
    main()
