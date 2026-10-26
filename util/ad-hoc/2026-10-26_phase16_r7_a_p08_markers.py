#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p08_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: does any given file hold a whole `detect-private-key` marker?

The ten strings of pre-commit-hooks' detect_private_key BLACKLIST are built by concatenation with `+`, so this file
never holds one whole.

usage: p08_markers.py FILE [FILE ...]
"""

import sys

B = "BEG" + "IN "
MARKERS = [
    B + "RSA " + "PRIVATE KEY",
    B + "DSA " + "PRIVATE KEY",
    B + "EC " + "PRIVATE KEY",
    B + "OPENSSH " + "PRIVATE KEY",
    B + "PRIVATE " + "KEY",
    "PuTTY-User-" + "Key-File-2",
    B + "SSH2 ENCRYPTED " + "PRIVATE KEY",
    B + "PGP PRIVATE " + "KEY BLOCK",
    B + "ENCRYPTED " + "PRIVATE KEY",
    B + "OpenVPN " + "Static key V1",
]


def main():
    hits = 0
    for p in sys.argv[1:]:
        with open(p, "rb") as fh:
            data = fh.read()
        for m in MARKERS:
            if m.encode() in data:
                hits += 1
                print(f"HIT {p}: marker #{MARKERS.index(m)}")
    print(f"{hits} marker hit(s) in {len(sys.argv) - 1} file(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
