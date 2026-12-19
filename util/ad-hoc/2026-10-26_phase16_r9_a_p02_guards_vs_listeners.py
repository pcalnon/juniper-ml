#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_guards_vs_listeners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: nlines -> _nlines.
"""Lane 16P-R9A probe p02: the seven guard files against the live listeners, read-only.

For each guard file: its first line only, and its mtime/ctime/birth (stat). For each port: the listener pid from
`ss -ltnpH` (pids only are printed, never a process name or command line), its ppid and start time
(`ps -o pid=,ppid=,lstart=`), its cwd (`readlink /proc/<pid>/cwd`), and whether its exe is a deleted file.
Touches no service, signals nothing, writes nothing.
"""
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / ".local/state/juniper-experiments"
GUARDS = [
    (8101, ROOT / "e2e-trio-2026-09-22/juniper-data.pid"),
    (8202, ROOT / "e2e-trio-2026-09-22/juniper-cascor.pid"),
    (8051, ROOT / "e2e-trio-2026-09-22/juniper-canopy.pid"),
    (8052, ROOT / "e2e-legs-2026-10-10/canopy-8052.pid"),
    (8053, ROOT / "e2e-legs-2026-10-10/canopy-8053.pid"),
    (8058, ROOT / "e2e-legs-2026-10-10/canopy-8058.pid"),
    (8059, ROOT / "e2e-legs-2026-10-10/canopy-8059.pid"),
]
RECORDED = {8101: 2856834, 8202: 2857489, 8051: 2858037, 8052: 2902773, 8053: 2913427, 8058: 2913613, 8059: 2913899}


def utc(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def birth(path):
    r = subprocess.run(["stat", "-c", "%W", str(path)], capture_output=True, text=True, check=False)
    try:
        w = int(r.stdout.strip())
        return utc(w) if w > 0 else "unknown"
    except ValueError:
        return "unknown"


def listeners():
    r = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=False)
    out = {}
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) < 4:
            continue
        local = parts[3]
        port = local.rsplit(":", 1)[-1]
        if not port.isdigit():
            continue
        pids = sorted({int(p) for p in re.findall(r"pid=(\d+)", line)})
        out.setdefault(int(port), set()).update(pids)
    return out


def main():
    ls = listeners()
    print(f"guard dir trio exists={ (ROOT / 'e2e-trio-2026-09-22').is_dir() } legs exists={ (ROOT / 'e2e-legs-2026-10-10').is_dir() }")
    for d in ("e2e-trio-2026-09-22", "e2e-legs-2026-10-10"):
        p = ROOT / d
        names = sorted(x.name for x in p.iterdir()) if p.is_dir() else []
        print(f"  {d}: {len(names)} entries: {names}")
    allok = True
    for port, gf in GUARDS:
        exists = gf.is_file()
        first = ""
        _nlines = 0
        if exists:
            with open(gf, encoding="utf-8", errors="replace") as fh:
                first = fh.readline().rstrip("\n")
            st = gf.stat()
            size = st.st_size
        lpids = sorted(ls.get(port, set()))
        digits = bool(re.fullmatch(r"[0-9]+", first))
        match = digits and lpids == [int(first)]
        rec = RECORDED[port]
        allok &= match and int(first or 0) == rec
        print(f":{port} guard={gf.relative_to(ROOT)} exists={exists} first_line_digits={digits} first_line={first} size={size if exists else '-'}"
              f" listener_pids={lpids} guard_matches_listener={match} equals_recorded({rec})={first == str(rec)}")
        if exists:
            print(f"    mtime={utc(st.st_mtime)} ctime={utc(st.st_ctime)} birth={birth(gf)}")
        for pid in lpids:
            ps = subprocess.run(["ps", "-o", "pid=,ppid=,lstart=", "-p", str(pid)], capture_output=True, text=True, check=False)
            try:
                cwd = os.readlink(f"/proc/{pid}/cwd")
            except OSError as e:
                cwd = f"<{e.__class__.__name__}>"
            try:
                exe_deleted = os.readlink(f"/proc/{pid}/exe").endswith(" (deleted)")
            except OSError:
                exe_deleted = "unknown"
            print(f"    pid {pid}: ps='{ps.stdout.strip()}' cwd={cwd} exe_deleted={exe_deleted}")
    print(f"ALL SEVEN MATCH AND EQUAL THE RECORDED PIDS: {allok}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
