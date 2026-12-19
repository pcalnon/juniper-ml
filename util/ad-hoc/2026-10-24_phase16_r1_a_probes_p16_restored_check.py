# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p16_restored_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 16: which of the 289 restored paths differ between 1c38266a (the 2026-10-10 provenance tip)
and the freeze 3050eaec? Input: restored_paths.txt and the name-status diff over their directories."""
import sys
from pathlib import Path

S = Path(sys.argv[1])
restored = set(l.strip() for l in (S / "restored_paths.txt").read_text().splitlines() if l.strip())
rows = [l.rstrip("\n").split("\t") for l in (S / "restored_dirs_vs_1c38.txt").read_text().splitlines() if l.strip()]
hits = [(st, p) for st, *ps in rows for p in ps if p in restored]
print("restored paths that differ between 1c38266a and the freeze:", len(hits))
for st, p in hits:
    print("  ", st, p)
others = [(st, ps) for st, *ps in rows if not any(p in restored for p in ps)]
print("other changed paths in those dirs (main's own changes since 2a69b817, not restored):", len(others))
