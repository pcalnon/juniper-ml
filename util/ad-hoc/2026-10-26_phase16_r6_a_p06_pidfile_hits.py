#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p06_pidfile_hits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: want -> _want.
"""Lane 16P-R6A probe 06: does any *.pid file under a root (to the reaper's depth 3) hold one of the given pids?

Mirrors util/reap_pytest_orphans.bash:93-104 (find <root> -maxdepth 3 -type f -name '*.pid'; first line; digits only).
Usage: p06_pidfile_hits.py <root> <pid> [<pid> ...]   -- prints counts and booleans only.
"""
import os
import sys
from pathlib import Path


def main() -> int:
    root = Path(sys.argv[1])
    _want = set(sys.argv[2:])
    files = []
    base_depth = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        depth = len(Path(dirpath).parts) - base_depth
        if depth >= 3:
            dirnames[:] = []
        for fn in filenames:
            if fn.endswith(".pid") and depth + 1 <= 3:
                files.append(Path(dirpath) / fn)
    held = set()
    for f in files:
        try:
            first = f.read_text(encoding="utf-8", errors="replace").splitlines()[:1]
        except OSError:
            continue
        if first and first[0].strip().isdigit():
            held.add(first[0].strip())
    print(f"root_exists={root.is_dir()} pidfiles={len(files)} distinct_pids={len(held)}")
    for p in sys.argv[2:]:
        print(f"pid={p} protected_by_P1={p in held} alive={Path('/proc/' + p).is_dir()}")
    alive = sorted(x for x in held if Path('/proc/' + x).is_dir())
    print(f"pidfile pids alive now: {len(alive)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
