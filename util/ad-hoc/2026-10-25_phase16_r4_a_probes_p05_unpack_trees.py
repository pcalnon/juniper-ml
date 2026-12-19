# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p05_unpack_trees.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p05: unpack the util/ad-hoc archives made by `git archive` at four commits into trees/t_<commit>/.
Pure extraction (tarfile), no git. Prints the file count of each tree."""
import tarfile
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
for c in ["45f3281f", "5b6fdb57", "486e05ba", "3050eaec"]:
    dest = LANE / "trees" / f"t_{c}"
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(LANE / "objs" / f"adhoc_{c}.tar") as tf:
        tf.extractall(dest, filter="data")
    n = sum(1 for p in dest.rglob("*") if p.is_file())
    print(c, n)
