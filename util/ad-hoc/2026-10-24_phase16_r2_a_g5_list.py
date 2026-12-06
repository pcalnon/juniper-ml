#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5_list.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A: write the object names of the 70 G5-rewritten probes (paths whose blob differs between 3050eaec and
486e05ba under util/ad-hoc/2026-10-10_phase12_r*) at both commits, for `git cat-file --batch`."""
import sys
from pathlib import Path

d = Path(sys.argv[1])


def tree(name):
    out = {}
    for ln in (d / f"tree_{name}.txt").read_text(encoding="utf-8").splitlines():
        meta, path = ln.split("\t", 1)
        out[path] = meta.split()[2]
    return out


a, b = tree("3050eaec"), tree("486e05ba")
paths = sorted(p for p in b if p.startswith("util/ad-hoc/2026-10-10_phase12_r") and a.get(p) != b.get(p))
print(len(paths), "paths")
(d / "g5_paths.txt").write_text("\n".join(paths) + "\n", encoding="utf-8")
(d / "g5_batch_486.txt").write_text("".join(f"486e05ba:{p}\n" for p in paths), encoding="utf-8")
(d / "g5_batch_305.txt").write_text("".join(f"3050eaec:{p}\n" for p in paths), encoding="utf-8")
