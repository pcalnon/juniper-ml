#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_split_batch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p02: split `git cat-file --batch` output into files under a directory.

Usage: p02_split_batch.py <specs.txt> <batch_out.bin> <dest_dir>
Each blob is written to <dest_dir>/<path>.txt (a .txt suffix so nothing extracted is importable or runnable).
"""
import os
import sys


def main():
    specs_path, batch_path, dest = sys.argv[1:4]
    with open(specs_path, encoding="utf-8") as fh:
        specs = [ln.rstrip("\n") for ln in fh if ln.strip()]
    with open(batch_path, "rb") as fh:
        data = fh.read()
    pos = 0
    n = 0
    for spec in specs:
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode()
        pos = nl + 1
        parts = header.split()
        if len(parts) == 2 and parts[1] == "missing":
            print(f"MISSING {spec}")
            continue
        size = int(parts[2])
        blob = data[pos:pos + size]
        pos += size + 1  # trailing LF
        path = spec.split(":", 1)[1]
        out = os.path.join(dest, path + ".txt")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as fo:
            fo.write(blob)
        n += 1
    print(f"{n} blobs written under {dest}")


if __name__ == "__main__":
    main()
