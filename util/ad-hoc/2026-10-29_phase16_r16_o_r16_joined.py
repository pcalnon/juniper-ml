# Archived 2026-10-29: Phase 16 review, round 16, The orchestrator of round 16 (its assembly of the round-16 common brief and pass template, its check of archived probes against their sources, and its printer of the paragraphs the pass spec's windows join) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r16_joined.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print lines first..last of a file joined into one paragraph, as the pass generator's WIN blocks join them."""

import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
for spec in sys.argv[2:]:
    a, b = (int(x) for x in spec.split("-"))
    print(f"== {a}-{b}")
    print(" ".join(ln.strip() for ln in lines[a - 1 : b]))
