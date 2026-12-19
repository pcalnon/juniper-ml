# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/split_batch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Split ``git cat-file --batch`` output into files under <outdir>/<rev>/<path>.
Usage: python3 split_batch.py <batch list> <batch out> <outdir>"""
import sys
from pathlib import Path

names = [ln for ln in Path(sys.argv[1]).read_text().splitlines() if ln.strip()]
data = Path(sys.argv[2]).read_bytes()
outdir = Path(sys.argv[3])
pos = 0
n = 0
for name in names:
    nl = data.index(b"\n", pos)
    hdr = data[pos:nl].decode()
    parts = hdr.split()
    if len(parts) != 3:
        raise SystemExit(f"bad header for {name}: {hdr}")
    sha, typ, size = parts[0], parts[1], int(parts[2])
    body = data[nl + 1: nl + 1 + size]
    pos = nl + 1 + size + 1
    rev, path = name.split(":", 1)
    dest = outdir / rev / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)
    n += 1
print(f"wrote {n} files; consumed {pos} of {len(data)} bytes")
