#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_legs_env.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 07: the four verify legs' listeners, guards, working directories and two permitted variables.

Reads ``ss -ltnpH`` (listeners only), each listener's ``/proc/<pid>/cwd`` and, for the four legs only,
``JUNIPER_CANOPY_JUNIPER_DATA_URL`` and ``JUNIPER_CANOPY_DEMO_MODE`` from ``/proc/<pid>/environ`` (the common brief
permits these two and no other). Prints no command line and no other variable. Then the first line of each guard file
under the experiment root, and the trio's listeners' guards (pids only). Contacts no service.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

LEGS = (8052, 8053, 8058, 8059)
TRIO = (8051, 8101, 8202)
ROOT = Path.home() / ".local" / "state" / "juniper-experiments"
WANT = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")


def listeners():
    out = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=False).stdout
    res = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) < 4:
            continue
        m = re.search(r":(\d+)$", parts[3])
        if not m:
            continue
        port = int(m.group(1))
        pids = sorted(set(int(p) for p in re.findall(r"pid=(\d+)", line)))
        res.setdefault(port, set()).update(pids)
    return res


def two_vars(pid):
    try:
        data = Path(f"/proc/{pid}/environ").read_bytes()
    except OSError as exc:
        return f"unreadable ({type(exc).__name__})"
    got = {}
    for item in data.split(b"\0"):
        k, _, v = item.partition(b"=")
        key = k.decode(errors="replace")
        if key in WANT:
            got[key] = v.decode(errors="replace")
    return got


def first_line(p):
    try:
        return p.read_text(encoding="utf-8").splitlines()[0].strip()
    except (OSError, IndexError):
        return None


def main():
    ls = listeners()
    for port in LEGS:
        pids = sorted(ls.get(port, ()))
        guard = first_line(ROOT / "e2e-legs-2026-10-10" / f"canopy-{port}.pid")
        for pid in pids:
            try:
                cwd = os.readlink(f"/proc/{pid}/cwd")
            except OSError:
                cwd = "?"
            print(f":{port} pid {pid} guard {guard} match {str(pid) == guard} cwd {cwd} vars {two_vars(pid)}")
        if not pids:
            print(f":{port} no listener; guard {guard}")
    for port, name in zip(TRIO, ("canopy", "data", "cascor")):
        pids = sorted(ls.get(port, ()))
        guard = first_line(ROOT / "e2e-trio-2026-09-22" / f"juniper-{name}.pid")
        print(f":{port} pids {pids} guard({name}) {guard} match {guard is not None and guard in map(str, pids)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
