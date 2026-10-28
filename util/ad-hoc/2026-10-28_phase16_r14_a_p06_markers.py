#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p06: does any of the paths listed in a file (relative to c5bb0300's extraction) hold a whole marker of
pre-commit's ``detect-private-key`` hook? The markers are built by concatenation so this file holds none whole."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "ext" / "c5bb0300"
B = "BEG" + "IN "
MARKERS = [B + "RSA PRIVATE KEY", B + "DSA PRIVATE KEY", B + "EC PRIVATE KEY", B + "OPENSSH PRIVATE KEY", B + "PRIVATE KEY", "PuTTY-User-" + "Key-File-2", B + "SSH2 ENCRYPTED PRIVATE KEY", B + "PGP PRIVATE KEY BLOCK", B + "ENCRYPTED PRIVATE KEY", B + "OpenVPN Static key V1"]


def main(listing):
    paths = [p.strip() for p in Path(listing).read_text(encoding="utf-8").splitlines() if p.strip()]
    hits = 0
    for p in paths:
        data = (ROOT / p).read_bytes()
        for m in MARKERS:
            if m.encode() in data:
                hits += 1
                print("HIT", p, "marker index", MARKERS.index(m))
    print(f"{len(paths)} paths, {hits} whole marker(s)")


if __name__ == "__main__":
    main(sys.argv[1])
