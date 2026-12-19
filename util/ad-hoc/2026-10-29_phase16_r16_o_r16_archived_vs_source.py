# Archived 2026-10-29: Phase 16 review, round 16, The orchestrator of round 16 (its assembly of the round-16 common brief and pass template, its check of archived probes against their sources, and its printer of the paragraphs the pass spec's windows join) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r16_archived_vs_source.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare each round-16 archived probe, below the archiver's 4-line header, with its source in the lane's scratch."""

import difflib
import sys
from pathlib import Path

root = Path(sys.argv[1])
for f in sorted((root / "util/ad-hoc").glob("2026-10-29_phase16_r16_[ab]_*.py")):
    lane = "A" if "_r16_a_" in f.name else "B"
    src = root / f"tmp/phase16-round16/lane16PR16{lane}" / f.name.split(f"_r16_{lane.lower()}_", 1)[1]
    body = f.read_text(encoding="utf-8").split("\n")[3:]
    orig = src.read_text(encoding="utf-8").split("\n")
    if body != orig:
        print("CHANGED", f.name)
        for d in difflib.unified_diff(orig, body, lineterm="", n=0):
            print("   ", d)
print("checked", len(list((root / "util/ad-hoc").glob("2026-10-29_phase16_r16_[ab]_*.py"))))
