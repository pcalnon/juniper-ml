#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_untar_probes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p03: unpack the git-archive tar of Phase 16's archived round probes into a scratch directory.

Only regular files whose names match the round-probe pattern are written, flattened to their basenames, so no member
can escape the target directory. Prints the count per round and lane.
Usage: p03_untar_probes.py TAR OUTDIR
"""
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

PAT = re.compile(r"^util/ad-hoc/(2026-10-2\d_phase16_r(\d+)_([a-z])_[A-Za-z0-9_.-]+\.py)$")


def main(tar_path, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    with tarfile.open(tar_path) as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            mm = PAT.match(m.name)
            if not mm:
                print("SKIP", m.name)
                continue
            data = tf.extractfile(m).read()
            (out / mm.group(1)).write_bytes(data)
            counts[(int(mm.group(2)), mm.group(3))] += 1
    total = 0
    for (rnd, lane), n in sorted(counts.items()):
        print(f"round {rnd} lane {lane}: {n}")
        total += n
    print(f"total {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
