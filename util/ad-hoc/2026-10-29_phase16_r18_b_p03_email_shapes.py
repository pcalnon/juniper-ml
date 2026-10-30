# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18B (adversarial on round 17's changes: the f008 and apply bars, the drivers' screenshots, the owner's five-option menu, the re-arm's read-back, the primaries pulled under the trio, and the kill rule's stops) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_email_shapes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count email-address shapes per file under this lane's scratch directory, printing only file names and counts,
never the addresses. Usage: python3 p03_email_shapes.py <dir>"""

import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
rx = re.compile(r"[A-Za-z0-9._%+-]+" + "@" + r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
total = 0
for p in sorted(root.rglob("*")):
    if not p.is_file() or p.suffix == ".tar":
        continue
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        continue
    n = len(rx.findall(text))
    if n:
        total += n
        print(f"{n:4d}  {p.relative_to(root)}")
print(f"total email shapes: {total}")
