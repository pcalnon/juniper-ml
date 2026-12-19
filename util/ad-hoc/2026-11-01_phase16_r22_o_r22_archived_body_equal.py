# Archived 2026-11-01: Phase 16 review, round 22, The orchestrator of round 22 (its round-22 common brief, its report and lane archives with their excludes, its re-derivation of round 22's findings and of #2360's conflicts and the branch's overlap with main, its width gate and compile check, and its building of the round-22 pass with the builder's window-start check, block openers and stop label fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r22_archived_body_equal.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check whether a scratch file's bytes equal an archived probe's body, the archived file's three header lines (the
archiver's ``# Archived …`` header, ending with the line naming the archiver) removed, to re-derive Lane 16P-R22A's
NIT 5 ("which no commit holds" is true only byte for byte). Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round22/o/r22_archived_body_equal.py <scratch file> <archived file> [<scratch> <archived> ...]
"""

import hashlib
import sys
from pathlib import Path


def body(path):
    lines = Path(path).read_bytes().split(b"\n")
    k = next(i for i, ln in enumerate(lines) if ln.startswith(b"# Paths and ports inside are the lane's own."))
    return b"\n".join(lines[k + 1:])


def main():
    args = sys.argv[1:]
    for scratch, archived in zip(args[::2], args[1::2]):
        a, b = Path(scratch).read_bytes(), body(archived)
        same = "EQUAL" if a == b else "DIFFERENT"
        print(f"{same}: {scratch} ({len(a)} bytes, sha256 {hashlib.sha256(a).hexdigest()[:12]}) vs body of {archived} ({len(b)} bytes)")


if __name__ == "__main__":
    main()
