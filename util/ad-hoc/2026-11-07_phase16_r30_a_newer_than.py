# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'newer_than.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List files under a directory whose mtime is after a UTC time (ISO, e.g. 2026-11-06T13:52:36), with their UTC mtimes.
Symlinks are not followed.

Usage: python3 -I newer_than.py <dir> <UTC time> [--exclude <dir name> ...]
"""

import datetime as dt
import os
import sys


def main():
    root, when = sys.argv[1], dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc).timestamp()
    excl = set(sys.argv[sys.argv.index("--exclude") + 1:]) if "--exclude" in sys.argv else set()
    hits = []
    for d, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [x for x in dirs if x not in excl]
        for f in files:
            p = os.path.join(d, f)
            st = os.lstat(p)
            if st.st_mtime > when:
                hits.append((st.st_mtime, p))
    for t, p in sorted(hits):
        print(dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%fZ")[:-4], os.path.relpath(p, root))
    print(f"{len(hits)} file(s) newer")


if __name__ == "__main__":
    main()
