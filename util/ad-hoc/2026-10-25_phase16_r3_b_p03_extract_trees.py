#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p03_extract_trees.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: extract the util/ad-hoc tar archives made by `git archive` into per-commit trees."""
import shutil
import tarfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
for tag in ("5b6f", "486e", "3050", "1c38"):
    dst = BASE / f"tree_{tag}"
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir()
    with tarfile.open(OUT / f"adhoc_{tag}.tar") as tf:
        tf.extractall(dst, filter="data")
    n = sum(1 for _ in (dst / "util" / "ad-hoc").iterdir())
    print(tag, n, "entries")
