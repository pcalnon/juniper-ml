#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_guards_and_venv.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 03: the seven guard files' shape, and the trio's data venv, READ-ONLY.

Guard files: first line only, plus `stat` (size, mtime). A file whose size is len(first line) + 1 holds exactly
one line, so the launcher's `down` (`PID=$(cat "$PIDFILE")`, :140) reads a bare pid.
Data venv: `stat` / `test -e` on named paths, and a count of regular files and symlinks under it.
"""

import datetime as dt
import os
from pathlib import Path

ROOT = Path.home() / ".local/state/juniper-experiments"
GUARDS = [
    "e2e-trio-2026-09-22/juniper-data.pid",
    "e2e-trio-2026-09-22/juniper-cascor.pid",
    "e2e-trio-2026-09-22/juniper-canopy.pid",
    "e2e-legs-2026-10-10/canopy-8052.pid",
    "e2e-legs-2026-10-10/canopy-8058.pid",
    "e2e-legs-2026-10-10/canopy-8053.pid",
    "e2e-legs-2026-10-10/canopy-8059.pid",
]
VENV = Path("/tmp/juniper-e2e/.venv-data")


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    print(f"experiment root is a symlink: {ROOT.is_symlink()}; is a dir: {ROOT.is_dir()}")
    for rel in GUARDS:
        p = ROOT / rel
        st = p.stat()
        with p.open(encoding="utf-8") as fh:
            first = fh.readline()
        bare = first.rstrip("\n")
        print(f"{rel}: first={bare} digits_only={bare.isdigit()} one_line={st.st_size == len(first.encode())} size={st.st_size} mtime={utc(st.st_mtime)}")
    for rel in ["", "bin", "bin/python", "bin/activate", "pyvenv.cfg", "lib"]:
        q = VENV / rel if rel else VENV
        print(f"{q}: exists={os.path.lexists(q)}")
    log = Path("/tmp/juniper-e2e/logs/juniper-data.log")
    print(f"{log}: exists={os.path.lexists(log)}")
    files = links = dirs = 0
    if VENV.is_dir():
        for dirpath, dirnames, filenames in os.walk(VENV):
            dirs += 1
            for fn in filenames:
                fp = Path(dirpath) / fn
                if fp.is_symlink():
                    links += 1
                else:
                    files += 1
            for dn in dirnames:
                if (Path(dirpath) / dn).is_symlink():
                    links += 1
        st = VENV.stat()
        print(f"venv: dirs={dirs} files={files} symlinks={links} venv_dir_mtime={utc(st.st_mtime)}")


if __name__ == "__main__":
    main()
