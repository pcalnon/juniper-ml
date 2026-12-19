# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/has_gpgsig.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print, for each commit object file given (``git cat-file commit <sha>`` redirected to a file), only whether its
header holds a ``gpgsig`` (or ``gpgsig-sha256``) field and its parent count. Prints no header line.
(Lane 16P-R33A facts fork.)

Usage: python3 -B has_gpgsig.py <file> [<file> ...]
"""

import sys
from pathlib import Path


def main():
    for p in sys.argv[1:]:
        raw = Path(p).read_bytes()
        head = raw.split(b"\n\n", 1)[0]
        keys = [ln.split(b" ", 1)[0] for ln in head.split(b"\n") if ln and not ln.startswith(b" ")]
        sig = any(k in (b"gpgsig", b"gpgsig-sha256") for k in keys)
        parents = sum(1 for k in keys if k == b"parent")
        kind = ""
        if sig:
            blk = head.split(b"gpgsig", 1)[1][:80]
            kind = "ssh" if b"SSH SIGNATURE" in blk else ("pgp" if b"PGP SIGNATURE" in blk else "other")
        print(f"{Path(p).name}: gpgsig={sig} kind={kind} parents={parents}")


if __name__ == "__main__":
    main()
