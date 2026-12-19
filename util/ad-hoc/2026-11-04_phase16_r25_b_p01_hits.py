#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25B (adversarial on round 24's changes: the demo copies' records, a restarted leg's copy and the restart recipe, item 35, the bar on the trio's ports, O13, the banners, #2360's new head, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_hits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25B probe: print git-grep -n hits as short file:line: text, and the heading each line sits under.

Usage: p01_hits.py <grep-output> [<file-for-headings>=<local copy> ...]
"""
import re
import sys
from pathlib import Path

SHORT = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": "ledger",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": "h1025",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": "parent",
}


def main():
    src = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    copies = {}
    for arg in sys.argv[2:]:
        k, v = arg.split("=", 1)
        copies[k] = Path(v).read_text(encoding="utf-8").splitlines()
    for ln in src:
        m = re.match(r"^[0-9a-f]+:([^:]+):(\d+):(.*)$", ln)
        if not m:
            print("?", ln[:120])
            continue
        path, n, text = m.group(1), int(m.group(2)), m.group(3)
        short = SHORT.get(path, path.rsplit("/", 1)[-1])
        ctx = ""
        if short in copies:
            lines = copies[short]
            # nearest preceding record/item marker
            for j in range(n - 1, -1, -1):
                t = lines[j]
                if re.match(r"^(#{1,4} |- \*\*Round \d+|- \*\*Item \d+|\d+\. \*\*|  - \*\*Round|   - \*\*)", t):
                    ctx = f"  [under :{j+1} {t[:70]}]"
                    break
        print(f"{short}:{n}: {text.strip()[:150]}{ctx}")


if __name__ == "__main__":
    main()
